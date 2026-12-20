from uuid import UUID

from server.Models import Enams
from server.Models.history_task import HistoryTaskForbidden
from server.Models.task import Task, TaskNotFound
from server.Models.user import User
from server.Repositories.interfaces.interface_history_task_repository import (
    I_History_Task_Repository,
)
from server.Repositories.interfaces.interface_task_repository import I_Task_Repository
from server.Schemas.history_task_schema import HistoryTaskOut
from server.Services.Map.HistoryTask_Map import (
    HistoryTask_to_HistoryTask_out,
)


class HistoryTask_Service:
    def __init__(
        self,
        history_repository: I_History_Task_Repository,
        task_repository: I_Task_Repository,
    ):
        self.history_repository = history_repository
        self.task_repository = task_repository

    def get_history_by_task(
        self,
        task_id: UUID,
        current_user: User,
    ) -> list[HistoryTaskOut]:
        task = self.task_repository.get_task(task_id)
        if task is None:
            raise TaskNotFound(task_id)
        if not self._can_view_history(task, current_user):
            raise HistoryTaskForbidden(task_id)

        history = self.history_repository.get_history_by_task(task_id)
        return [
            HistoryTask_to_HistoryTask_out(record)
            for record in history
        ]

    @staticmethod
    def _can_view_history(task: Task, user: User) -> bool:
        if user.role == Enams.RoleEnum.ADMIN:
            return True
        return user.role == Enams.RoleEnum.DEVELOPER and (
            task.developer_id == user.id
            or (
                task.developer_id is None
                and task.status == Enams.StatusEnum.OPEN
            )
        )
