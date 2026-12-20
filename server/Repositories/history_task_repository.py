from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from server.Models import Enams
from server.Models.history_task import HistoryTask
from server.Repositories.interfaces.interface_history_task_repository import (
    I_History_Task_Repository,
)
from server.Repositories.orm import HistoryTasksRow, UserRow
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
        referenced_ids = {row.user_id for row in rows}
        developer_ids = set()
        for row in rows:
            if row.field != Enams.FieldsEnum.DEVELOPER:
                continue
            for value in (row.old_value, row.new_value):
                try:
                    developer_ids.add(UUID(value))
                except ValueError:
                    continue
        referenced_ids.update(developer_ids)

        names = {
            user.id: user.name
            for user in self.session.scalars(
                select(UserRow).where(UserRow.id.in_(referenced_ids))
            ).all()
        } if referenced_ids else {}

        history_items = []
        for row in rows:
            history = HistoryTask_row_to_HistoryTask(row)
            history.user_name = names.get(row.user_id, "משתמש לא זמין")
            history.old_display_value = self._display_value(
                row.field, row.old_value, names
            )
            history.new_display_value = self._display_value(
                row.field, row.new_value, names
            )
            history_items.append(history)
        return history_items

    @staticmethod
    def _display_value(field, value: str, names: dict[UUID, str]) -> str:
        if field != Enams.FieldsEnum.DEVELOPER:
            labels = {
                Enams.FieldsEnum.STATUS: {
                    "open": "פתוחה",
                    "in_progress": "בעבודה",
                    "awaiting_approval": "ממתינה לאישור",
                    "returned": "הוחזרה לתיקון",
                    "completed": "הושלמה",
                },
                Enams.FieldsEnum.PRIORITY: {
                    "critical": "קריטית",
                    "high": "גבוהה",
                    "medium": "בינונית",
                    "low": "נמוכה",
                },
            }
            return labels.get(field, {}).get(value, value)
        if value == "unassigned":
            return "לא משויך"
        try:
            developer_id = UUID(value)
        except ValueError:
            return "מפתח לא זמין"
        return names.get(developer_id, "מפתח לא זמין")
