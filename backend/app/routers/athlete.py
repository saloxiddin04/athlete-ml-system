import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, HTTPException, Query
from app.schemas.athlete_schema import (
    AthleteResponse,
    PredictionRequest,
    PredictionResponse,
    ClusterStatistics
)
from app.services.clustering_service import ClusteringService
from typing import List, Dict, Any
import os

router = APIRouter()

# Initialize clustering service
clustering_service = ClusteringService()

@router.get("/athletes", response_model=List[AthleteResponse])
async def get_athletes():
    """Get all athletes data"""
    try:
        df = clustering_service.get_clustered_data()
        # Remove cluster columns before returning
        df_response = df.drop(['Cluster', 'Cluster_Name', 'Cluster_Icon'], axis=1, errors='ignore')
        return df_response.to_dict(orient='records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cluster")
async def get_clusters():
    """Get clustering results with cluster names"""
    try:
        df = clustering_service.get_clustered_data()

        # Prepare response with cluster info
        result = []
        for _, row in df.iterrows():
            athlete_dict = row.drop(['Cluster', 'Cluster_Name', 'Cluster_Icon']).to_dict()
            # Convert numpy types to Python types
            for key, value in athlete_dict.items():
                if hasattr(value, 'item'):
                    athlete_dict[key] = value.item()

            cluster_id = int(row['Cluster'])
            cluster_info = clustering_service.get_cluster_info(cluster_id)

            result.append({
                "athlete": athlete_dict,
                "cluster_id": cluster_id,
                "cluster_name": cluster_info['name'],
                "cluster_icon": cluster_info['icon'],
                "cluster_color": cluster_info['color']
            })

        # Get cluster statistics, dendrogram, and model comparison
        stats = clustering_service.get_cluster_statistics()
        dendrogram = clustering_service.generate_dendrogram()
        summary = clustering_service.get_cluster_summary()
        model_comparison = clustering_service.get_model_comparison()

        return {
            "clusters": result,
            "statistics": stats,
            "dendrogram": dendrogram,
            "summary": summary,
            "model_comparison": model_comparison
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict", response_model=Dict[str, Any])
async def predict_cluster(athlete: PredictionRequest):
    """Predict cluster for a new athlete with cluster info"""
    try:
        athlete_data = athlete.dict()
        prediction = clustering_service.predict_new_athlete(athlete_data)

        return {
            "success": True,
            "prediction": prediction
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/train")
async def train_model():
    """Train new model"""
    try:
        df = clustering_service.retrain_model()
        summary = clustering_service.get_cluster_summary()

        return {
            "success": True,
            "message": "Model muvaffaqiyatli train qilindi",
            "num_athletes": len(df),
            "num_clusters": clustering_service.model.n_clusters,
            "clusters": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/model-info")
async def get_model_info():
    """Get model information"""
    try:
        clustering_service.get_clustered_data()
        summary = clustering_service.get_cluster_summary()

        return {
            "model_info": clustering_service.model.model_info,
            "cluster_summary": summary,
            "models_available": len(os.listdir('models')) if os.path.exists('models') else 0
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cluster-names")
async def get_cluster_names():
    """Get all cluster names and info"""
    try:
        return {
            "clusters": [
                {
                    "id": i,
                    **clustering_service.get_cluster_info(i)
                }
                for i in range(clustering_service.model.n_clusters)
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))