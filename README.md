# Liga José I. Izurieta - Versión mínima

1) Crear entorno:
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate

2) Instalar dependencias:
pip install -r requirements.txt

3) Crear seed:
python seed_data.py

4) Correr servidor:
uvicorn app.main:app --reload

Abrir http://127.0.0.1:8000
