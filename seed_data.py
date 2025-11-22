from app.database import SessionLocal, engine, Base
from app import models
Base.metadata.create_all(bind=engine)
db = SessionLocal()
clubes = [
    "ATLANTE SC", "ATLANTE CD", "AGUILAS SC", "BARCELONA PUJILI",
    "CALVARIO", "COSMOS FC", "10 DE AGOSTO", "SAN ISIDRO",
    "SENEGAL", "LOS PANAS", "SPARTANOS FC", "JUVENTUS SC"
]
for nombre in clubes:
    if not db.query(models.Club).filter_by(nombre=nombre).first():
        db.add(models.Club(nombre=nombre))
if not db.query(models.Torneo).filter_by(nombre='Copa José I. Izurieta 2026').first():
    db.add(models.Torneo(nombre='Copa José I. Izurieta 2026', temporada='2026', disciplina='futbol', categoria='masculino'))
db.commit()
db.close()
print("Seed data created")
