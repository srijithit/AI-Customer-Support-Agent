from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import auth_router, users_router, documents_router, chat_router, speech_router, admin_router

# Create database tables (Useful for dev if not using alembic yet)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Enterprise AI Customer Support Agent",
    description="API for the AI Customer Support Platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins in development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(users_router.router)
app.include_router(documents_router.router)
app.include_router(chat_router.router)
app.include_router(speech_router.router)
app.include_router(admin_router.router)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "version": "1.0.0"}

@app.get("/metrics", tags=["System"])
async def metrics():
    # Placeholder for Prometheus metrics or custom metrics
    return {"status": "ok", "users": 0, "conversations": 0}
