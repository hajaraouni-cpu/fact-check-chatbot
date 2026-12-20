# Guide de contribution

Ce guide explique comment travailler à 3 sur le projet sans écraser le travail des autres.

## 1. Workflow Git

On ne pousse **jamais** directement sur `main`. Tout passe par la branche `dev` et des branches de fonctionnalité (`feature/*`).

1. Se placer sur `dev` et récupérer les dernières modifications :
   ```bash
   git checkout dev
   git pull
   ```
2. Créer une nouvelle branche pour sa tâche :
   ```bash
   git checkout -b feature/nom-de-la-tache
   ```
3. Faire ses modifications, les tester en local, puis enregistrer ses commits avec un préfixe clair :
   - `feat:` pour une nouvelle fonctionnalité (ex. `feat: ajout de la recherche Wikipedia`)
   - `fix:` pour une correction de bug (ex. `fix: gestion du texte vide dans check()`)
   - `docs:` pour de la documentation (ex. `docs: mise à jour du README`)
4. Envoyer sa branche sur GitHub :
   ```bash
   git push -u origin feature/nom-de-la-tache
   ```
5. Ouvrir une **Pull Request (PR) vers `dev`** (jamais directement vers `main`) et remplir le modèle de PR.
6. Attendre une relecture rapide d'un autre membre avant de fusionner.

## 2. Périmètre de fichiers par membre

Pour éviter les conflits Git, chacun modifie en priorité ses fichiers :

| Membre | Rôle | Fichiers |
| --- | --- | --- |
| **Membre 1** | Chef de projet / backend IA | `app/prompts.py`, `app/verifier.py`, `app/pipeline.py` |
| **Membre 2** | Extraction & recherche de preuves | `app/evidence_search.py`, `app/claim_extractor.py` |
| **Membre 3** | Interface & évaluation | `app/main.py`, `tests/test_claims.csv`, `tests/evaluate.py` |

Si vous devez modifier un fichier appartenant à un autre membre, prévenez l'équipe avant.

## 3. Sécurité et clés API

- Les clés API (comme `GEMINI_API_KEY`) doivent être stockées **uniquement dans le fichier `.env`** sur votre ordinateur.
- Ne mettez **jamais** de clé API dans le code, dans un commit, dans un test ou dans une Pull Request sur GitHub.
- Le fichier `.env` est déjà listé dans `.gitignore` : ne le retirez pas.
- Pour partager les noms de variables attendues sans exposer de secret, utilisez `.env.example`.
