# Où mettre chaque fichier, et publier depuis un téléphone

Ne copiez aucun code à la main : le ZIP contient déjà chaque fichier à sa place.

    digitext/
    ├─ .github/workflows/android.yml   fabrication de l'APK
    ├─ www/index.html                  l'application
    ├─ www/native-files.js             enregistrement Android
    ├─ native/*.java                   code Android (copié automatiquement)
    ├─ scripts/setup-android.js
    ├─ tests/test_save.py
    ├─ docs/                           guide et rapport
    ├─ package.json, capacitor.config.json
    └─ README.md, LICENSE, CHANGELOG.md, .gitignore, .gitattributes

Le dossier `android/` est créé par GitHub : ne l'ajoutez pas.

## 1. Sur GitHub (navigateur)
1. **New repository** : nom `digitext`, sans README.
2. Settings → Secrets and variables → Actions → **New repository secret** :
   nom `DEBUG_KEYSTORE_B64`, valeur = tout le texte de `CLE-SECRETE-ne-pas-publier.txt`.
   Gardez ce fichier en lieu sûr et ne l'ajoutez jamais au dépôt.
3. Settings (de votre compte) → Developer settings → Personal access tokens (classic) :
   créez un jeton avec `repo` et `workflow`.

## 2. Avec Termux (placez le ZIP dans Téléchargements)

    pkg install git unzip
    termux-setup-storage
    cd ~
    unzip ~/storage/downloads/digitext-projet.zip
    cd digitext
    git init
    git config user.name "Votre nom"
    git config user.email "vous@exemple.com"
    git add .
    git commit -m "Première version"
    git branch -M main
    git remote add origin https://github.com/VOTRE_COMPTE/digitext.git
    git push -u origin main

Mot de passe demandé = le jeton.

## 3. Récupérer l'APK
Onglet **Actions** → **APK Android** → exécution verte → artefact `digitext-apk`.
En rouge : ouvrez l'étape en échec et copiez le message d'erreur.

## Modifier plus tard
    cd ~/digitext
    git pull
    git add .
    git commit -m "Description"
    git push
