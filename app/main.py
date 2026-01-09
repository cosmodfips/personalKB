from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
from app.config import settings
from app.routers import tasks, chat, sessions
from app.services.queue import worker

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: 启动后台任务 Worker
    worker_task = asyncio.create_task(worker.start())
    print("Background worker started.")
    yield
    # Shutdown: 停止 Worker
    print("Stopping background worker...")
    worker.stop()
    # 等待 Worker 真正结束 (避免 uvicorn 卡死)
    try:
        # 给 worker 一点时间退出
        await asyncio.wait_for(worker_task, timeout=5.0)
    except asyncio.TimeoutError:
        print("Worker shutdown timed out, forcing cancel.")
        worker_task.cancel()
        try:
            await worker_task
        except asyncio.CancelledError:
            pass
    except Exception as e:
        print(f"Error during worker shutdown: {e}")
    print("Background worker stopped.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS Configuration
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Mount Static Files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# 注册路由
app.include_router(tasks.router, prefix=f"{settings.API_V1_STR}/tasks", tags=["Tasks"])
app.include_router(chat.router, prefix=f"{settings.API_V1_STR}/chat", tags=["Chat"])
app.include_router(sessions.router, prefix=f"{settings.API_V1_STR}/sessions", tags=["Sessions"])

@app.get("/")
async def root():
    # Redirect root to landing page
    return RedirectResponse(url="/static/landing.html")

@app.get("/dashboard")
async def dashboard():
    # Shortcut to dashboard
    return RedirectResponse(url="/static/dashboard.html")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
