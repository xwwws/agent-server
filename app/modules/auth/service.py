from sqlalchemy.orm import Session
from app.db.user_db_model import UserDB

"""
获取所有用户服务
"""

def handleGetUsers(db: Session):
    users = db.query(UserDB).all()
    return users
