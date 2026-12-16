from abc import ABC, abstractmethod
from uuid import UUID

from server.Models.history_task import HistoryTask


class I_History_Task_Repository(ABC):
    @abstractmethod
    def get_history_task(self, history_task_id: UUID) -> HistoryTask | None: ...

    @abstractmethod
    def get_all_history_task(self) -> list[HistoryTask] | None: ...

    @abstractmethod
    def add_history_task(self, history_task: HistoryTask) -> None: ...

    @abstractmethod
    def update_history_task(self, history_task: HistoryTask) -> None: ...

    @abstractmethod
    def delete_history_task(self, history_task_id: UUID) -> HistoryTask | None: ...
