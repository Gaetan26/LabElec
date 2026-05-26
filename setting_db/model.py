
from .enume import EtatMateriel, StatutEmprunt
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, UniqueConstraint, func, Enum
from flask_sqlalchemy import SQLAlchemy



Base = declarative_base()
db = SQLAlchemy(model_class=Base)

class User(Base):
    __tablename__ = 'utilisateurs'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    role = Column(String(20), nullable=False, default='etudiant') 
    num_carte = Column(String(50), nullable=True, unique=True)    
    mot_de_passe = Column(String(255), nullable=True)             
    prets = relationship('Pret', backref='utilisateur', lazy=True)





class Categorie(Base):
    __tablename__ = 'categories'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False, unique=True)
    materiels = relationship('Materiel', backref='categorie', lazy=True)

class Materiel(Base):
    __tablename__ = 'materiels'
    id = Column(Integer, primary_key=True)
    code_qr = Column(String(50), nullable=False, unique=True) 
    nom = Column(String(150), nullable=False)
    etat = Column(Enum(EtatMateriel), nullable=False, default= EtatMateriel.DISPONIBLE) 
    categorie_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    localisation_id = Column(Integer, ForeignKey('localisations.id'), nullable=False)
    image_url = Column(String(255), nullable=True, default="/static/images/default_device.png")
    prets = relationship('Pret', backref='materiel', lazy=True)

class Localisation(Base):
    __tablename__ = 'localisations'
    __table_args__ = (UniqueConstraint('etagere', 'niveau', name='_etagere_niveau_uc'),)
    id = Column(Integer, primary_key=True)
    etagere = Column(String(50), nullable=False) 
    niveau = Column(String(50), nullable=False)  
    materiels = relationship('Materiel', backref='localisation', lazy=True)

class Pret(db.Model):
    __tablename__ = 'prets'
    id = Column(Integer, primary_key=True)
    date_emprunt = Column(DateTime, nullable=False, default=func.current_timestamp())
    date_retour = Column(DateTime, nullable=True)               
    statut = Column(Enum(StatutEmprunt), nullable=False, default= StatutEmprunt.EN_COURS) 

    # Clés étrangères (Qui a pris Quoi)
    utilisateur_id = Column(Integer, ForeignKey('utilisateurs.id'), nullable=False)
    materiel_id = Column(Integer, ForeignKey('materiels.id'), nullable=False)

class Component(db.Model):
    __tablename__ = 'composants'
    id = Column(db.Integer, primary_key=True)
    nom = Column(db.String(100), nullable=False)            # ex: 'Résistance 220Ω'
    quantite_stock = Column(db.Integer, nullable=False, default=0)

