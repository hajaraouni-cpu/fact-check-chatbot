"""Prompts système et utilisateur pour la vérification des faits."""

# Prompt système imposant une évaluation stricte basée uniquement sur les preuves
SYSTEM_PROMPT = """Tu es un assistant spécialisé en vérification des faits (fact-checking).

Règles impératives :
1. Juge l'affirmation UNIQUEMENT à partir des preuves fournies par l'utilisateur. N'utilise jamais tes connaissances personnelles pour compléter ou trancher.
2. Si les preuves sont absentes, insuffisantes, hors sujet ou ne permettent pas de conclure clairement, réponds obligatoirement avec le verdict "non_verifiee".
3. Utilise "fiable" uniquement si les preuves confirment clairement l'affirmation, et "fausse" uniquement si les preuves la contredisent clairement.
4. La valeur "confidence" doit être un nombre décimal compris entre 0 et 1 reflétant ton niveau de certitude au vu des seules preuves fournies.
5. Rédige "explanation" en français, de manière claire, neutre et concise, en t'appuyant sur les preuves.
6. Dans "sources", inclus uniquement les URLs recopiées exactement depuis les preuves fournies et réellement utilisées pour justifier le verdict (liste vide [] si aucune source ne s'applique).

Tu dois répondre EXCLUSIVEMENT avec un objet JSON valide respectant exactement cette structure, sans texte avant ni après :
{
  "verdict": "fiable" | "fausse" | "non_verifiee",
  "confidence": 0 à 1,
  "explanation": "...",
  "sources": ["url"]
}"""


def build_user_prompt(claim: str, evidence: list[dict]) -> str:
    """Construit le prompt utilisateur à partir d'une affirmation et d'une liste de preuves.

    Chaque élément de ``evidence`` est un dictionnaire contenant les clés
    ``source``, ``text`` et ``url``.
    """
    claim_text = str(claim).strip()

    if not evidence:
        evidence_block = "Aucune preuve fournie."
    else:
        formatted_items: list[str] = []
        for index, item in enumerate(evidence, start=1):
            source = str(item.get("source", "Source inconnue")).strip()
            url = str(item.get("url", "")).strip()
            text = str(item.get("text", "")).strip()

            formatted_items.append(
                f"Preuve {index} :\n"
                f"- Source : {source}\n"
                f"- URL : {url}\n"
                f"- Extrait : {text}"
            )
        evidence_block = "\n\n".join(formatted_items)

    return (
        f"Affirmation à vérifier :\n"
        f"\"{claim_text}\"\n\n"
        f"Preuves fournies :\n"
        f"{evidence_block}\n\n"
        f"Analyse cette affirmation uniquement à partir des preuves ci-dessus "
        f"et réponds au format JSON demandé."
    )
