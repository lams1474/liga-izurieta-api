from fastapi import APIRouter, Request, Form, Depends
from fastapi.templating import Jinja2Templates
from ..database import SessionLocal
from .. import models
from sqlalchemy.orm import Session
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import datetime

router = APIRouter(prefix="/actas", tags=["actas"])
templates = Jinja2Templates(directory="app/templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/form/{match_id}")
def acta_form(request: Request, match_id: int, db: Session = Depends(get_db)):
    return templates.TemplateResponse("acta_form.html", {"request": request, "match_id": match_id})

@router.post("/generate")
def generate_acta(match_id: int = Form(...), club_local: str = Form(...), club_visit: str = Form(...), players_local: str = Form(...), players_visit: str = Form(...)):
    ts = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    out = f"acta_{ts}.pdf"
    c = canvas.Canvas(out, pagesize=A4)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(60, 800, "LIGA DEPORTIVA BARRIAL JOSÉ I. IZURIETA")
    c.setFont("Helvetica", 10)
    c.drawString(60, 785, f"Match ID: {match_id}  Fecha: {datetime.datetime.now().date()}")
    c.drawString(60, 765, f"Local: {club_local}  Visitante: {club_visit}")
    c.drawString(60, 740, "Jugadores Local:")
    y = 720
    for i, line in enumerate(players_local.split("|")):
        c.drawString(60, y - i*14, line)
    c.drawString(320, 740, "Jugadores Visitante:")
    for i, line in enumerate(players_visit.split("|")):
        c.drawString(320, 720 - i*14, line)
    c.showPage(); c.save()
    return {"pdf": out}
