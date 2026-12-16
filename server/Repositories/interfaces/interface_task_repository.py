from abc import ABC, abstractmethod
from uuid import UUID

from server.Models.task import Task


class I_Task_Repository(ABC):
    @abstractmethod
    def get_task(self, task_id: UUID) -> Task | None: ...

    @abstractmethod
    def get_all_task(self) -> list[Task] | None: ...

    @abstractmethod
    def add_task(self, task: Task) -> None: ...

    @abstractmethod
    def update_task(self, task: Task) -> None: ...

    @abstractmethod
    def delete_task(self, task_id: UUID) -> Task | None: ...
