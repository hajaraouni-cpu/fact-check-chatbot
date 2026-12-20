"""Module de vérification d'affirmations via l'API Gemini (google-genai)."""

import json
import math
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.prompts import SYSTEM_PROMPT, build_user_prompt

# Modèle Gemini utilisé pour l'analyse factuelle
# (gemini-2.5-flash n'est plus disponible pour les nouveaux utilisateurs ; l'API recommande gemini-3.5-flash-lite)
MODEL_NAME = "gemini-3.5-flash-lite"

# Verdicts autorisés dans la réponse finale
VALID_VERDICTS = {"fiable", "fausse", "non_verifiee"}

# Nombre maximal de tentatives en cas d'erreur lors de l'appel API ou du parsing
MAX_ATTEMPTS = 2


def _default_result(explanation: str) -> dict:
    """Retourne un résultat par défaut non vérifié."""
    return {
        "verdict": "non_verifiee",
        "confidence": 0.0,
        "explanation": explanation,
        "sources": [],
    }


def _clamp_confidence(value) -> float:
    """Convertit la confiance en float et la borne entre 0.0 et 1.0."""
    # On exclut les booléens car isinstance(True, int) est vrai en Python
    if isinstance(value, bool):
        return 0.0

    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0

    if not math.isfinite(score):
        return 0.0

    return max(0.0, min(1.0, score))


def _strip_code_fences(text: str) -> str:
    """Retire d'éventuelles balises Markdown ```json ... ``` autour d'une réponse."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        # Supprime la première ligne (``` ou ```json)
        if lines:
            lines = lines[1:]
        # Supprime la dernière ligne si c'est ```
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def _extract_allowed_urls(evidence: list[dict]) -> set[str]:
    """Récupère l'ensemble des URLs valides présentes dans les preuves."""
    allowed_urls: set[str] = set()
    for item in evidence:
        if isinstance(item, dict):
            url = str(item.get("url", "")).strip()
            if url:
                allowed_urls.add(url)
    return allowed_urls


def _normalize_response(raw_data: dict, allowed_urls: set[str]) -> dict:
    """Valide et nettoie le dictionnaire JSON retourné par Gemini."""
    # Validation du verdict
    raw_verdict = str(raw_data.get("verdict", "non_verifiee")).strip().lower()
    verdict = raw_verdict if raw_verdict in VALID_VERDICTS else "non_verifiee"

    # Bornage de la confiance entre 0 et 1
    confidence = _clamp_confidence(raw_data.get("confidence", 0.0))

    # Nettoyage de l'explication
    raw_explanation = raw_data.get("explanation", "")
    explanation = str(raw_explanation).strip() if raw_explanation is not None else ""
    if not explanation:
        explanation = "Aucune explication fournie par le modèle."

    # Filtrage des sources : on garde uniquement les URLs présentes dans les preuves
    raw_sources = raw_data.get("sources", [])
    sources: list[str] = []
    if isinstance(raw_sources, list):
        for src in raw_sources:
            src_url = str(src).strip()
            if src_url in allowed_urls and src_url not in sources:
                sources.append(src_url)

    return {
        "verdict": verdict,
        "confidence": confidence,
        "explanation": explanation,
        "sources": sources,
    }


def verify_claim(claim: str, evidence: list[dict]) -> dict:
    """Vérifie une affirmation à partir des preuves fournies avec Gemini.

    Retourne un dictionnaire contenant les clés ``verdict``, ``confidence``,
    ``explanation`` et ``sources``.
    """
    # Court-circuit sans appeler Gemini si aucune preuve n'est fournie
    if not evidence:
        return _default_result("Aucune preuve fournie pour vérifier cette affirmation.")

    # Charge les variables d'environnement depuis le fichier .env
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return _default_result(
            "La clé GEMINI_API_KEY est absente de l'environnement."
        )

    allowed_urls = _extract_allowed_urls(evidence)
    user_prompt = build_user_prompt(claim, evidence)

    # Création du client google-genai et de la configuration de génération
    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.0,
        response_mime_type="application/json",
    )

    # Deux tentatives maximum en cas d'erreur réseau, API ou JSON invalide
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=user_prompt,
                config=config,
            )

            raw_text = response.text if response is not None else None
            if not raw_text or not raw_text.strip():
                raise ValueError("La réponse du modèle est vide.")

            cleaned_text = _strip_code_fences(raw_text)
            parsed = json.loads(cleaned_text)
            if not isinstance(parsed, dict):
                raise ValueError("La réponse JSON n'est pas un objet.")

            return _normalize_response(parsed, allowed_urls)
        except Exception as exc:
            # On affiche uniquement le type d'erreur (jamais la clé API)
            print(
                f"[verifier] Tentative {attempt}/{MAX_ATTEMPTS} échouée "
                f"({type(exc).__name__})."
            )

    return _default_result(
        "Impossible de vérifier l'affirmation après plusieurs tentatives."
    )
