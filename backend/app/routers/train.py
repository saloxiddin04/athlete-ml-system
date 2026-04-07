from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.db_models import Dataset, ModelResult
import os
from app.services.clustering_service import ClusteringService
from app.routers.admin import get_current_admin

router = APIRouter()

@router.post("/")
async def train_new_datasets(db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    datasets = db.query(Dataset).filter(Dataset.is_trained == False).all()
    if not datasets:
        return {"msg": "Barcha datasetlar train qilingan"}
    
    results = []
    for ds in datasets:
        file_path = os.path.join("dataset", ds.filename)
        if not os.path.exists(file_path):
            continue
        
        service = ClusteringService()
        try:
            df, labels, comp_results = service.model.train_full_pipeline(file_path)
            
            for r in comp_results:
                model_result = ModelResult(
                    dataset_id=ds.id,
                    algorithm=r["algorithm"],
                    silhouette_score=r["silhouette_score"],
                    davies_bouldin_score=r["davies_bouldin_score"],
                    cluster_count=service.model.n_clusters
                )
                db.add(model_result)
            
            service.model.save_models()
            
            ds.is_trained = True
            db.commit()
            
            results.append({"dataset_id": ds.id, "filename": ds.filename, "status": "trained"})
        except Exception as e:
            print(f"Error training {ds.filename}: {str(e)}")
            continue
            
    return {"trained_datasets": results}

@router.get("/results/{dataset_id}")
async def get_results(dataset_id: int, db: Session = Depends(get_db)):
    results = db.query(ModelResult).filter(ModelResult.dataset_id == dataset_id).all()
    if not results:
        return []
    return results
