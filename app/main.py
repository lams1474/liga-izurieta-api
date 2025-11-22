from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .database import engine, Base, SessionLocal
from . import models
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Liga José I. Izurieta API")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def index(request: Request, db: Session = Depends(get_db)):
    torneos = db.query(models.Torneo).all()
    return templates.TemplateResponse("index.html", {"request": request, "torneos": torneos})

# Routers
from .routers import clubes, jugadores, torneos, actas
app.include_router(clubes.router)
app.include_router(jugadores.router)
app.include_router(torneos.router)
app.include_router(actas.router)
