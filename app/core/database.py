from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, mapped_column, Mapped
from datetime import datetime
from app.core.config import config

DATABASE_URL = f"postgresql://{config.DB_USER}:{config.DB_PASSWORD}@{config.DB_HOST}:{config.DB_PORT}/{config.DB_NAME}"
print("数据库配置:--------------------------")
print(DATABASE_URL)
print("--------------------------")
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

class BaseDB(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)


def get_db_session():
    """
    获取数据库会话
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


