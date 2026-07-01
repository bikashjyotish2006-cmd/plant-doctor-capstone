import os
import shutil
from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import engine, get_db
import models
from ai_core import analyze_plant_health

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Plant Doctor AI Core API")

# Ensure storage folder path exists safely
UPLOAD_DIR = "static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.post("/plants/")
def create_plant(name: str, location: str, db: Session = Depends(get_db)):
    db_plant = models.Plant(name=name, location=location, species="Detecting...")
    db.add(db_plant)
    db.commit()
    db.refresh(db_plant)
    return db_plant

@app.get("/plants/")
def list_plants(db: Session = Depends(get_db)):
    return db.query(models.Plant).all()

@app.post("/plants/{plant_id}/diagnose")
async def diagnose_plant(
    plant_id: int,
    description: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    plant = db.query(models.Plant).filter(models.Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
        
    file_location = os.path.join(UPLOAD_DIR, f"plant_{plant_id}_{file.filename}")
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    with open(file_location, "rb") as image_file:
        img_bytes = image_file.read()
        
    try:
        ai_result = analyze_plant_health(img_bytes, description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    if "### 🌿 Plant Identification" in ai_result:
        lines = ai_result.split("\n")
        for line in lines:
            if "Identification" not in line and (line.strip().startswith("-") or line.strip().startswith("*") or len(line.strip()) > 5):
                plant.species = line.replace("#", "").replace("*", "").replace("-", "").strip()[:50]
                break

    new_log = models.HealthLog(plant_id=plant_id, image_path=file_location, diagnosis=ai_result, care_plan=ai_result)
    db.add(new_log)
    db.commit()
    return {"ai_analysis": ai_result}

@app.get("/plants/{plant_id}/history")
def get_plant_history(plant_id: int, db: Session = Depends(get_db)):
    return db.query(models.HealthLog).filter(models.HealthLog.plant_id == plant_id).order_by(models.HealthLog.created_at.desc()).all()