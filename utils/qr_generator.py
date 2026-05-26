
import qrcode
import io
from PIL import Image, ImageDraw, ImageFont

def generer_qr_materiel(nom_materiel, code_unique):
    """
    Génère un QR Code en mémoire sous forme de fichier téléchargeable.
    Ajoute le nom du matériel en entête sur l'image.
    """
    # 1. Génération du QR Code de base
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(code_unique)
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white").convert('RGB')
    
    # 2. Création d'une nouvelle image plus grande pour accueillir le texte en haut
    largeur_qr, hauteur_qr = img_qr.size
    hauteur_entete = 40  # Espace alloué pour le texte
    
    img_finale = Image.new('RGB', (largeur_qr, hauteur_qr + hauteur_entete), 'white')
    
    # 3. Écriture du nom du matériel sur l'entête
    draw = ImageDraw.Draw(img_finale)
    
    # Tentative de chargement d'une police par défaut lisible
    try:
        font = ImageFont.load_default()
    except IOError:
        font = None
        
    # On tronque le nom s'il est trop long pour l'image
    texte_affiche = nom_materiel if len(nom_materiel) <= 25 else nom_materiel[:22] + "..."
    
    # Centrage rudimentaire du texte
    draw.text((15, 12), f"LABO: {texte_affiche}", fill="black", font=font)
    
    # 4. Assemblage : On colle le QR code juste en dessous du texte
    img_finale.paste(img_qr, (0, hauteur_entete))
    
    # 5. Sauvegarde de l'image finale dans un flux de bytes temporaire (mémoire active)
    flux_fichier = io.BytesIO()
    img_finale.save(flux_fichier, 'PNG')
    flux_fichier.seek(0)
    
    return flux_fichier