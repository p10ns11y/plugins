"""Pass or fail for each small check. No weight files are loaded here."""

from __future__ import annotations

import json


def city_json(text: str) -> bool:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return False
    try:
        payload = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return False
    return isinstance(payload, dict) and payload.get("city") == "Stockholm"


def similarity(close: float, far: float) -> bool:
    return close > far


def ranking(scores: list[float]) -> bool:
    return len(scores) == 3 and scores[0] > scores[1] and scores[0] > scores[2]


def letters(text: str) -> bool:
    return all(char in text for char in ("å", "ä", "ö"))


def speech(text: str) -> bool:
    return "svenska" in text.casefold()


def completion(text: str) -> bool:
    return bool(text.strip())
