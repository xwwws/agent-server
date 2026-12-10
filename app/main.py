from fastapi import FastAPI
from app.modules.auth.route import router as auth_router

app = FastAPI()



@app.get("/")
def app_start():
    print(f"app was started")
    return "app was running"

app.include_router(auth_router)