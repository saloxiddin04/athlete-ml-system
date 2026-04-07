from pydantic import BaseModel
from datetime import datetime

class DatasetBase(BaseModel):
    filename: str

class DatasetCreate(DatasetBase):
    pass

class DatasetResponse(DatasetBase):
    id: int
    uploaded_at: datetime
    is_trained: bool
    row_count: int
    column_count: int
    
    class Config:
        from_attributes = True
