"""Pipeline complet de vérification d'une affirmation."""

# Import de l'extracteur d'affirmation (avec repli tant que le module est vide)
try:
    from app.claim_extractor import extract_claim
except ImportError:
    def extract_claim(text: str) -> str:
        """Solution de repli : renvoie le texte tel quel."""
        return text

# Import de la recherche de preuves (avec repli tant que le module est vide)
try:
    from app.evidence_search import search_evidence
except ImportError:
    def search_evidence(claim: str) -> list[dict]:
        """Solution de repli : renvoie une liste vide de preuves."""
        return []

# Import du vérificateur Gemini (avec repli si le module est vide ou non présent)
try:
    from app.verifier import verify_claim
except ImportError:
    def verify_claim(claim: str, evidence: list[dict]) -> dict:
        """Solution de repli : renvoie non_verifiee tant que verifier.py est absent/vide."""
        if not evidence:
            explanation = "Aucune preuve fournie pour vérifier cette affirmation."
        else:
            explanation = "Le module de vérification (app.verifier) n'est pas encore disponible."
        return {
            "verdict": "non_verifiee",
            "confidence": 0.0,
            "explanation": explanation,
            "sources": [],
        }


def _default_result(claim: str, explanation: str) -> dict:
    """Retourne un résultat par défaut non vérifié contenant la clé claim."""
    return {
        "claim": claim,
        "verdict": "non_verifiee",
        "confidence": 0.0,
        "explanation": explanation,
        "sources": [],
    }


def check(text: str) -> dict:
    """Exécute le pipeline complet : extraction, recherche de preuves, vérification.

    Retourne un dictionnaire contenant ``verdict``, ``confidence``,
    ``explanation``, ``sources`` et ``claim``.
    """
    # Gestion du texte absent ou vide (ou uniquement des espaces)
    if not isinstance(text, str) or not text.strip():
        return _default_result(
            claim="",
            explanation="Aucun texte fourni à vérifier.",
        )

    claim = ""
    try:
        # 1. Extraction de l'affirmation principale
        claim = extract_claim(text)
        if not isinstance(claim, str) or not claim.strip():
            return _default_result(
                claim="",
                explanation="Aucune affirmation exploitable n'a été extraite du texte.",
            )

        # 2. Recherche des preuves associées à l'affirmation
        evidence = search_evidence(claim)

        # 3. Vérification factuelle via Gemini
        result = verify_claim(claim, evidence)
        if not isinstance(result, dict):
            return _default_result(
                claim=claim,
                explanation="Résultat inattendu lors de la vérification.",
            )

        # On ajoute systématiquement la clé "claim" au résultat retourné
        output = dict(result)
        output["claim"] = claim
        return output
    except Exception as exc:
        # En cas d'erreur imprévue, on retourne un résultat sûr sans faire planter l'app
        print(f"[pipeline] Erreur lors du traitement ({type(exc).__name__}).")
        return _default_result(
            claim=claim if isinstance(claim, str) else "",
            explanation="Une erreur est survenue pendant la vérification de l'affirmation.",
        )
