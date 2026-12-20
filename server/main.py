import uvicorn
from fastapi import FastAPI

from server.Controllers.auth_controller import auth_router
from server.Controllers.comment_controller import comment_router
from server.Controllers.history_task_controller import history_task_router
from server.Controllers.project_controller import project_router
from server.Controllers.task_controller import task_router
from server.Controllers.user_controller import user_router
from server.DB.database import engine
from server.Exceptions.handlers import register_exception_handlers
from server.Middleware.authentication_middleware import (
    register_authentication_middleware,
)
from server.Repositories.orm import Base

Base.metadata.create_all(engine)

app = FastAPI(title="Library API")
register_exception_handlers(app)
register_authentication_middleware(app)

app.include_router(user_router())
app.include_router(auth_router())
app.include_router(project_router())
app.include_router(task_router())
app.include_router(comment_router())
app.include_router(history_task_router())

if __name__ == "__main__":
    uvicorn.run("server.main:app", host="127.0.0.1", port=8000, reload=True)