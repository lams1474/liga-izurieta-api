from sqlalchemy import Column, Integer, String, Date, Enum, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from .database import Base
import enum, datetime

class CategoryEnum(str, enum.Enum):
    masculino = 'masculino'
    femenino = 'femenino'
    sub12 = 'sub12'

class DisciplineEnum(str, enum.Enum):
    futbol = 'futbol'
    futsala = 'futsala'

class Club(Base):
    __tablename__ = 'clubs'
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, nullable=False)
    ciudad = Column(String, nullable=True)
    sello_path = Column(String, nullable=True)

class Player(Base):
    __tablename__ = 'players'
    id = Column(Integer, primary_key=True, index=True)
    nombres = Column(String, nullable=False)
    cedula = Column(String, unique=True, nullable=False)
    fecha_nacimiento = Column(Date, nullable=True)
    foto_path = Column(String, nullable=True)

class PlayerParticipation(Base):
    __tablename__ = 'player_participation'
    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey('players.id'))
    club_id = Column(Integer, ForeignKey('clubs.id'))
    disciplina = Column(Enum(DisciplineEnum))
    categoria = Column(Enum(CategoryEnum))
    numero = Column(Integer)
    activo = Column(Boolean, default=True)

    player = relationship('Player', backref='participaciones')
    club = relationship('Club', backref='participantes')

class Torneo(Base):
    __tablename__ = 'torneos'
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, nullable=False)
    temporada = Column(String, nullable=True)
    disciplina = Column(Enum(DisciplineEnum))
    categoria = Column(Enum(CategoryEnum))
    activo = Column(Boolean, default=True)

class ClubTorneo(Base):
    __tablename__ = 'club_torneo'
    id = Column(Integer, primary_key=True, index=True)
    club_id = Column(Integer, ForeignKey('clubs.id'))
    torneo_id = Column(Integer, ForeignKey('torneos.id'))
    participa = Column(Boolean, default=True)

class Match(Base):
    __tablename__ = 'matches'
    id = Column(Integer, primary_key=True, index=True)
    torneo_id = Column(Integer, ForeignKey('torneos.id'))
    fase = Column(String)
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    club_local_id = Column(Integer, ForeignKey('clubs.id'))
    club_visitante_id = Column(Integer, ForeignKey('clubs.id'))
    marcador_local = Column(Integer, default=0)
    marcador_visitante = Column(Integer, default=0)
