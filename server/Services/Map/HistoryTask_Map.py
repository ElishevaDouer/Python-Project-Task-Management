from datetime import datetime
from uuid import uuid4

from server.Models.history_task import HistoryTask
from server.Repositories.orm import HistoryTasksRow
from server.Schemas.history_task_schema import HistoryTaskIn, HistoryTaskOut


def HistoryTask_in_to_HistoryTask(history_in: HistoryTaskIn) -> HistoryTask:
    return HistoryTask(
        id=uuid4(),
        task_id=history_in.task_id,
        user_id=history_in.user_id,
        field=history_in.field,
        old_value=history_in.old_value,
        new_value=history_in.new_value,
        created_at=datetime.now(),
    )


def HistoryTask_row_to_HistoryTask(row: HistoryTasksRow) -> HistoryTask:
    return HistoryTask(
        id=row.id,
        task_id=row.task_id,
        user_id=row.user_id,
        field=row.field,
        old_value=row.old_value,
        new_value=row.new_value,
        created_at=row.created_at,
    )


def HistoryTask_to_HistoryTask_row(history: HistoryTask) -> HistoryTasksRow:
    return HistoryTasksRow(
        id=history.id,
        task_id=history.task_id,
        user_id=history.user_id,
        field=history.field,
        old_value=history.old_value,
        new_value=history.new_value,
        created_at=history.created_at,
    )


def HistoryTask_to_HistoryTask_out(history: HistoryTask) -> HistoryTaskOut:
    return HistoryTaskOut(
        id=history.id,
        task_id=history.task_id,
        user_id=history.user_id,
        field=history.field,
        old_value=history.old_value,
        new_value=history.new_value,
        created_at=history.created_at,
        user_name=history.user_name,
        old_display_value=history.old_display_value,
        new_display_value=history.new_display_value,
    )
