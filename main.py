from fastapi import FastAPI
from app.services.assignment_services import UPLOAD_DIRECTORY
from fastapi.staticfiles import StaticFiles
from app.routers.assignment_routers import router as assignment_router
import os


app = FastAPI()

os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)

app.mount('/storage', StaticFiles(directory='storage'), name='storage')


app.include_router(assignment_router)

