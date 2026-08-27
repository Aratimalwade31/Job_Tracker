import enum
from datetime import datetime
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Column, DateTime, Enum, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# 1. DATABASE SETUP
DATABASE_URL = "sqlite:///./job_tracker.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 2. SQLALCHEMY MODELS
class ApplicationStatus(str, enum.Enum):
    SAVED = "Saved"
    APPLIED = "Applied"
    INTERVIEWING = "Interviewing"
    OFFER = "Offer"
    REJECTED = "Rejected"

class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(100), nullable=False)
    job_title = Column(String(100), nullable=False)
    job_url = Column(String(255), nullable=True)
    location = Column(String(100), nullable=True)
    salary_range = Column(String(50), nullable=True)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.SAVED, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# 3. PYDANTIC SCHEMAS
class JobApplicationBase(BaseModel):
    company_name: str
    job_title: str
    job_url: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    status: Optional[ApplicationStatus] = ApplicationStatus.SAVED
    notes: Optional[str] = None

class JobApplicationCreate(JobApplicationBase):
    pass

class JobApplicationUpdate(BaseModel):
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    job_url: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    status: Optional[ApplicationStatus] = None
    notes: Optional[str] = None

class JobApplicationResponse(JobApplicationBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# 4. FASTAPI APP & ROUTES
app = FastAPI(title="Job Application Tracker")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/applications", response_model=JobApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(app_data: JobApplicationCreate, db: Session = Depends(get_db)):
    db_item = JobApplication(**app_data.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@app.get("/api/applications", response_model=List[JobApplicationResponse])
def read_applications(db: Session = Depends(get_db)):
    return db.query(JobApplication).order_by(JobApplication.created_at.desc()).all()

@app.get("/api/applications/{app_id}", response_model=JobApplicationResponse)
def read_application(app_id: int, db: Session = Depends(get_db)):
    db_item = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Application not found")
    return db_item

@app.patch("/api/applications/{app_id}", response_model=JobApplicationResponse)
def update_application(app_id: int, app_data: JobApplicationUpdate, db: Session = Depends(get_db)):
    db_item = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Application not found")
    
    update_data = app_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item

@app.delete("/api/applications/{app_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(app_id: int, db: Session = Depends(get_db)):
    db_item = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(db_item)
    db.commit()
    return None

# Serve index.html on root path
@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    with open("index.html", "r") as f:
        return f.read()

# Serve static files (style.css, script.jsx)
app.mount("/", StaticFiles(directory="."), name="static")