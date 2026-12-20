from uuid import UUID

from fastapi import APIRouter, Depends

from server.Auth.auth_dependencies import get_current_user
from server.DB.dependencies import get_history_task_service
from server.Models.user import User
from server.Schemas.history_task_schema import HistoryTaskOut
from server.Services.history_task_service import HistoryTask_Service


def history_task_router() -> APIRouter:
    router = APIRouter(tags=["History"])

    @router.get(
        "/task/{task_id}/history",
        response_model=list[HistoryTaskOut],
    )
    def get_task_history(
        task_id: UUID,
        current_user: User = Depends(get_current_user),
        service: HistoryTask_Service = Depends(get_history_task_service),
    ) -> list[HistoryTaskOut]:
        return service.get_history_by_task(task_id, current_user)

    return router
