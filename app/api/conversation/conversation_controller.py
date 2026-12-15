from fastapi import APIRouter

from app.api import deps
from app.api.conversation.conversation_service import ConversationService
from app.common.response import ApiResponse, success


router = APIRouter(
    prefix='/conversation',
    tags=['会话']
)

@router.get('', summary='获取当前用户会话列表',response_model=ApiResponse[str])
def getUserConversations(db: deps.DB_Dep, user: deps.CurrentUser) :
    return success(ConversationService(db).getConfersationsByUserID(userId=user.id))

@router.post("", summary="创建新会话")
def createNewConversation(db: deps.DB_Dep, user: deps.CurrentUser):
    return success(ConversationService(db).createConversation(userId=user.id))


