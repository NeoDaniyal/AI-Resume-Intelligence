import re
from app.services.resume_editor.schemas import (
    RewriteStyle,
    RewriteVariant,
    ResumeRewriteResponse,
)


def extract_numbers(text: str) -> set[str]:
    """Extract numbers, percentages, and numeric date-like values."""
    return set(re.findall(r"\b\d+(?:\.\d+)?%?\b", text))


def _normalize_changes(raw_changes: object) -> list[str]:
    if isinstance(raw_changes, str):
        return [raw_changes.strip()] if raw_changes.strip() else []
    if isinstance(raw_changes, list):
        return [str(item).strip() for item in raw_changes if str(item).strip()]
    return []


def validate_rewrite(
    original_text: str,
    result: dict,
    style: RewriteStyle,
    expected_variants: int = 2,
) -> ResumeRewriteResponse:
    rewritten_text = str(result.get("rewritten_text", "")).strip()
    if not rewritten_text:
        raise ValueError("The AI returned an empty rewritten text.")

    original_numbers = extract_numbers(original_text)
    rewritten_numbers = extract_numbers(rewritten_text)

    # Start with any non-empty model warnings, deduplicated
    warnings: list[str] = [
        str(w).strip()
        for w in (result.get("warnings") or [])
        if str(w).strip()
    ]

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

    variants: list[RewriteVariant] = []
    seen_texts = {rewritten_text.lower()}

    for idx, variant_data in enumerate(result.get("variants") or [], start=1):
        if len(variants) >= expected_variants:
            break

        if isinstance(variant_data, str):
            variant_text = variant_data.strip()
            if not variant_text or variant_text.lower() in seen_texts:
                continue
            seen_texts.add(variant_text.lower())
            variants.append(RewriteVariant(text=variant_text))
        elif isinstance(variant_data, dict):
            variant_text = str(variant_data.get("text", "")).strip()
            if not variant_text or variant_text.lower() in seen_texts:
                continue
            seen_texts.add(variant_text.lower())
            variants.append(
                RewriteVariant(
                    text=variant_text,
                    explanation=str(variant_data.get("explanation", "")).strip(),
                    changes_made=_normalize_changes(variant_data.get("changes_made")),
                )
            )
        else:
            continue

        # Also check each variant for newly introduced numbers
        variant_added = extract_numbers(variant_text) - original_numbers
        if variant_added:
            warnings.append(
                f"Variant {idx} introduced numerical values not present in the original content: "
                + ", ".join(sorted(variant_added))
            )

    # Deduplicate warnings while preserving order
    deduped_warnings = list(dict.fromkeys(warnings))

    return ResumeRewriteResponse(
        original_text=original_text,
        rewritten_text=rewritten_text,
        variants=variants,
        style=style,
        warnings=deduped_warnings,
    )