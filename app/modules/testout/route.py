import datetime
from fastapi import APIRouter
from app.core.security import verifyUserToken



router = APIRouter(
    prefix="/testout",
    tags=["测试输出"]
)

@router.get('/', summary="test")
def test():
    return {
        "message": verifyUserToken("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI3MTI1YmQ5Zi0xNWRhLTRiMDktYTAyOC01MTJkMDIyNzQ3ZDIiLCJqdGkiOiI2NzVkYzMwZi1kMTQ0LTQwOTAtYWMzNi0yMzI3MTNmY2FiZjgiLCJpdGEiOjE3OTcyMTQ0MDU3MzMsImV4cCI6MTc5NzgxOTIwNTczM30.tfaVIgUZ7U4_tgNeulPfDI8fPZHiG6qRAjZCO5CpWRY")
    }