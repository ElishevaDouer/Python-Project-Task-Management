from datetime import date
from uuid import UUID

from server.Models import Enams
from server.Models.Enams import RoleEnum
from server.Models.task import (
    TaskActionForbidden,
    TaskClaimForbidden,
    TaskInvalidTransition,
    TaskNotFound,
)
from server.Models.user import User
from server.Repositories.interfaces.interface_task_repository import I_Task_Repository
from server.Schemas.task_schema import TaskIn, TaskOut, TaskUpdate
from server.Services.Map.Task_Map import (
    Task_in_to_Task,
    Task_to_Task_out,
)


class Task_Service:
    def __init__(self, repo: I_Task_Repository):
        self.repo = repo

    def get_task(self, task_id: UUID) -> TaskOut:
        task = self.repo.get_task(task_id)
        if task is None:
            raise TaskNotFound(task_id)
        return Task_to_Task_out(task)

    def get_all_tasks(self) -> list[TaskOut]:
        tasks = self.repo.get_all_task()
        return [Task_to_Task_out(task) for task in tasks]

    def search_tasks(
        self,
        current_user: User,
        search: str | None = None,
        status: Enams.StatusEnum | None = None,
        priority: Enams.PriorityEnum | None = None,
        developer_id: UUID | None = None,
        project_id: UUID | None = None,
        due_date: date | None = None,
    ) -> list[TaskOut]:
        tasks = self.repo.get_filtered_tasks(
            search=search,
            status=status,
            priority=priority,
            developer_id=developer_id,
            project_id=project_id,
            due_date=due_date,
        )

        if current_user.role == RoleEnum.ADMIN:
            visible_tasks = tasks
        elif current_user.role == RoleEnum.DEVELOPER:
            visible_tasks = [
                task
                for task in tasks
                if task.developer_id == current_user.id
                or (
                    task.developer_id is None
                    and task.status == Enams.StatusEnum.OPEN
                )
            ]
        else:
            visible_tasks = tasks

        return [Task_to_Task_out(task) for task in visible_tasks]

    def get_tasks_by_project(self, project_id: UUID) -> list[TaskOut]:
        tasks = self.repo.get_tasks_by_project(project_id)
        return [Task_to_Task_out(task) for task in tasks]

    def get_tasks_by_developer(self, developer_id: UUID) -> list[TaskOut]:
        tasks = self.repo.get_tasks_by_developer(developer_id)
        return [Task_to_Task_out(task) for task in tasks]

    def get_unassigned_tasks(self) -> list[TaskOut]:
        tasks = self.repo.get_unassigned_tasks()
        return [Task_to_Task_out(task) for task in tasks]

    def claim_task(self, task_id: UUID, developer: User) -> TaskOut:
        if developer.role != RoleEnum.DEVELOPER:
            raise TaskClaimForbidden()
        task = self.repo.claim_task(task_id, developer.id)
        return Task_to_Task_out(task)

    def submit_task(self, task_id: UUID, developer: User) -> TaskOut:
        task = self._get_task_for_transition(task_id)
        self._ensure_assigned_developer(task, developer)
        self._ensure_status(task, Enams.StatusEnum.IN_PROGRESS)
        updated = self.repo.transition_task(
            task_id=task_id,
            actor_id=developer.id,
            expected_status=Enams.StatusEnum.IN_PROGRESS,
            new_status=Enams.StatusEnum.AWAITING_APPROVAL,
            expected_developer_id=developer.id,
        )
        return Task_to_Task_out(updated)

    def approve_task(self, task_id: UUID, admin: User) -> TaskOut:
        self._ensure_role(admin, RoleEnum.ADMIN)
        task = self._get_task_for_transition(task_id)
        self._ensure_status(task, Enams.StatusEnum.AWAITING_APPROVAL)
        updated = self.repo.transition_task(
            task_id=task_id,
            actor_id=admin.id,
            expected_status=Enams.StatusEnum.AWAITING_APPROVAL,
            new_status=Enams.StatusEnum.COMPLETED,
        )
        return Task_to_Task_out(updated)

    def return_task(self, task_id: UUID, admin: User, content: str) -> TaskOut:
        self._ensure_role(admin, RoleEnum.ADMIN)
        comment = content.strip()
        if not comment:
            raise ValueError("Return comment cannot be blank")
        task = self._get_task_for_transition(task_id)
        self._ensure_status(task, Enams.StatusEnum.AWAITING_APPROVAL)
        updated = self.repo.transition_task(
            task_id=task_id,
            actor_id=admin.id,
            expected_status=Enams.StatusEnum.AWAITING_APPROVAL,
            new_status=Enams.StatusEnum.RETURNED,
            comment=comment,
        )
        return Task_to_Task_out(updated)

    def resume_task(self, task_id: UUID, developer: User) -> TaskOut:
        task = self._get_task_for_transition(task_id)
        self._ensure_assigned_developer(task, developer)
        self._ensure_status(task, Enams.StatusEnum.RETURNED)
        updated = self.repo.transition_task(
            task_id=task_id,
            actor_id=developer.id,
            expected_status=Enams.StatusEnum.RETURNED,
            new_status=Enams.StatusEnum.IN_PROGRESS,
            expected_developer_id=developer.id,
        )
        return Task_to_Task_out(updated)

    def add_task(self, task_in: TaskIn) -> TaskOut:
        task = Task_in_to_Task(task_in)
        created = self.repo.add_task(task)
        return Task_to_Task_out(created)

    def update_task(
        self,
        task_id: UUID,
        task_update: TaskUpdate,
    ) -> TaskOut:
        existing = self.repo.get_task(task_id)
        if existing is None:
            raise TaskNotFound(task_id)

        if task_update.title is not None:
            existing.title = task_update.title
        if task_update.description is not None:
            existing.description = task_update.description
        if task_update.priority is not None:
            existing.priority = task_update.priority
        if task_update.due_date is not None:
            existing.due_date = task_update.due_date

        updated = self.repo.update_task(existing)
        return Task_to_Task_out(updated)

    def delete_task(self, task_id: UUID) -> None:
        self.repo.delete_task(task_id)

    def _get_task_for_transition(self, task_id: UUID):
        task = self.repo.get_task(task_id)
        if task is None:
            raise TaskNotFound(task_id)
        return task

    @staticmethod
    def _ensure_role(user: User, role: RoleEnum) -> None:
        if user.role != role:
            raise TaskActionForbidden()

    @classmethod
    def _ensure_assigned_developer(cls, task, developer: User) -> None:
        cls._ensure_role(developer, RoleEnum.DEVELOPER)
        if task.developer_id != developer.id:
            raise TaskActionForbidden()

    @staticmethod
    def _ensure_status(task, expected_status: Enams.StatusEnum) -> None:
        if task.status != expected_status:
            raise TaskInvalidTransition(task.id)
