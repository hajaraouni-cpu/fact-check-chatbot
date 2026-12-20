"""Tests fonctionnels pour la fonction verify_claim."""

import sys

from app.verifier import verify_claim


def _check_common_format(result: dict, allowed_urls: set[str]) -> list[str]:
    """Vérifie la structure commune du dictionnaire retourné par verify_claim."""
    errors: list[str] = []

    if not isinstance(result, dict):
        return ["Le résultat n'est pas un dictionnaire."]

    for key in ("verdict", "confidence", "explanation", "sources"):
        if key not in result:
            errors.append(f"Clé manquante : {key}")

    confidence = result.get("confidence")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
        errors.append("confidence n'est pas un nombre.")
    elif not (0.0 <= confidence <= 1.0):
        errors.append(f"confidence hors de [0, 1] : {confidence}")

    explanation = result.get("explanation")
    if not isinstance(explanation, str) or not explanation.strip():
        errors.append("explanation est vide ou invalide.")

    sources = result.get("sources")
    if not isinstance(sources, list):
        errors.append("sources n'est pas une liste.")
    else:
        for url in sources:
            if url not in allowed_urls:
                errors.append(f"Source non présente dans les preuves : {url}")

    return errors


def test_affirmation_vraie() -> tuple[bool, str]:
    """Cas 1 : affirmation confirmée par une preuve fiable."""
    claim = "La tour Eiffel est située à Paris, en France."
    evidence = [
        {
            "source": "Encyclopédie",
            "text": (
                "La tour Eiffel est une tour de fer puddlé située à Paris, "
                "sur le Champ-de-Mars, en France."
            ),
            "url": "https://exemple.org/tour-eiffel",
        }
    ]
    allowed_urls = {item["url"] for item in evidence}

    result = verify_claim(claim, evidence)
    errors = _check_common_format(result, allowed_urls)

    if result.get("verdict") != "fiable":
        errors.append(f"Verdict attendu : 'fiable', obtenu : {result.get('verdict')!r}")
    if not result.get("sources"):
        errors.append("Au moins une source valide était attendue.")

    if errors:
        return False, f"{'; '.join(errors)} | Résultat : {result}"
    return True, f"verdict={result['verdict']}, confidence={result['confidence']}, sources={result['sources']}"


def test_affirmation_fausse() -> tuple[bool, str]:
    """Cas 2 : affirmation contredite par une preuve."""
    claim = "L'eau bout à 50 degrés Celsius au niveau de la mer."
    evidence = [
        {
            "source": "Manuel de physique",
            "text": (
                "À pression atmosphérique normale (au niveau de la mer), "
                "l'eau pure bout à 100 degrés Celsius, et non à 50 degrés."
            ),
            "url": "https://exemple.org/ebullition-eau",
        }
    ]
    allowed_urls = {item["url"] for item in evidence}

    result = verify_claim(claim, evidence)
    errors = _check_common_format(result, allowed_urls)

    if result.get("verdict") != "fausse":
        errors.append(f"Verdict attendu : 'fausse', obtenu : {result.get('verdict')!r}")
    if not result.get("sources"):
        errors.append("Au moins une source valide était attendue.")

    if errors:
        return False, f"{'; '.join(errors)} | Résultat : {result}"
    return True, f"verdict={result['verdict']}, confidence={result['confidence']}, sources={result['sources']}"


def test_sans_preuve() -> tuple[bool, str]:
    """Cas 3 : aucune preuve fournie -> non_verifiee sans appeler Gemini."""
    claim = "Le nombre de satellites autour de Mars a doublé hier."
    evidence: list[dict] = []
    allowed_urls: set[str] = set()

    result = verify_claim(claim, evidence)
    errors = _check_common_format(result, allowed_urls)

    if result.get("verdict") != "non_verifiee":
        errors.append(
            f"Verdict attendu : 'non_verifiee', obtenu : {result.get('verdict')!r}"
        )
    if result.get("sources") != []:
        errors.append(f"sources attendu : [], obtenu : {result.get('sources')!r}")

    if errors:
        return False, f"{'; '.join(errors)} | Résultat : {result}"
    return True, f"verdict={result['verdict']}, confidence={result['confidence']}, sources={result['sources']}"


def main() -> int:
    """Exécute les 3 cas de test et affiche OK ou ERREUR ainsi que le total."""
    tests = [
        ("Affirmation vraie avec preuve", test_affirmation_vraie),
        ("Affirmation fausse avec preuve", test_affirmation_fausse),
        ("Affirmation sans preuve", test_sans_preuve),
    ]

    passed = 0
    for name, test_fn in tests:
        ok, details = test_fn()
        if ok:
            passed += 1
            print(f"[OK] {name} -> {details}")
        else:
            print(f"[ERREUR] {name} -> {details}")

    total = len(tests)
    print(f"\nTotal : {passed}/{total} tests réussis.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
