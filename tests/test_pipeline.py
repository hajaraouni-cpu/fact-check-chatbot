"""Tests fonctionnels pour le pipeline app/pipeline.py."""

import sys

from app.pipeline import check

VALID_VERDICTS = {"fiable", "fausse", "non_verifiee"}


def _check_common_format(result: dict) -> list[str]:
    """Vérifie la structure commune du dictionnaire retourné par check()."""
    errors: list[str] = []

    if not isinstance(result, dict):
        return ["Le résultat n'est pas un dictionnaire."]

    for key in ("claim", "verdict", "confidence", "explanation", "sources"):
        if key not in result:
            errors.append(f"Clé manquante : {key}")

    if not isinstance(result.get("claim"), str):
        errors.append("claim n'est pas une chaîne de caractères.")

    if result.get("verdict") not in VALID_VERDICTS:
        errors.append(f"Verdict invalide : {result.get('verdict')!r}")

    confidence = result.get("confidence")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
        errors.append("confidence n'est pas un nombre.")
    elif not (0.0 <= confidence <= 1.0):
        errors.append(f"confidence hors de [0, 1] : {confidence}")

    explanation = result.get("explanation")
    if not isinstance(explanation, str) or not explanation.strip():
        errors.append("explanation est vide ou invalide.")

    if not isinstance(result.get("sources"), list):
        errors.append("sources n'est pas une liste.")

    return errors


def test_texte_vide() -> tuple[bool, str]:
    """Cas 1 : un texte vide (espaces) retourne non_verifiee avec claim vide."""
    result = check("   ")
    errors = _check_common_format(result)

    if result.get("verdict") != "non_verifiee":
        errors.append(
            f"Verdict attendu : 'non_verifiee', obtenu : {result.get('verdict')!r}"
        )
    if result.get("claim") != "":
        errors.append(f"claim attendu : '', obtenu : {result.get('claim')!r}")
    if result.get("sources") != []:
        errors.append(f"sources attendu : [], obtenu : {result.get('sources')!r}")

    if errors:
        return False, f"{'; '.join(errors)} | Résultat : {result}"
    return True, f"verdict={result['verdict']}, claim={result['claim']!r}"


def test_texte_normal() -> tuple[bool, str]:
    """Cas 2 : un texte normal traverse le pipeline et conserve la clé claim."""
    text = "La Terre tourne autour du Soleil."
    result = check(text)
    errors = _check_common_format(result)

    if result.get("claim") != text:
        errors.append(f"claim attendu : {text!r}, obtenu : {result.get('claim')!r}")

    if errors:
        return False, f"{'; '.join(errors)} | Résultat : {result}"
    return True, f"verdict={result['verdict']}, confidence={result['confidence']}, claim={result['claim']!r}"


def test_texte_long() -> tuple[bool, str]:
    """Cas 3 : un texte long passe sans erreur et retourne une structure valide."""
    phrase = (
        "Selon une étude récente publiée dans un rapport universitaire, "
        "l'utilisation régulière des transports en commun réduit fortement "
        "les émissions urbaines de dioxyde de carbone sur l'ensemble d'une année. "
    )
    long_text = (phrase * 8).strip()

    result = check(long_text)
    errors = _check_common_format(result)

    if not result.get("claim", "").strip():
        errors.append("claim ne devrait pas être vide pour un texte long.")

    if errors:
        return False, f"{'; '.join(errors)} | Résultat : {result}"
    return (
        True,
        f"verdict={result['verdict']}, longueur_claim={len(result['claim'])}, "
        f"confidence={result['confidence']}",
    )


def main() -> int:
    """Exécute les 3 tests du pipeline et affiche OK ou ERREUR ainsi que le total."""
    tests = [
        ("Texte vide", test_texte_vide),
        ("Texte normal", test_texte_normal),
        ("Texte long", test_texte_long),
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
