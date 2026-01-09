from fastapi import APIRouter, HTTPException, Depends
from app.models.api import ChatRequest, ChatResponse
from app.models.domain import ChatMessage, ChatSession
from app.core.database import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.services.vector_store import vector_store
from openai import AsyncOpenAI
import logging
from datetime import datetime
from typing import List

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize OpenAI Client (Async)
client = AsyncOpenAI(
    api_key=settings.SILICONFLOW_API_KEY,
    base_url=settings.SILICONFLOW_BASE_URL
)

@router.post("/", response_model=ChatResponse, summary="Chat with Knowledge Base")
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_session)
):
    """
    Chat endpoint that uses RAG (Retrieval-Augmented Generation).
    1. Retrieves relevant documents from Vector Store.
    2. Constructs a prompt with context.
    3. Queries LLM for an answer.
    4. Saves conversation if session_id is provided.
    """
    try:
        # 1. Retrieve
        logger.info(f"Chat Request: {request.query}")
        results = vector_store.query_with_sources(request.query, n_results=request.limit)
        
        context_str = ""
        sources = []
        
        if results:
            # Build Context String
            context_parts = []
            seen_urls = set()
            
            for i, item in enumerate(results):
                text = item.get("text", "")
                meta = item.get("metadata", {})
                
                context_parts.append(f"--- Document {i+1} ---\n{text}")
                
                # Collect Source URL
                url = meta.get("source_url") or meta.get("url")
                if url and url not in seen_urls:
                    sources.append(url)
                    seen_urls.add(url)
            
            context_str = "\n\n".join(context_parts)
        else:
            logger.info("No relevant documents found.")
            
        # 2. Generate
        system_prompt = (
            "You are a helpful knowledge base assistant. "
            "Answer the user's question based strictly on the provided context. "
            "If the answer is not in the context, politely say that you don't have that information in the knowledge base."
        )
        
        user_prompt = f"Context:\n{context_str}\n\nQuestion: {request.query}"

        # Streaming is possible but for simplicity we use non-streaming first
        response = await client.chat.completions.create(
            model=settings.CHAT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        answer = response.choices[0].message.content
        
        # 3. Save History (if session_id provided)
        if request.session_id:
            # Check if session exists
            session = await db.get(ChatSession, request.session_id)
            if session:
                # User Message
                user_msg = ChatMessage(
                    session_id=request.session_id,
                    role="user",
                    content=request.query
                )
                db.add(user_msg)
                
                # Assistant Message
                bot_msg = ChatMessage(
                    session_id=request.session_id,
                    role="assistant",
                    content=answer,
                    sources=sources
                )
                db.add(bot_msg)
                
                # Update Session timestamp and title (if it's new)
                session.updated_at = datetime.utcnow()
                if session.title == "New Chat":
                    # Simple auto-title: first 20 chars of query
                    session.title = request.query[:30] + "..." if len(request.query) > 30 else request.query
                    db.add(session)
                
                await db.commit()
        
        return ChatResponse(
            answer=answer,
            sources=sources,
            context=context_str if settings.DEBUG else None,
            session_id=request.session_id
        )

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
