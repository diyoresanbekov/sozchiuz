"""
Uzbek Text Tokenizer
====================
Matnni alohida so'zlarga (tokenlarga) ajratish moduli.

Ishlash tartibi:
  1. Matnni kichik harfga o'tkazish
  2. So'zlarga ajratish (faqat lotin harflari)
  3. Qisqa tokenlarni (1 harf) filtrlash
"""

import re
from typing import List


# ─────────────────────────────────────────────
# TOKEN PATTERN
# ─────────────────────────────────────────────

# Faqat lotin harflaridan iborat so'zlar (min 2 ta harf)
TOKEN_PATTERN = re.compile(r"\b[a-z]{2,}\b")


# ─────────────────────────────────────────────
# ASOSIY FUNKSIYA
# ─────────────────────────────────────────────

def tokenize_text(text: str) -> List[str]:
    """
    Matnni so'zlarga ajratadi (tokenizatsiya).

    Parametrlar:
        text (str): Normalizatsiya qilingan matn

    Qaytaradi:
        List[str]: Token (so'z) lari ro'yxati

    Misol:
        >>> tokenize_text("men universitetda oqiyman")
        ['men', 'universitetda', 'oqiyman']
    """
    if not text or not isinstance(text, str):
        return []

    text = text.lower().strip()
    tokens = TOKEN_PATTERN.findall(text)

    return tokens
