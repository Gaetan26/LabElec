let html5QrcodeScanner = null;

function changerMode(mode) {
    const btnListe = document.getElementById('btn-mode-liste');
    const btnScan = document.getElementById('btn-mode-scan');
    const zoneListe = document.getElementById('zone-liste');
    const zoneScan = document.getElementById('zone-scan');
    const inputMateriel = document.getElementById('materiel_id');

    if (mode === 'scan') {
        // Mode Scan activé : mise à jour des classes CSS et visibilité
        btnScan.classList.add('btn-mode-active');
        btnScan.classList.remove('btn-mode-inactive');
        btnListe.classList.add('btn-mode-inactive');
        btnListe.classList.remove('btn-mode-active');
        
        zoneListe.style.display = 'none';
        zoneScan.style.display = 'block';
        inputMateriel.removeAttribute('required'); // Désactive l'obligation sur la liste cachée
        demarrerScanner();
    } else {
        // Mode Liste Manuel activé
        btnListe.classList.add('btn-mode-active');
        btnListe.classList.remove('btn-mode-inactive');
        btnScan.classList.add('btn-mode-inactive');
        btnScan.classList.remove('btn-mode-active');
        
        zoneListe.style.display = 'block';
        zoneScan.style.display = 'none';
        inputMateriel.setAttribute('required', 'required');
        arreterScanner();
    }
}

function demarrerScanner() {
    if (html5QrcodeScanner === null) {
        document.getElementById('btn-toggle-camera').style.display = 'none';
        
        html5QrcodeScanner = new Html5Qrcode("reader");
        const config = { fps: 10, qrbox: { width: 250, height: 250 } };
        
        // Lance la caméra arrière (environment) en priorité sur mobile, sinon webcam PC
        html5QrcodeScanner.start(
            { facingMode: "environment" }, 
            config,
            onScanSuccess
        ).catch(err => {
            console.error("Erreur de caméra :", err);
            alert("Impossible d'accéder à la caméra. Vérifiez les autorisations.");
            changerMode('liste');
        });
    }
}

function arreterScanner() {
    if (html5QrcodeScanner) {
        html5QrcodeScanner.stop().then(() => {
            html5QrcodeScanner = null;
            document.getElementById('btn-toggle-camera').style.display = 'inline-block';
            document.getElementById('reader').innerHTML = '';
        }).catch(err => console.error("Erreur arrêt caméra :", err));
    }
}

function onScanSuccess(decodedText, decodedResult) {
    // Étape 1 : Vérifier si un emprunteur a d'abord été choisi
    const utilisateurId = document.getElementById('utilisateur_id').value;
    if (!utilisateurId) {
        alert("⚠️ Veuillez d'abord choisir l'emprunteur avant de scanner l'appareil !");
        arreterScanner();
        changerMode('liste');
        return;
    }

    const cleanedText = decodedText.trim();
    const selectElement = document.getElementById('materiel_id');
    let trouve = false;

    // Étape 2 : Chercher la correspondance du QR Code dans les options de la liste
    for (let i = 0; i < selectElement.options.length; i++) {
        let option = selectElement.options[i];
        if (option.getAttribute('data-qr') === cleanedText) {
            if (option.disabled) {
                alert(`⚠️ L'appareil [${cleanedText}] est détecté mais il n'est pas disponible (Déjà emprunté ou en maintenance).`);
                return;
            }
            selectElement.value = option.value;
            trouve = true;
            break;
        }
    }

    if (trouve) {
        // Petit effet visuel de succès
        document.getElementById('scan-feedback').innerText = `✅ QR Code Validé : ${cleanedText}`;
        arreterScanner();
        
        // Soumission automatique du formulaire après 1 seconde pour aller vite !
        setTimeout(() => {
            document.getElementById('empruntForm').submit();
        }, 1000);
    } else {
        alert(`❌ QR Code [${cleanedText}] inconnu dans la base de données du laboratoire.`);
    }
}