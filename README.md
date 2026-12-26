# DIGITEXT

Traitement de texte : mise en forme, styles, tableaux, images, polices téléchargeables, thèmes, impression, import et export (.docx, .odt, .html, .txt).

## Installer l'APK (sans ordinateur)
1. Envoyez le projet sur GitHub (voir plus bas).
2. Onglet **Actions** → **APK Android** → dernière exécution réussie.
3. Téléchargez l'artefact `digitext-apk`, décompressez-le et installez `app-debug.apk`.

Ajoutez d'abord le secret `DEBUG_KEYSTORE_B64` (voir `docs/GUIDE.md`) pour installer les mises à jour sans désinstaller. Sauvegardez tout de même vos données avant.

## Développement
Prérequis : Node 22, JDK 21, Android Studio (SDK).

    npm install
    npm run android:init     # une seule fois
    npm run android:sync     # après chaque modification
    npm run android:apk
    npm start                # essai dans le navigateur, http://localhost:8080

Tests :

    pip install playwright && playwright install chromium
    npm test

## Enregistrement
| Action | Effet |
|---|---|
| Enregistrer (nouveau document) | choix du format, puis sélecteur Android (nom et emplacement) |
| Enregistrer (déjà lié) | réécrit le même fichier |
| Enregistrer sous | nouveau fichier ; l'original n'est pas touché |
| Ouvrir un fichier | lie le document à son fichier d'origine ; confirmation au premier remplacement |

Dans un navigateur sans accès aux fichiers, seul un téléchargement est possible.

## Architecture
- `www/index.html` : l'application (interface, éditeur, formats, polices, brouillons IndexedDB)
- `www/native-files.js` : pont entre l'application et Android
- `native/` : plugin Java (Storage Access Framework, impression)
- `scripts/setup-android.js` : installe le plugin dans le projet Android généré
- `.github/workflows/android.yml` : compile l'APK

## Publier sur GitHub
Créez d'abord un dépôt **vide** nommé `digitext` sur github.com, puis, dans le dossier du projet :

    git init
    git config user.name "Votre nom"
    git config user.email "vous@exemple.com"
    git add .
    git commit -m "Première version de DIGITEXT"
    git branch -M main
    git remote add origin https://github.com/VOTRE_COMPTE/digitext.git
    git push -u origin main

Git demande un jeton d'accès personnel à la place du mot de passe (droits : repo et workflow).

Mises à jour suivantes :

    git pull
    git add .
    git commit -m "Description du changement"
    git push
