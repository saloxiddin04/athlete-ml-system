from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class AthleteBase(BaseModel):
    Age: int
    Weight: float
    Height: float
    Avg_BPM: int
    Session_Duration: float
    Calories_Burned: int

class AthleteCreate(AthleteBase):
    pass

class AthleteResponse(BaseModel):
    Age: int
    Gender: str
    Weight: float
    Height: float
    Max_BPM: int
    Avg_BPM: int
    Resting_BPM: int
    Session_Duration: float
    Calories_Burned: int
    Workout_Type: str

    class Config:
        from_attributes = True

class ClusterInfo(BaseModel):
    id: int
    name: str
    description: str
    color: str
    icon: str

class ClusterResponse(BaseModel):
    athlete: AthleteResponse
    cluster_id: int
    cluster_name: str
    cluster_info: ClusterInfo

class PredictionRequest(AthleteBase):
    pass

class PredictionResponse(BaseModel):
    cluster_id: int
    cluster_name: str
    cluster_info: ClusterInfo
    confidence: float

class ClusterStatistics(BaseModel):
    size: int
    percentage: float
    avg_age: float
    avg_weight: float
    avg_height: float
    avg_calories: float
    workout_types: Dict[str, int]
    athletes: List[Dict[str, Any]]