import datetime

from fastapi import APIRouter



router = APIRouter(
    prefix="/testout",
    tags=["测试输出"]
)

@router.get('/', summary="test")
def test():
    return {
        "message": datetime.datetime.now() + datetime.timedelta(minutes=20)
    }