from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import joinedload, selectinload

from app.api.deps import CurrentUser, DbSession
from app.models.conversation import Conversation, Message
from app.schemas.conversation import (
    ConversationDetail,
    ConversationSummary,
    ListingSummary,
    MessageCreate,
    MessageRead,
)
from app.schemas.listing import SellerSummary

router = APIRouter(prefix="/conversations", tags=["messaging"])

# Eager-loads everything a summary or detail view needs in one round trip.
# Loading the full message list just to compute a preview/unread count is
# wasteful at real scale (a SQL aggregate would be better) but is simple and
# plenty fast for a conversation list of this app's size.
_EAGER_LOAD = (
    selectinload(Conversation.messages),
    joinedload(Conversation.listing),
    joinedload(Conversation.buyer),
    joinedload(Conversation.seller),
)


def _to_summary(conversation: Conversation, viewer_id: int) -> ConversationSummary:
    other_party = conversation.seller if viewer_id == conversation.buyer_id else conversation.buyer
    unread_count = sum(
        1 for m in conversation.messages if m.sender_id != viewer_id and m.read_at is None
    )
    last_message = conversation.messages[-1] if conversation.messages else None
    return ConversationSummary(
        id=conversation.id,
        listing=ListingSummary.model_validate(conversation.listing),
        other_party=SellerSummary.model_validate(other_party),
        last_message=MessageRead.model_validate(last_message) if last_message else None,
        unread_count=unread_count,
        created_at=conversation.created_at,
    )


def _to_detail(conversation: Conversation) -> ConversationDetail:
    return ConversationDetail(
        id=conversation.id,
        listing=ListingSummary.model_validate(conversation.listing),
        buyer=SellerSummary.model_validate(conversation.buyer),
        seller=SellerSummary.model_validate(conversation.seller),
        messages=[MessageRead.model_validate(m) for m in conversation.messages],
        created_at=conversation.created_at,
    )


def _get_conversation_or_404(
    conversation_id: int, current_user_id: int, db: DbSession
) -> Conversation:
    stmt = select(Conversation).options(*_EAGER_LOAD).where(Conversation.id == conversation_id)
    conversation = db.scalars(stmt).unique().first()
    if conversation is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Conversation not found")
    if current_user_id not in (conversation.buyer_id, conversation.seller_id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not a participant in this conversation")
    return conversation


@router.get("", response_model=list[ConversationSummary])
def list_conversations(current_user: CurrentUser, db: DbSession) -> list[ConversationSummary]:
    stmt = (
        select(Conversation)
        .options(*_EAGER_LOAD)
        .where(
            or_(
                Conversation.buyer_id == current_user.id,
                Conversation.seller_id == current_user.id,
            )
        )
    )
    conversations = db.scalars(stmt).unique().all()

    def last_activity(c: Conversation) -> datetime:
        return c.messages[-1].created_at if c.messages else c.created_at

    conversations = sorted(conversations, key=last_activity, reverse=True)
    return [_to_summary(c, current_user.id) for c in conversations]


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(
    conversation_id: int, current_user: CurrentUser, db: DbSession
) -> ConversationDetail:
    conversation = _get_conversation_or_404(conversation_id, current_user.id, db)

    unread = [
        m for m in conversation.messages if m.sender_id != current_user.id and m.read_at is None
    ]
    if unread:
        now = datetime.now(UTC)
        for message in unread:
            message.read_at = now
        db.commit()

    return _to_detail(conversation)


@router.post(
    "/{conversation_id}/messages", response_model=MessageRead, status_code=status.HTTP_201_CREATED
)
def reply_to_conversation(
    conversation_id: int, payload: MessageCreate, current_user: CurrentUser, db: DbSession
) -> Message:
    conversation = _get_conversation_or_404(conversation_id, current_user.id, db)
    message = Message(conversation_id=conversation.id, sender_id=current_user.id, body=payload.body)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
