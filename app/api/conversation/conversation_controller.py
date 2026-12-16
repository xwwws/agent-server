from typing import Annotated

from fastapi import APIRouter, Query

from app.api import deps
from app.api.conversation.conversation_schema import ConversationResponse
from app.api.conversation.conversation_service import ConversationService
from app.common.response import ApiResponse, success


router = APIRouter(
    prefix='/conversation',
    tags=['会话']
)

@router.get('', summary='获取当前用户会话列表', response_model=ApiResponse[list[ConversationResponse]])
def getUserConversations(db: deps.DB_Dep, user: deps.CurrentUser) :
    return success(ConversationService(db).getConfersationsByUserID(userId=user.id))


@router.delete("", summary="删除会话", response_model=ApiResponse[None])
def delConversation(
    db: deps.DB_Dep,
    conversationId: Annotated[str, Query(description='会话id')],
    user: deps.CurrentUser
):
    return success(ConversationService(db).delConversation(conversationId=conversationId, userId=user.id))    

# 不允许用户创建会话  发送消息没有会话的话自动创建新会话
# 
# @router.post("", summary="创建新会话", response_model=ApiResponse[ConversationResponse])
# def createNewConversation(db: deps.DB_Dep, user: deps.CurrentUser):
#     return success(ConversationService(db).createConversation(userId=user.id))


