from sqlalchemy import create_engine, Column, Integer, String, JSON, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import datetime

POSTGRES_USER = os.getenv("POSTGRES_USER", "shopify_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "shopify_pass")
POSTGRES_DB = os.getenv("POSTGRES_DB", "shopify_db")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")

DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:5432/{POSTGRES_DB}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class ProductBrief(Base):
    __tablename__ = "product_briefs"

    id = Column(Integer, primary_key=True, index=True)
    cluster_id = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    product_name = Column(String)
    description = Column(String)
    key_features = Column(JSON) # List of strings
    suggested_price = Column(String) # e.g. "$99"
    estimated_lost_revenue = Column(Float)
    status = Column(String, default="generated") # generated, approved, rejected

class GapCluster(Base):
    __tablename__ = "gap_clusters"
    
    id = Column(Integer, primary_key=True, index=True)
    cluster_id = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    representative_queries = Column(JSON) # List of strings
    size = Column(Integer)
    avg_distance = Column(Float)

def init_db():
    Base.metadata.create_all(bind=engine)
    print("PostgreSQL tables created.")
