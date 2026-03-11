from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import athlete
import os

app = FastAPI(title="Athlete Performance API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(athlete.router, prefix="/api", tags=["athletes"])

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