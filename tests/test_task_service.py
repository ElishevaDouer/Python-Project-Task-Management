from datetime import datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from server.Models import Enams
from server.Models.task import (
    Task,
    TaskActionForbidden,
    TaskClaimForbidden,
    TaskInvalidTransition,
    TaskNotFound,
)
from server.Models.user import User
from server.Schemas.task_schema import TaskIn, TaskOut, TaskUpdate
from server.Services.task_service import Task_Service


class InMemoryTaskRepository:
    def __init__(self, tasks=None):
        self.tasks = {task.id: task for task in tasks or []}

    def get_task(self, task_id):
        return self.tasks.get(task_id)

    def get_all_task(self):
        return list(self.tasks.values())

    def get_filtered_tasks(
        self,
        search=None,
        status=None,
        priority=None,
        developer_id=None,
        project_id=None,
        due_date=None,
    ):
        results = list(self.tasks.values())
        if search:
            text = search.lower()
            results = [
                task for task in results
                if text in task.title.lower()
                or text in task.description.lower()
            ]
        if status is not None:
            results = [task for task in results if task.status == status]
        if priority is not None:
            results = [task for task in results if task.priority == priority]
        if developer_id is not None:
            results = [
                task for task in results
                if task.developer_id == developer_id
            ]
        if project_id is not None:
            results = [
                task for task in results
                if task.project_id == project_id
            ]
        if due_date is not None:
            results = [
                task for task in results
                if task.due_date.date() == due_date
            ]
        return results

    def get_tasks_by_project(self, project_id):
        return [
            task for task in self.tasks.values()
            if task.project_id == project_id
        ]

    def get_tasks_by_developer(self, developer_id):
        return [
            task for task in self.tasks.values()
            if task.developer_id == developer_id
        ]

    def get_unassigned_tasks(self):
        return [
            task for task in self.tasks.values()
            if task.developer_id is None
        ]

    def add_task(self, task):
        self.tasks[task.id] = task
        return task

    def update_task(self, task):
        self.tasks[task.id] = task
        return task

    def claim_task(self, task_id, developer_id):
        task = self.tasks.get(task_id)
        if task is None:
            raise TaskNotFound(task_id)
        task.developer_id = developer_id
        task.status = Enams.StatusEnum.IN_PROGRESS
        return task

    def transition_task(
        self,
        task_id,
        actor_id,
        expected_status,
        new_status,
        expected_developer_id=None,
        comment=None,
    ):
        task = self.tasks.get(task_id)
        if task is None:
            raise TaskNotFound(task_id)
        if task.status != expected_status:
            from server.Models.task import TaskInvalidTransition

            raise TaskInvalidTransition(task_id)
        if (
            expected_developer_id is not None
            and task.developer_id != expected_developer_id
        ):
            from server.Models.task import TaskInvalidTransition

            raise TaskInvalidTransition(task_id)
        task.status = new_status
        if new_status == Enams.StatusEnum.COMPLETED:
            task.completed_at = datetime.now()
        return task

    def delete_task(self, task_id):
        task = self.tasks.pop(task_id, None)
        if task is None:
            raise TaskNotFound(task_id)
        return task


def make_task(project_id=None, developer_id=None):
    now = datetime.now()
    return Task(
        id=uuid4(),
        project_id=project_id or uuid4(),
        title="Original task",
        description="Original description",
        priority=Enams.PriorityEnum.MEDIUM,
        status=Enams.StatusEnum.OPEN,
        created_at=now,
        due_date=now + timedelta(days=7),
        developer_id=developer_id,
        completed_at=None,
    )


def test_add_task_starts_open_and_returns_task_out():
    repository = InMemoryTaskRepository()
    service = Task_Service(repository)

    result = service.add_task(
        TaskIn(
            project_id=uuid4(),
            title="New task",
            description="Description",
            priority=Enams.PriorityEnum.HIGH,
            due_date=datetime.now() + timedelta(days=3),
        )
    )

    assert isinstance(result, TaskOut)
    assert result.status == Enams.StatusEnum.OPEN
    assert result.completed_at is None
    assert result.developer_id is None


def test_update_task_changes_only_allowed_fields():
    task = make_task(developer_id=uuid4())
    repository = InMemoryTaskRepository([task])
    service = Task_Service(repository)
    new_due_date = datetime.now() + timedelta(days=10)

    result = service.update_task(
        task.id,
        TaskUpdate(
            title="Updated title",
            due_date=new_due_date,
        ),
    )

    assert result.title == "Updated title"
    assert result.description == "Original description"
    assert result.developer_id == task.developer_id
    assert result.due_date == new_due_date
    assert result.status == Enams.StatusEnum.OPEN


def test_task_queries_and_missing_task():
    project_id = uuid4()
    developer_id = uuid4()
    assigned = make_task(project_id, developer_id)
    unassigned = make_task(project_id)
    repository = InMemoryTaskRepository([assigned, unassigned])
    service = Task_Service(repository)

    assert len(service.get_tasks_by_project(project_id)) == 2
    assert service.get_tasks_by_developer(developer_id)[0].id == assigned.id
    assert service.get_unassigned_tasks()[0].id == unassigned.id

    with pytest.raises(TaskNotFound):
        service.get_task(uuid4())


def test_search_tasks_combines_filters():
    project_id = uuid4()
    developer_id = uuid4()
    matching = make_task(project_id, developer_id)
    matching.title = "Fix login bug"
    matching.priority = Enams.PriorityEnum.HIGH
    matching.status = Enams.StatusEnum.IN_PROGRESS
    matching.due_date = datetime.now() + timedelta(days=5)
    repository = InMemoryTaskRepository([matching])
    service = Task_Service(repository)
    admin = User(
        id=uuid4(),
        username="search-admin",
        password="test-password",
        role=Enams.RoleEnum.ADMIN,
        name="Search Admin",
        phone="",
    )

    results = service.search_tasks(
        current_user=admin,
        search="login",
        status=Enams.StatusEnum.IN_PROGRESS,
        priority=Enams.PriorityEnum.HIGH,
        developer_id=developer_id,
        project_id=project_id,
        due_date=matching.due_date.date(),
    )

    assert [task.id for task in results] == [matching.id]


def test_claim_task_returns_assigned_task():
    developer_id = uuid4()
    developer = User(
        id=developer_id,
        username="claim-developer",
        password="hashed",
        role=Enams.RoleEnum.DEVELOPER,
        name="Claim Developer",
        phone="",
    )
    task = make_task()
    repository = InMemoryTaskRepository([task])
    service = Task_Service(repository)

    result = service.claim_task(task.id, developer)

    assert result.developer_id == developer_id
    assert result.status == Enams.StatusEnum.IN_PROGRESS


def test_non_developer_cannot_claim_task_in_service():
    viewer = User(
        id=uuid4(),
        username="claim-viewer",
        password="hashed",
        role=Enams.RoleEnum.VIEWER,
        name="Claim Viewer",
        phone="",
    )
    service = Task_Service(InMemoryTaskRepository([make_task()]))

    with pytest.raises(TaskClaimForbidden):
        service.claim_task(uuid4(), viewer)


def test_task_update_rejects_assignment_changes():
    with pytest.raises(ValidationError):
        TaskUpdate(developer_id=None)


def test_workflow_transitions_require_owner_and_valid_status():
    developer_id = uuid4()
    developer = User(
        id=developer_id,
        username="workflow-developer",
        password="hashed",
        role=Enams.RoleEnum.DEVELOPER,
        name="Workflow Developer",
        phone="",
    )
    admin = User(
        id=uuid4(),
        username="workflow-admin",
        password="hashed",
        role=Enams.RoleEnum.ADMIN,
        name="Workflow Admin",
        phone="",
    )
    task = make_task(developer_id=developer_id)
    task.status = Enams.StatusEnum.IN_PROGRESS
    repository = InMemoryTaskRepository([task])
    service = Task_Service(repository)

    submitted = service.submit_task(task.id, developer)
    assert submitted.status == Enams.StatusEnum.AWAITING_APPROVAL

    returned = service.return_task(task.id, admin, "Please fix the issue")
    assert returned.status == Enams.StatusEnum.RETURNED

    resumed = service.resume_task(task.id, developer)
    assert resumed.status == Enams.StatusEnum.IN_PROGRESS

    service.submit_task(task.id, developer)
    completed = service.approve_task(task.id, admin)
    assert completed.status == Enams.StatusEnum.COMPLETED
    assert completed.completed_at is not None


def test_workflow_rejects_wrong_owner_and_invalid_status():
    task = make_task(developer_id=uuid4())
    other_developer = User(
        id=uuid4(),
        username="other-developer",
        password="hashed",
        role=Enams.RoleEnum.DEVELOPER,
        name="Other Developer",
        phone="",
    )
    service = Task_Service(InMemoryTaskRepository([task]))

    with pytest.raises(TaskActionForbidden):
        service.submit_task(task.id, other_developer)

    with pytest.raises(TaskInvalidTransition):
        service.approve_task(
            task.id,
            User(
                id=uuid4(),
                username="workflow-admin-2",
                password="hashed",
                role=Enams.RoleEnum.ADMIN,
                name="Workflow Admin",
                phone="",
            ),
        )


def test_return_requires_nonblank_comment():
    admin = User(
        id=uuid4(),
        username="workflow-admin-3",
        password="hashed",
        role=Enams.RoleEnum.ADMIN,
        name="Workflow Admin",
        phone="",
    )
    task = make_task(developer_id=uuid4())
    service = Task_Service(InMemoryTaskRepository([task]))

    with pytest.raises(ValueError):
        service.return_task(task.id, admin, "  ")
