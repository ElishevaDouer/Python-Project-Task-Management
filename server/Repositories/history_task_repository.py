from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from server.Models.history_task import HistoryTask
from server.Repositories.interfaces.interface_history_task_repository import (
    I_History_Task_Repository,
)
from server.Repositories.orm import HistoryTasksRow
from server.Services.Map.HistoryTask_Map import HistoryTask_row_to_HistoryTask


class HistoryTask_Repository(I_History_Task_Repository):
    def __init__(self, session: Session):
        self.session = session

    def get_history_by_task(self, task_id: UUID) -> list[HistoryTask]:
        rows = self.session.scalars(
            select(HistoryTasksRow)
            .where(HistoryTasksRow.task_id == task_id)
            .order_by(HistoryTasksRow.created_at, HistoryTasksRow.id)
        ).all()
        return [HistoryTask_row_to_HistoryTask(row) for row in rows]
