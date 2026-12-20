# fact-check-chatbot

Chatbot IA de fact-checking (projet universitaire, équipe de 3).  
Il analyse une affirmation ou une actualité, recherche des preuves et estime si l'affirmation est **fiable**, **fausse** ou **non vérifiée**, avec une explication en français et des sources.

Pour comprendre le fonctionnement technique et les règles de travail :
- [Architecture et contrat entre modules](docs/architecture.md)
- [Guide de contribution Git](CONTRIBUTING.md)

## Équipe

| Membre | Rôle | Fichiers principaux |
| --- | --- | --- |
| **Membre 1** | Chef de projet / backend IA | `app/prompts.py`, `app/verifier.py`, `app/pipeline.py` |
| **Membre 2** | Extraction & recherche de preuves | `app/claim_extractor.py`, `app/evidence_search.py` |
| **Membre 3** | Interface Streamlit & évaluation | `app/main.py`, `tests/test_claims.csv`, `tests/evaluate.py` |

## Installation

1. Créer et activer un environnement virtuel `venv` :
   - **Windows (PowerShell)** :
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux** :
     ```bash
     python -m venv venv
     source venv/bin/activate
     ```
2. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
3. Configurer les variables d'environnement :
   - Copier `.env.example` en `.env`.
   - Renseigner votre clé `GEMINI_API_KEY` dans `.env` (ce fichier ne doit jamais être envoyé sur GitHub).

## Lancement

Avec le `venv` activé :

```bash
streamlit run app/main.py
```

## Format du verdict

Le pipeline (`app/pipeline.py`, fonction `check(text)`) renvoie un dictionnaire de ce format :

```json
{
  "claim": "L'affirmation extraite du texte",
  "verdict": "fiable | fausse | non_verifiee",
  "confidence": 0.85,
  "explanation": "Explication concise en français basée uniquement sur les preuves fournies.",
  "sources": ["https://exemple.org/article"]
}
```

- **Règle importante** : si aucune preuve n'est disponible ou si elles sont insuffisantes, le verdict retourné est `"non_verifiee"`.

## Limites

*Section à compléter au fil du projet et des tests (ex. qualité des sources retournées, sujets très récents, nuances d'interprétation, langues prises en charge, taux d'erreur mesuré).*
