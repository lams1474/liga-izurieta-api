from fastapi import APIRouter, Request, Form, UploadFile, File, Depends
from fastapi.templating import Jinja2Templates
from ..database import SessionLocal
from .. import models
from sqlalchemy.orm import Session
import os

router = APIRouter(prefix="/jugadores", tags=["jugadores"])
templates = Jinja2Templates(directory="app/templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def list_players(request: Request, db: Session = Depends(get_db)):
    players = db.query(models.Player).all()
    return templates.TemplateResponse("jugadores.html", {"request": request, "players": players})

@router.post("/create")
def create_player(nombres: str = Form(...), cedula: str = Form(...), file: UploadFile = File(None), db: Session = Depends(get_db)):
    foto = None
    if file:
        os.makedirs("app/static/clubes", exist_ok=True)
        dest = f"app/static/clubes/{cedula}_{file.filename}"
        with open(dest, "wb") as f:
            f.write(file.file.read())
        foto = dest
    player = models.Player(nombres=nombres, cedula=cedula, fecha_nacimiento=None, foto_path=foto)
    db.add(player); db.commit()
    return RedirectResponse(url="/jugadores/", status_code=303)
