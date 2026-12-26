# Rapport

## Améliorations
- Accès aux fichiers Android natif (sélecteur, réécriture sur place, accès conservé après redémarrage).
- Nouveau « Ouvrir un fichier… » lié à l'original.
- Détection d'une modification externe ; restauration de l'original si l'écriture échoue.
- Exports, sauvegardes et impression redirigés vers Android.
- Projet Capacitor, compilation GitHub Actions, documentation, test.

## Version 1.1 : ajouts
« Ouvrir avec DIGITEXT », conflits détectés sur le contenu, clé de signature stable.

## Tests (navigateur, Android simulé) : 12/12 réussis
Premier enregistrement, réécriture, Enregistrer sous, copie active, annulation, réouverture,
conflit refusé, fichier supprimé, aller-retour docx, odt et html, aucune erreur JavaScript.

## Restant
- APK et code Java jamais compilés ; rien essayé sur un vrai téléphone.
- « Ouvrir avec », impression, exports et signature non testés. L'accès ouvert ainsi peut être en lecture seule.
- Mises en forme non reconnues pouvant être perdues à la réécriture (confirmation demandée) : les tests ne comparent pas la mise en page.
- Très gros fichiers possiblement lents ; application en un seul gros fichier ; pas d'audit de sécurité complet.
- Polices propriétaires remplacées par des équivalents.

## Version 1.2
Rotation au doigt, barre de commandes, guides, bloc de texte libre, image libre, Annuler commun, éléments libres conservés en docx/odt/html, image de chargement et icône.
Non testé : téléphone réel, compilation, ouverture du docx dans Word, gestes tactiles, impression.
Les éléments libres ne sont visibles que dans DIGITEXT (pas dans Word) et ne sont pas conservés en .txt.
