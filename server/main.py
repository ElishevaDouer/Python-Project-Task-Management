import uvicorn
from  fastapi import FastAPI, Response, Request
from server.Models import user
from server.Repositories.interfaces.interface_user_repository import I_User_Repository
from server.Repositories.orm import Base
from Controllers.user_controller import router
from DB.database import engine
from server.Repositories.user_repository import User_Repository
from server.Services.user_service import User_Service
from DB.database import create_session

Base.metadata.create_all(engine)

app = FastAPI(title="Library API")


user_service = User_Service(User_Repository(create_session()))
user_router = router(user_service)

app.include_router(user_router)



if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)