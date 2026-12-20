from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from server.Models import Enams
from server.Models.project import ProjectNotFound
from server.Models.task import (
    Task,
    TaskAssignmentImmutable,
    TaskInvalidTransition,
    TaskInUse,
    TaskNotClaimable,
    TaskNotFound,
)
from server.Models.user import UserNotFound
from server.Repositories.interfaces.interface_task_repository import I_Task_Repository
from server.Repositories.orm import (
    CommentRow,
    HistoryTasksRow,
    ProjectRow,
    TaskRow,
    UserRow,
)


class Task_Repository(I_Task_Repository):
    def __init__(self, session: Session):
        self.session = session

    def get_task(self, task_id: UUID) -> Task | None:
        row = self.session.get(TaskRow, task_id)
        return self._to_entity(row) if row else None

    def get_all_task(self) -> list[Task]:
        rows = self.session.scalars(select(TaskRow)).all()
        return [self._to_entity(row) for row in rows]
    def get_filtered_tasks(
        self,
        search: str | None = None,
        status: Enams.StatusEnum | None = None,
        priority: Enams.PriorityEnum | None = None,
        developer_id: UUID | None = None,
        project_id: UUID | None = None,
        due_date: date | None = None,
    ) -> list[Task]:
        statement = select(TaskRow)

        if search:
            text = f"%{search.strip()}%"
            statement = statement.where(
                or_(
                    TaskRow.title.ilike(text),
                    TaskRow.description.ilike(text),
                )
            )
        if status is not None:
            statement = statement.where(TaskRow.status == status)
        if priority is not None:
            statement = statement.where(TaskRow.priority == priority.value)
        if developer_id is not None:
            statement = statement.where(TaskRow.developer_id == developer_id)
        if project_id is not None:
            statement = statement.where(TaskRow.project_id == project_id)
        if due_date is not None:
            statement = statement.where(
                func.date(TaskRow.due_date) == due_date.isoformat()
            )

        rows = self.session.scalars(statement).all()
        return [self._to_entity(row) for row in rows]


    def get_tasks_by_project(self, project_id: UUID) -> list[Task]:
        rows = self.session.scalars(
            select(TaskRow).where(TaskRow.project_id == project_id)
        ).all()
        return [self._to_entity(row) for row in rows]

    def get_tasks_by_developer(self, developer_id: UUID) -> list[Task]:
        rows = self.session.scalars(
            select(TaskRow).where(TaskRow.developer_id == developer_id)
        ).all()
        return [self._to_entity(row) for row in rows]

    def get_unassigned_tasks(self) -> list[Task]:
        rows = self.session.scalars(
            select(TaskRow).where(TaskRow.developer_id.is_(None))
        ).all()
        return [self._to_entity(row) for row in rows]

    def add_task(self, task: Task) -> Task:
        self._validate_references(task)
        row = self._to_row(task)
        self.session.add(row)
        self._commit(task)
        return self._to_entity(row)

    def update_task(self, task: Task) -> Task:
        row = self.session.get(TaskRow, task.id)
        if row is None:
            raise TaskNotFound(task.id)

        if row.developer_id != task.developer_id:
            raise TaskAssignmentImmutable(task.id)
        self._validate_references(task)

        changes = []
        if row.title != task.title:
            changes.append((Enams.FieldsEnum.TITLE, row.title, task.title))
        if row.description != task.description:
            changes.append((Enams.FieldsEnum.DESCRIPTION, row.description, task.description))
        if row.priority != task.priority:
            changes.append((Enams.FieldsEnum.PRIORITY, str(row.priority), str(task.priority)))
        if row.due_date != task.due_date:
            changes.append((Enams.FieldsEnum.DUN_DATE, str(row.due_date), str(task.due_date)))

        row.project_id = task.project_id
        row.title = task.title
        row.description = task.description
        row.priority = task.priority
        row.status = task.status
        row.created_at = task.created_at
        row.due_date = task.due_date
        row.completed_at = task.completed_at
        row.developer_id = task.developer_id

        if changes:
            project = self.session.get(ProjectRow, task.project_id)
            now = datetime.now()
            self.session.add_all(
                [
                    HistoryTasksRow(
                        id=uuid4(),
                        task_id=task.id,
                        user_id=project.admin_id,
                        field=field,
                        old_value=old_value,
                        new_value=new_value,
                        created_at=now,
                    )
                    for field, old_value, new_value in changes
                ]
            )
        self._commit(task)
        return self._to_entity(row)

    def claim_task(self, task_id: UUID, developer_id: UUID) -> Task:
        developer = self.session.get(UserRow, developer_id)
        if developer is None:
            raise UserNotFound(developer_id)

        statement = (
            update(TaskRow)
            .where(
                TaskRow.id == task_id,
                TaskRow.status == Enams.StatusEnum.OPEN,
                TaskRow.developer_id.is_(None),
            )
            .values(
                developer_id=developer_id,
                status=Enams.StatusEnum.IN_PROGRESS,
            )
        )
        result = self.session.execute(statement)
        if result.rowcount != 1:
            self.session.rollback()
            if self.session.get(TaskRow, task_id) is None:
                raise TaskNotFound(task_id)
            raise TaskNotClaimable(task_id)

        now = datetime.now()
        self.session.add_all(
            [
                HistoryTasksRow(
                    id=uuid4(),
                    task_id=task_id,
                    user_id=developer_id,
                    field=Enams.FieldsEnum.DEVELOPER,
                    old_value="unassigned",
                    new_value=str(developer_id),
                    created_at=now,
                ),
                HistoryTasksRow(
                    id=uuid4(),
                    task_id=task_id,
                    user_id=developer_id,
                    field=Enams.FieldsEnum.STATUS,
                    old_value=Enams.StatusEnum.OPEN.value,
                    new_value=Enams.StatusEnum.IN_PROGRESS.value,
                    created_at=now,
                ),
            ]
        )
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise

        row = self.session.get(TaskRow, task_id)
        if row is None:
            raise TaskNotFound(task_id)
        return self._to_entity(row)

    def transition_task(
        self,
        task_id: UUID,
        actor_id: UUID,
        expected_status: Enams.StatusEnum,
        new_status: Enams.StatusEnum,
        expected_developer_id: UUID | None = None,
        comment: str | None = None,
    ) -> Task:
        conditions = [
            TaskRow.id == task_id,
            TaskRow.status == expected_status,
        ]
        if expected_developer_id is not None:
            conditions.append(TaskRow.developer_id == expected_developer_id)

        values = {"status": new_status}
        if new_status == Enams.StatusEnum.COMPLETED:
            values["completed_at"] = datetime.now()

        result = self.session.execute(
            update(TaskRow).where(*conditions).values(**values)
        )
        if result.rowcount != 1:
            self.session.rollback()
            if self.session.get(TaskRow, task_id) is None:
                raise TaskNotFound(task_id)
            raise TaskInvalidTransition(task_id)

        now = datetime.now()
        self.session.add(
            HistoryTasksRow(
                id=uuid4(),
                task_id=task_id,
                user_id=actor_id,
                field=Enams.FieldsEnum.STATUS,
                old_value=expected_status.value,
                new_value=new_status.value,
                created_at=now,
            )
        )
        if comment is not None:
            self.session.add(
                CommentRow(
                    id=uuid4(),
                    content=comment,
                    task_id=task_id,
                    user_id=actor_id,
                    created_at=now,
                )
            )

        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise

        row = self.session.get(TaskRow, task_id)
        if row is None:
            raise TaskNotFound(task_id)
        return self._to_entity(row)

    def delete_task(self, task_id: UUID) -> Task | None:
        row = self.session.get(TaskRow, task_id)
        if row is None:
            raise TaskNotFound(task_id)

        task = self._to_entity(row)
        try:
            self.session.execute(
                CommentRow.__table__.delete().where(CommentRow.task_id == task_id)
            )
            self.session.execute(
                HistoryTasksRow.__table__.delete().where(
                    HistoryTasksRow.task_id == task_id
                )
            )
            self.session.delete(row)
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise TaskInUse(task_id)
        return task

    def _commit(self, task: Task) -> None:
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise

    def _validate_references(self, task: Task) -> None:
        if self.session.get(ProjectRow, task.project_id) is None:
            raise ProjectNotFound(task.project_id)
        if (
            task.developer_id is not None
            and self.session.get(UserRow, task.developer_id) is None
        ):
            raise UserNotFound(task.developer_id)

    @staticmethod
    def _to_entity(row: TaskRow) -> Task:
        return Task(
            id=row.id,
            project_id=row.project_id,
            title=row.title,
            description=row.description,
            priority=row.priority,
            status=row.status,
            created_at=row.created_at,
            due_date=row.due_date,
            completed_at=row.completed_at,
            developer_id=row.developer_id,
            developer_name=row.developer.name if row.developer else None,
        )

    @staticmethod
    def _to_row(task: Task) -> TaskRow:
        return TaskRow(
            id=task.id,
            project_id=task.project_id,
            title=task.title,
            description=task.description,
            priority=task.priority,
            status=task.status,
            created_at=task.created_at,
            due_date=task.due_date,
            completed_at=task.completed_at,
            developer_id=task.developer_id,
        )