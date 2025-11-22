from fastapi import APIRouter, Request, Form, UploadFile, File, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from ..database import SessionLocal
from .. import models
from sqlalchemy.orm import Session
import os

router = APIRouter(prefix="/clubes", tags=["clubes"])
templates = Jinja2Templates(directory="app/templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def list_clubs(request: Request, db: Session = Depends(get_db)):
    clubs = db.query(models.Club).all()
    return templates.TemplateResponse("clubes.html", {"request": request, "clubs": clubs})

@router.post("/create")
def create_club(nombre: str = Form(...), file: UploadFile = File(None), db: Session = Depends(get_db)):
    sello_path = None
    if file:
        os.makedirs("app/static/clubes", exist_ok=True)
        dest = f"app/static/clubes/{nombre.replace(' ','_')}_{file.filename}"
        with open(dest, "wb") as f:
            f.write(file.file.read())
        sello_path = dest
    club = models.Club(nombre=nombre, sello_path=sello_path)
    db.add(club)
    db.commit()
    return RedirectResponse(url="/clubes/", status_code=303)
