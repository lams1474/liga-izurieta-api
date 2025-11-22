from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Cambia a True para usar PostgreSQL
USE_POSTGRES = False

if USE_POSTGRES:
    SQLALCHEMY_DATABASE_URL = "postgresql://user:pass@localhost/liga_db"
else:
    SQLALCHEMY_DATABASE_URL = "sqlite:///./liga.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False} if not USE_POSTGRES else {}
)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()
