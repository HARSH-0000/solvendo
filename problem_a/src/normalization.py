"""Normalization helpers for noisy company registry fields."""
from __future__ import annotations
import re
import unicodedata
import pandas as pd

_NULLS = {"", "nan", "none", "null", "<na>", "n/a", "na", "-", "unknown"}
_SPACE = re.compile(r"\s+")

def clean_text(value: object) -> str:
    if value is None or pd.isna(value): return ""
    text = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode()
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = _SPACE.sub(" ", text).strip()
    return "" if text in _NULLS else text

def clean_identifier(value: object) -> str:
    return re.sub(r"[^a-z0-9]", "", clean_text(value))

def parse_year(value: object) -> str:
    text = clean_text(value)
    years = re.findall(r"(?<!\d)(18\d{2}|19\d{2}|20\d{2})(?!\d)", text)
    return years[0] if years else ""

def normalize_frame(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    for column in ("name", "jurisdiction", "city", "address_line"):
        result[f"{column}_norm"] = result[column].map(clean_text)
    result["registry_ref_norm"] = result["registry_ref"].map(clean_identifier)
    result["incorporated_year"] = result["incorporated"].map(parse_year)
    return result
