# ========================================================
# 2. GESTION DES PRÊTS 
# ========================================================


from flask import request
from flask_restful import Resource
from setting_db.model import db,  Materiel, EtatMateriel
from datetime import datetime
from setting_db.model import Materiel
from setting_db.model import db,  Materiel, Pret,  EtatMateriel, StatutEmprunt
from setting_db.schemas import pret_schema, prets_schema


class ResourcePretList(Resource):
    """Affiche tous les prêts et permet de créer un NOUVEL EMPRUNT"""
    def get(self):
        tous_les_prets = Pret.query.all()
        return prets_schema.dump(tous_les_prets), 200

    def post(self):
        """
        Situation : L'admin tape l'ID de l'étudiant et le QR code du matériel.
        Format JSON attendu : { "utilisateur_id": 1, "code_qr": "MAT_0012" }
        """
        donnees = request.get_json()
        
        # 1. On cherche le matériel via le QR code fourni
        materiel = Materiel.query.filter_by(code_qr=donnees.get('code_qr')).first()
        if not materiel:
            return {"message": "Le QR Code ne correspond à aucun matériel"}, 404
        
        # 2. Sécurité : Vérifier si l'appareil n'est pas déjà en panne ou emprunté
        if materiel.etat == EtatMateriel.EN_PANNE:
            return {"message": "Impossible d'emprunter : ce matériel est en panne"}, 400
        
        pret_existant = Pret.query.filter_by(materiel_id=materiel.id, statut=StatutEmprunt.EN_COURS).first()
        if pret_existant:
            return {"message": "Ce matériel est déjà en cours d'emprunt par quelqu'un d'autre"}, 400

        # 3. Création du prêt
        nouveau_pret = Pret(
            utilisateur_id=donnees.get('utilisateur_id'),
            materiel_id=materiel.id,
            statut=StatutEmprunt.EN_COURS
        )
        db.session.add(nouveau_pret)
        db.session.commit()
        
        return {"message": "Emprunt validé avec succès !", "pret": pret_schema.dump(nouveau_pret)}, 201


class ResourcePretRetour(Resource):
    """Gère uniquement le RETOUR d'un matériel via son QR code"""
    def put(self, code_qr):
        """Situation : L'étudiant ramène l'objet, l'admin scanne le QR code"""
        materiel = Materiel.query.filter_by(code_qr=code_qr).first()
        if not materiel:
            return {"message": "Matériel introuvable"}, 404
            
        # On cherche le prêt actif pour ce matériel
        pret_actif = Pret.query.filter_by(materiel_id=materiel.id, statut=StatutEmprunt.EN_COURS).first()
        if not pret_actif:
            return {"message": "Aucun emprunt en cours n'a été trouvé pour ce matériel"}, 400
            
        # On clôture le prêt
        pret_actif.statut = StatutEmprunt.RETOURNE
        pret_actif.date_retour = datetime.now()
        db.session.commit()
        
        return {"message": "Le matériel a bien été réceptionné et le prêt est clôturé."}, 200