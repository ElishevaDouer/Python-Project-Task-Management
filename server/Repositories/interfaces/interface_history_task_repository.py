from abc import ABC, abstractmethod
from uuid import UUID

from server.Models.history_task import HistoryTask


class I_History_Task_Repository(ABC):
    @abstractmethod
    def get_history_by_task(self, task_id: UUID) -> list[HistoryTask]: ...
