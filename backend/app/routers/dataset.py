import os
import shutil
import pandas as pd
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.db_models import Dataset
from app.schemas.dataset_schema import DatasetResponse
from app.routers.admin import get_current_admin

router = APIRouter(prefix="/datasets", tags=["datasets"])

UPLOAD_DIR = "dataset"

@router.post("/upload", response_model=DatasetResponse)
async def upload_dataset(
    file: UploadFile = File(...), 
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_admin)
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Faqat CSV fayllar yuklanishi mumkin")
    
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # Read the csv to get row/col count
        df = pd.read_csv(file_path)
        row_count = len(df)
        column_count = len(df.columns)
        
        # Save to DB
        db_dataset = Dataset(
            filename=file.filename,
            row_count=row_count,
            column_count=column_count,
            is_trained=False
        )
        db.add(db_dataset)
        db.commit()
        db.refresh(db_dataset)
        
        return db_dataset
    except Exception as e:
        # If error reading CSV, clean it up
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=400, detail=f"CSV o'qishda xatolik: {str(e)}")

@router.get("/", response_model=List[DatasetResponse])
def get_datasets(db: Session = Depends(get_db)):
    datasets = db.query(Dataset).order_by(Dataset.uploaded_at.desc()).all()
    return datasets
