from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from server.Models.Enams import PriorityEnum, StatusEnum
from server.Models.task import Task


class I_Task_Repository(ABC):
    @abstractmethod
    def get_task(self, task_id: UUID) -> Task | None: ...

    @abstractmethod
    def get_all_task(self) -> list[Task]: ...

    @abstractmethod
    def get_filtered_tasks(
        self,
        search: str | None = None,
        status: StatusEnum | None = None,
        priority: PriorityEnum | None = None,
        developer_id: UUID | None = None,
        project_id: UUID | None = None,
        due_date: date | None = None,
    ) -> list[Task]: ...

    @abstractmethod
    def get_tasks_by_project(self, project_id: UUID) -> list[Task]: ...

    @abstractmethod
    def get_tasks_by_developer(self, developer_id: UUID) -> list[Task]: ...

    @abstractmethod
    def get_unassigned_tasks(self) -> list[Task]: ...

    @abstractmethod
    def add_task(self, task: Task) -> Task: ...

    @abstractmethod
    def update_task(self, task: Task) -> Task: ...

    @abstractmethod
    def claim_task(self, task_id: UUID, developer_id: UUID) -> Task: ...

    @abstractmethod
    def transition_task(
        self,
        task_id: UUID,
        actor_id: UUID,
        expected_status: StatusEnum,
        new_status: StatusEnum,
        expected_developer_id: UUID | None = None,
        comment: str | None = None,
    ) -> Task: ...

    @abstractmethod
    def delete_task(self, task_id: UUID) -> Task | None: ...
