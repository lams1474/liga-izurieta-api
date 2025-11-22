from fastapi import APIRouter, Request, Form, Depends
from fastapi.templating import Jinja2Templates
from ..database import SessionLocal
from .. import models
from sqlalchemy.orm import Session
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/torneos", tags=["torneos"])
templates = Jinja2Templates(directory="app/templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def list_torneos(request: Request, db: Session = Depends(get_db)):
    torneos = db.query(models.Torneo).all()
    return templates.TemplateResponse("torneos.html", {"request": request, "torneos": torneos})

@router.post("/create")
def create_torneo(nombre: str = Form(...), temporada: str = Form(...), db: Session = Depends(get_db)):
    t = models.Torneo(nombre=nombre, temporada=temporada, disciplina='futbol', categoria='masculino')
    db.add(t); db.commit()
    return RedirectResponse(url="/torneos/", status_code=303)
