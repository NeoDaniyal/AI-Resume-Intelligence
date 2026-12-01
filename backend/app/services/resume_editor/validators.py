import re
from app.services.resume_editor.schemas import RewriteVariant, ResumeRewriteResponse


def extract_numbers(text: str) -> set[str]:
    """Extract numbers, percentages, and numeric date-like values."""
    return set(re.findall(r"\b\d+(?:\.\d+)?%?\b", text))


def validate_rewrite(original_text: str, result: dict, style: str) -> ResumeRewriteResponse:
    rewritten_text = str(result.get("rewritten_text", "")).strip()
    if not rewritten_text:
        raise ValueError("The AI returned an empty rewritten text.")

    original_numbers = extract_numbers(original_text)
    rewritten_numbers = extract_numbers(rewritten_text)
    warnings = []

    added_numbers = rewritten_numbers - original_numbers
    if added_numbers:
        warnings.append(
            "The AI introduced numerical values that were not present in the original content: "
            + ", ".join(sorted(added_numbers))
        )

    missing_numbers = original_numbers - rewritten_numbers
    if missing_numbers:
        warnings.append(
            "Some numerical values from the original content are missing: "
            + ", ".join(sorted(missing_numbers))
        )

    variants = []
    for variant_data in result.get("variants", []):
        if isinstance(variant_data, str):
            variant_text = variant_data.strip()
            if variant_text:
                variants.append(RewriteVariant(text=variant_text))
            continue

        if isinstance(variant_data, dict):
            variant_text = str(variant_data.get("text", "")).strip()
            if not variant_text:
                continue
            variants.append(
                RewriteVariant(
                    text=variant_text,
                    explanation=str(variant_data.get("explanation", "")),
                    changes_made=variant_data.get("changes_made", []) or [],
                )
            )

    return ResumeRewriteResponse(
        original_text=original_text,
        rewritten_text=rewritten_text,
        variants=variants,
        style=style,
        warnings=warnings,
    )