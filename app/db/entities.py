
from sqlalchemy.orm import relationship

from app.core.database import BaseDB, mapped_column, Mapped
import uuid
from sqlalchemy import JSON, TEXT, DateTime, ForeignKey, String, SmallInteger, func
from datetime import datetime

def new_uuid(): 
    return str(uuid.uuid4())

class User(BaseDB):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid, comment="用户id")
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=True, comment="邮箱")
    status: Mapped[int] = mapped_column(SmallInteger(),default=1,index=True,comment="状态 0: 禁用 1: 启用")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    conversations: Mapped[list["Conversation"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class Conversation(BaseDB):
    __tablename__ = "conversations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid, comment="用户id")
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), default="新的会话")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


    user: Mapped[User] = relationship(back_populates='conversations')
    messages: Mapped[list["Message"]] = relationship(back_populates="conversation", cascade="all,  delete-orphan")

class Message(BaseDB):
    __tablename__ = "messages"
    id: Mapped[str] = mapped_column(String(36), default=new_uuid, primary_key=True, comment="主键ID")
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"), index=True)
    content:Mapped[str] = mapped_column(TEXT)
    role: Mapped[str] = mapped_column(String(32), nullable=False, comment="消息角色")
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    conversation: Mapped[Conversation] = relationship(back_populates="messages")



