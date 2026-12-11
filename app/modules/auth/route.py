from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db_session

from .service import handleGetUsers
from .schema import UserResponse

router = APIRouter(prefix="/auth", tags=["认证"])



@router.get('/getUsers', summary="获取所有用户", response_model=list[UserResponse])
async def get_users(db: Session = Depends(get_db_session)):
    return handleGetUsers(db)        
