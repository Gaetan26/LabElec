from flask import request
from flask_restful import Resource
from setting_db.model import db,  Materiel, EtatMateriel
from setting_db.model import Materiel
from setting_db.schemas import materiels_schema, materiel_schema


class ResourceMaterielList(Resource):
    """Gère la liste des matériels et l'ajout de nouveaux appareils"""
    def get(self):
        tous_les_materiels = Materiel.query.all()
        return materiels_schema.dump(tous_les_materiels), 200

    def post(self):
        donnees = request.get_json()
        nouveau_materiel = materiel_schema.load(donnees, session=db.session)
        db.session.add(nouveau_materiel)
        db.session.commit()
        return {"message": "Matériel ajouté avec succès", "data": materiel_schema.dump(nouveau_materiel)}, 21

class ResourceMateriel(Resource):
    """Gère un matériel précis via son QR CODE scanné"""
    def get(self, code_qr):
        materiel = Materiel.query.filter_by(code_qr=code_qr).first()
        if not materiel:
            return {"message": "Matériel introuvable pour ce QR Code"}, 404
        return materiel_schema.dump(materiel), 200

    def put(self, code_qr):
        materiel = Materiel.query.filter_by(code_qr=code_qr).first()
        if not materiel:
            return {"message": "Matériel introuvable"}, 404
        
        donnees = request.get_json()
        if 'nom' in donnees: materiel.nom = donnees['nom']
        if 'etat' in donnees: 
            # On convertit le texte reçu en Enum
            materiel.etat = EtatMateriel(donnees['etat'])
        
        db.session.commit()
        return {"message": "Matériel mis à jour", "data": materiel_schema.dump(materiel)}, 200

    def delete(self, code_qr):
        materiel = Materiel.query.filter_by(code_qr=code_qr).first()
        if not materiel:
            return {"message": "Matériel introuvable"}, 404
        db.session.delete(materiel)
        db.session.commit()
        return {"message": "Matériel supprimé du système"}, 200