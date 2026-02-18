from sqlalchemy import create_engine, Column, String, DateTime, JSON 
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

SQLALCHEMY_DATABASE_URL="sqlite:///./blog.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
sessionLocal = sessionmaker(autocommit= False, autoflush= False, bind=engine)

Base = declarative_base()

class PostModel(Base):
    __tablename__= "posts"

    id = Column(String, primary_key= True, index=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, index=True)
    content = Column(JSON)
    status =Column(String, default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

Base.metadata.create_all(bind=engine)

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()