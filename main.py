from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router as chat_router
from db.database import init_db
import os
from dotenv import load_dotenv
import ssl

# Disable SSL verification for demo purposes (Windows Python SSL issue)
ssl._create_default_https_context = ssl._create_unverified_context

load_dotenv()

app = FastAPI(title="Sales Assistant Agent", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()


@app.get("/")
async def root():
    return {
        "message": "Sales Assistant Agent API",
        "endpoints": {
            "chat": "POST /api/chat/{user_id}",
            "history": "GET /api/chat/{user_id}/history",
            "delete_memory": "DELETE /api/chat/{user_id}/memory",
            "catalog": "GET /api/catalog",
            "health": "GET /api/health"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
