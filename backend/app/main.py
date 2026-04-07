from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import athlete
from app.routers import admin
from app.routers import dataset
from app.routers import train
from app.database import engine, Base
from app.models import db_models
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Athlete Performance API", version="1.0.0")

# ... (CORS configuration remains the same)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(athlete.router, prefix="/api", tags=["athletes"])
app.include_router(admin.router, prefix="/api", tags=["admin"])
app.include_router(dataset.router, prefix="/api", tags=["datasets"])
app.include_router(train.router, prefix="/api", tags=["train"])

@app.on_event("startup")
async def startup_event():
    """Server ishga tushganda model borligini tekshirish"""
    print("\n" + "="*50)
    print("🚀 SERVER ISHGA TUSHMOQDA...")
    print("="*50)

    # Check if models directory exists and has files
    if os.path.exists('models'):
        model_files = [f for f in os.listdir('models') if f.endswith('.pkl')]
        if model_files:
            print(f"📦 Model topildi: {len(model_files)} ta fayl")
            print(f"   • {model_files[-1]}")  # Show latest
        else:
            print("⚠️  Model fayllari topilmadi. /api/train endpoint orqali train qiling.")
    else:
        os.makedirs('models', exist_ok=True)
        print("📁 'models' papkasi yaratildi")

    print("="*50 + "\n")

@app.get("/")
async def root():
    return {
        "message": "Athlete Performance Clustering & Classification System",
        "version": "1.0.0",
        "endpoints": {
            "athletes": "/api/athletes",
            "cluster": "/api/cluster",
            "predict": "/api/predict",
            "train": "/api/train",
            "model-info": "/api/model-info"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}