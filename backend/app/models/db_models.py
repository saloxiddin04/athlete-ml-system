from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base

class AdminUser(Base):
    __tablename__ = "admin_users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class Dataset(Base):
    __tablename__ = "datasets"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    is_trained = Column(Boolean, default=False)
    row_count = Column(Integer, default=0)
    column_count = Column(Integer, default=0)

class ModelResult(Base):
    __tablename__ = "model_results"
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, index=True)
    algorithm = Column(String)
    silhouette_score = Column(Float)
    davies_bouldin_score = Column(Float)
    cluster_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
