# Architecture du projet

Ce document explique comment fonctionne le chatbot de fact-checking, comment les modules communiquent entre eux et quelles règles l'équipe suit.

## 1. Parcours d'une requête

Tout passe par la fonction `check(text)` dans `app/pipeline.py`, qui enchaîne trois étapes dans l'ordre :

```mermaid
flowchart LR
    U["Texte de l'utilisateur"] --> E["1. extract_claim(text)"]
    E --> S["2. search_evidence(claim)"]
    S --> V["3. verify_claim(claim, evidence)"]
    V --> R["Résultat JSON (+ clé claim)"]
```

1. **Extraction de l'affirmation** (`extract_claim` dans `app/claim_extractor.py`) : isole l'affirmation principale à vérifier dans le texte saisi.
2. **Recherche de preuves** (`search_evidence` dans `app/evidence_search.py`) : cherche des sources et extraits pertinents pour cette affirmation.
3. **Vérification par l'IA** (`verify_claim` dans `app/verifier.py`) : demande au modèle Gemini d'évaluer l'affirmation **uniquement** à partir des preuves trouvées.

`app/pipeline.py` assemble ces trois fonctions dans `check(text: str) -> dict` et ajoute la clé `"claim"` au résultat final.

## 2. Le concept RAG (expliqué simplement)

Le projet repose sur le principe **RAG** (*Retrieval-Augmented Generation*, ou « génération augmentée par la récupération ») :

- Un modèle d'IA seul peut se tromper, inventer des faits ou manquer d'informations récentes.
- Avec le RAG, on **cherche d'abord des preuves réelles** (étape *Retrieval* : `search_evidence`).
- Ensuite seulement, on **donne ces preuves à l'IA** pour qu'elle rédige son verdict et son explication en se basant dessus (étape *Generation* : `verify_claim`).

En résumé : l'IA ne répond pas « de mémoire », elle juge un dossier de preuves qu'on lui fournit.

## 3. Contrat entre les membres

Pour que chaque membre puisse avancer en parallèle sans casser le code des autres, tout le monde respecte ces signatures et formats :

### `extract_claim(text)` — Membre 2 (`app/claim_extractor.py`)
- **Entrée** : `text` (`str`) — texte brut envoyé par l'utilisateur.
- **Sortie** : `str` — l'affirmation principale à vérifier.

### `search_evidence(claim)` — Membre 2 (`app/evidence_search.py`)
- **Entrée** : `claim` (`str`) — l'affirmation à vérifier.
- **Sortie** : `list[dict]` — liste de preuves, où chaque dictionnaire suit ce format :

```json
{
  "source": "Nom de la source",
  "text": "Extrait pertinent qui confirme ou contredit l'affirmation",
  "url": "https://exemple.org/article"
}
```

### `verify_claim(claim, evidence)` — Membre 1 (`app/verifier.py`)
- **Entrées** :
  - `claim` (`str`) — l'affirmation à vérifier.
  - `evidence` (`list[dict]`) — la liste des preuves au format ci-dessus.
- **Sortie** : `dict` au format suivant :

```json
{
  "verdict": "fiable" | "fausse" | "non_verifiee",
  "confidence": 0.0,
  "explanation": "Explication claire en français basée sur les preuves",
  "sources": ["https://exemple.org/article"]
}
```

- `verdict` : uniquement `"fiable"`, `"fausse"` ou `"non_verifiee"`.
- `confidence` : nombre décimal compris entre `0` et `1`.
- `explanation` : texte court en français.
- `sources` : liste d'URLs provenant uniquement des preuves fournies.

### `check(text)` — Membre 1 (`app/pipeline.py`)
- **Entrée** : `text` (`str`).
- **Sortie** : le dictionnaire retourné par `verify_claim`, avec la clé `"claim"` ajoutée.

## 4. Règle d'or : pas de preuve = `non_verifiee`

Si `evidence` est vide (ou si les preuves sont insuffisantes pour conclure), le système doit **obligatoirement** retourner `"verdict": "non_verifiee"` :

- Dans `verify_claim`, une liste `evidence` vide renvoie directement `"non_verifiee"` sans même appeler Gemini.
- Si un texte est vide ou qu'une erreur technique survient dans le pipeline, `check()` renvoie aussi `"non_verifiee"` sans faire planter l'application.
