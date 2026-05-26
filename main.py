from flask import Flask
import pymysql
from setting_db.schemas import ma
from routes.view_routes import view_blueprint
from routes.user_routes import user_blueprint
from routes.config_routes import config_blueprint
from routes.component_routes import component_blueprint
from routes.pret_routes import pret_blueprint
from routes.auth_routes import auth_blueprint
from flask import request, redirect, url_for, session
from werkzeug.security import generate_password_hash
from setting_db.model import db, User
from setting_db.enume import StatutEmprunt
from setting_db.model import Categorie, Localisation, Materiel, Pret, User, db

app = Flask(__name__)
app.secret_key = "labo_pbl_mia_chiffrement_secret_2026_xyz"

DB_USER = "root"
DB_PASSWORD = "" 
DB_HOST = "localhost"
DB_PORT = "3306"  
DB_NAME = "db_mia"

app.config["SQLALCHEMY_DATABASE_URI"] = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


conn = pymysql.connect(host="localhost", user="root", password="")
cursor = conn.cursor()


cursor.execute("CREATE DATABASE IF NOT EXISTS db_mia CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
cursor.close()
conn.close()

db.init_app(app)
ma.init_app(app)



app.register_blueprint(view_blueprint)
app.register_blueprint(user_blueprint)
app.register_blueprint(config_blueprint)
app.register_blueprint(component_blueprint)
app.register_blueprint(pret_blueprint)
app.register_blueprint(auth_blueprint)

@app.before_request
def securite_gardien_global():
    # Liste des pages accessibles SANS être connecté
    pages_publiques = ['auth.login_page', 'auth.login_action', 'static']
    
    if request.endpoint in pages_publiques:
        return
        
    # Si l'utilisateur n'est pas connecté, on le renvoie au login
    if not session.get('is_admin'):
        return redirect(url_for('auth.login_page'))

"""
with app.app_context():
    db.create_all()  


    admin_existe = User.query.filter_by(role='administrateur').first()
    
    if not admin_existe:
        print("Initialisation du compte Administrateur par défaut...")
        admin_secu = User(
            nom="admin",
            email="admin@univ.fr",
            role="administrateur",
            num_carte=None,
            mot_de_passe=generate_password_hash("1234") 
        )
        db.session.add(admin_secu)
        db.session.commit()
        print("Compte Admin créé avec succès ! (Email: admin@univ.fr | MDP: admin123)")
"""      
"""
with app.app_context():
    try:
        db.create_all()
    
        # 2. Injection automatique de catégories et localisations de test si la base est vide
        if Categorie.query.count() == 0:
            cat1 = Categorie(nom="Oscilloscope")
            cat2 = Categorie(nom="Multimètre")
            db.session.add_all([cat1, cat2])
            
        if Localisation.query.count() == 0:
            loc1 = Localisation(etagere="Armoire A", niveau="1")  # 'etagere' au lieu d'armoire
            loc2 = Localisation(etagere="Armoire B", niveau="2")  # et chaînes de caractères "1" et "2"
            db.session.add_all([loc1, loc2])
            
        db.session.commit()
        print("=== [1] Base de données initialisée et données par défaut insérées ===")

       

    except Exception as e:
        print(e) 
""" 

if __name__ == '__main__':
    app.run(debug=True)

