from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select, desc
from typing import List
from datetime import datetime
import uuid

from app.core.database import get_session
from app.models.domain import ChatSession, ChatMessage
from app.models.api import SessionCreate, SessionRead, SessionUpdate, MessageRead

router = APIRouter()

@router.post("/", response_model=SessionRead, summary="Create a new chat session")
async def create_session(
    session_in: SessionCreate,
    db: AsyncSession = Depends(get_session)
):
    new_session = ChatSession(title=session_in.title or "New Chat")
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    return new_session

@router.get("/", response_model=List[SessionRead], summary="List all chat sessions")
async def list_sessions(
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(get_session)
):
    query = select(ChatSession).order_by(desc(ChatSession.updated_at)).offset(offset).limit(limit)
    result = await db.execute(query)
    sessions = result.scalars().all()
    return sessions

@router.get("/{session_id}", response_model=SessionRead)
async def get_session_by_id(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_session)
):
    session = await db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.patch("/{session_id}", response_model=SessionRead, summary="Update session title")
async def update_session(
    session_id: uuid.UUID,
    session_in: SessionUpdate,
    db: AsyncSession = Depends(get_session)
):
    session = await db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session.title = session_in.title
    session.updated_at = datetime.utcnow() # Update timestamp
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session

@router.delete("/{session_id}", status_code=204, summary="Delete a session")
async def delete_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_session)
):
    session = await db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Cascade delete messages (manually if not handled by DB)
    # SQLModel doesn't always handle cascade delete automatically depending on DB driver
    # Safer to delete messages first
    stmt = select(ChatMessage).where(ChatMessage.session_id == session_id)
    result = await db.execute(stmt)
    messages = result.scalars().all()
    for msg in messages:
        await db.delete(msg)
        
    await db.delete(session)
    await db.commit()
    return None

@router.get("/{session_id}/messages", response_model=List[MessageRead], summary="Get session history")
async def get_session_messages(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_session)
):
    session = await db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    query = select(ChatMessage).where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at)
    result = await db.execute(query)
    messages = result.scalars().all()
    return messages
