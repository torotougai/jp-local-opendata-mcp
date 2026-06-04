"""Category taxonomy expansion."""

from __future__ import annotations

from typing import Any

from .text import normalize_text, unique_preserve_order


def expand_terms(
    query: str | None,
    categories: list[str],
    taxonomy: dict[str, Any],
) -> list[str]:
    terms: list[str] = []
    if query:
        terms.append(query)
    for category in categories:
        terms.extend(_terms_for_category(category, taxonomy))
    return unique_preserve_order(terms)


def category_labels(categories: list[str], taxonomy: dict[str, Any]) -> list[str]:
    labels: list[str] = []
    for category in categories:
        labels.extend(_terms_for_category(category, taxonomy))
    return unique_preserve_order(labels)


def _terms_for_category(category: str, taxonomy: dict[str, Any]) -> list[str]:
    requested = normalize_text(category).lower()
    terms: list[str] = []
    for key, payload in taxonomy.items():
        key_lower = key.lower()
        parts = set(key_lower.replace("-", ".").replace("_", ".").split("."))
        if requested not in {key_lower, *parts}:
            continue
        if isinstance(payload, dict):
            for field in ["ja", "aliases", "policy_keywords"]:
                values = payload.get(field)
                if isinstance(values, list):
                    terms.extend(str(value) for value in values)
        elif isinstance(payload, list):
            terms.extend(str(value) for value in payload)
    if not terms and category:
        terms.append(category)
    return terms
