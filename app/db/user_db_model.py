from app.core.database import BaseDB, mapped_column, Mapped 
import uuid
from sqlalchemy import UUID, String, Integer
from datetime import datetime



class UserDB(BaseDB):
    __tablename__ = "users"

    # 用户 ID
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
        comment="用户ID"
    )

    # 邮箱
    email: Mapped[str] = mapped_column(
        String(255),
        unique=False,
        nullable=False,
        comment="邮箱"
    )


    # 状态
    status: Mapped[int] = mapped_column(
        Integer(),
        default=1,
        index=True,
        comment="状态 0: 禁用 1: 启用",
    )

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(
        default=datetime.now,
        comment="创建时间"
    )

    


