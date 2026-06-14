"""
Uzbek Imlo Tekshirgich (Spell Checker)
=======================================
O'zbekcha so'zlardagi imlo xatolarini aniqlaydi
va to'g'ri variantlarni tavsiya qiladi.

Algoritmlar:
  1. Lug'at bazasida to'g'ridan-to'g'ri qidirish (O(1))
  2. difflib.get_close_matches — tezkor yaqin moslik
  3. Levenshtein masofasi — eng yaqin so'zni topish (fallback)

Levenshtein masofasi:
  - 0: to'liq mos
  - 1: bir harf farq
  - 2+ dan katta: o'zgartirmaymiz (original qaytaradi)
"""

import difflib
import re
from pathlib import Path
from typing import Optional

import Levenshtein


# ─────────────────────────────────────────────
# LUG'AT FAYLI
# ─────────────────────────────────────────────

BASE_DIR = Path(__file__).resolve().parent.parent
DICT_PATH = BASE_DIR / "data" / "uzbek_dictionary.txt"


# ─────────────────────────────────────────────
# IMLO TEKSHIRUVIDAN O'TKAZILMAYDIGAN SO'ZLAR
# ─────────────────────────────────────────────

PROTECTED_WORDS = frozenset({
    # Fe'l o'zaklari
    "bor", "kel", "ket", "ol", "ber", "de", "bil",
    "qil", "top", "tut", "chiq", "kir", "yur", "tur",
    "yot", "och", "yop", "bos", "tort", "sur", "sol",
    "sev", "yoz", "oqi", "ayt", "ko", "kor", "ish",

    # Harakat nomlari (-ish shakli) ✅
    "yozish", "borish", "kelish", "ketish",
    "olish", "berish", "qilish", "bilish",
    "topish", "tutish", "chiqish", "kirish",
    "yurish", "turish", "yotish", "ochish",
    "yopish", "bosish", "sevish", "aytish",
    "oqish", "tushish", "oshish", "koshish",

    # Olmoshlar
    "men", "sen", "u", "biz", "siz", "ular",
    "bu", "shu",

    # Tartib sonlar
    "birinchi", "ikkinchi", "uchinchi",
    "tortinchi", "beshinchi",

    # Buyruq fe'llari
    "yozing", "boring", "keling", "keting",
    "oling", "bering", "ayting", "qiling",
    "toping", "tuting", "chiqing", "kiring",

    # Ko'makchilar
    "bilan", "uchun", "orqali", "haqida",
    "qadar", "kabi", "sari", "tomon",

    # Bog'lovchilar
    "va", "ham", "yoki", "lekin", "ammo",
    "chunki", "agar", "garchi", "esa",

    # Maxsus so'zlar
    "dori", "bemor", "shifokor", "talaba",
    "oqituvchi", "maktab", "universitet",
    "salom", "rahmat", "xayr",

    # Qisqa lekin to'g'ri so'zlar
    "uy", "yo", "ha", "xo", "eh",
    "tili", "tilida", "ozbek",
})


# ─────────────────────────────────────────────
# LUG'AT YUKLASH
# ─────────────────────────────────────────────

def _load_dictionary() -> frozenset:
    """Lug'at faylini yuklab, frozenset shaklida qaytaradi."""
    words: set[str] = set()

    try:
        with open(DICT_PATH, "r", encoding="utf-8") as fh:
            for line in fh:
                word = line.strip().lower()

                if not word:
                    continue
                if word.startswith("#"):
                    continue
                if word.startswith("["):
                    continue
                if word.startswith("="):
                    continue
                if word.startswith("o'zbe"):
                    continue
                if word.startswith("manba"):
                    continue
                if word.startswith("jami"):
                    continue
                if word.startswith("usul"):
                    continue
                if word.startswith("mezon"):
                    continue

                clean = re.sub(r"[^a-z]", "", word)
                if len(clean) >= 2:
                    words.add(clean)

        print(f"✅ Lug'at yuklandi: {len(words)} ta so'z")

    except FileNotFoundError:
        print(f"⚠️  Lug'at topilmadi: {DICT_PATH}")

    return frozenset(words)


DICTIONARY: frozenset = _load_dictionary()
DICT_LIST: list[str] = list(DICTIONARY)


# ─────────────────────────────────────────────
# SO'ZNI TOZALASH
# ─────────────────────────────────────────────

def _clean_word(word: str) -> str:
    """So'zni tekshirishga tayyorlaydi."""
    word = word.lower().strip()
    word = re.sub(r"[^a-z]", "", word)
    return word


# ─────────────────────────────────────────────
# LEVENSHTEIN YAQIN MOSLIK
# ─────────────────────────────────────────────

def _levenshtein_best_match(word: str, max_distance: int = 1) -> Optional[str]:
    """
    Lug'atdagi eng yaqin so'zni Levenshtein masofasi bilan topadi.
    max_distance=1 — faqat 1 harf farqli so'zlarni tavsiya qiladi.
    """
    if not DICTIONARY:
        return None

    best_word: Optional[str] = None
    best_dist = max_distance + 1
    word_len = len(word)

    candidates = [
        w for w in DICT_LIST
        if abs(len(w) - word_len) <= max_distance
    ]

    for dict_word in candidates:
        dist = Levenshtein.distance(word, dict_word)
        if dist < best_dist:
            best_dist = dist
            best_word = dict_word
        if best_dist == 0:
            break

    return best_word if best_dist <= max_distance else None


# ─────────────────────────────────────────────
# ASOSIY TEKSHIRUV FUNKSIYASI
# ─────────────────────────────────────────────

def spell_check(word: str) -> str:
    """
    So'zdagi imlo xatosini aniqlaydi va to'g'ri variantni qaytaradi.

    Misol:
        >>> spell_check("salom")
        'salom'
        >>> spell_check("salomm")
        'salom'
        >>> spell_check("yozish")
        'yozish'
        >>> spell_check("birinchi")
        'birinchi'
    """
    clean = _clean_word(word)

    if not clean:
        return word

    # 1. Himoya ro'yxatidagi so'zlar — o'zgartirmaymiz
    if clean in PROTECTED_WORDS:
        return clean

    # 2. To'g'ridan-to'g'ri lug'at moslik
    if clean in DICTIONARY:
        return clean

    # 3. Qisqa so'zlarni o'zgartirmaymiz
    if len(clean) < 6:
        return clean

    # 4. difflib — tezkor yaqin moslik
    matches = difflib.get_close_matches(
        clean,
        DICT_LIST,
        n=1,
        cutoff=0.90,
    )
    if matches:
        return matches[0]

    # 5. Levenshtein — faqat 1 harf farq
    best = _levenshtein_best_match(clean, max_distance=1)
    if best:
        return best

    # 6. Hech narsa topilmasa — asl so'zni qaytarish
    return clean


def spell_check_tokens(tokens: list[str]) -> list[str]:
    """Token ro'yxatidagi har bir so'zning imlosini tekshiradi."""
    if not tokens:
        return []
    return [spell_check(token) for token in tokens]


def get_dictionary_size() -> int:
    """Lug'at hajmini qaytaradi."""
    return len(DICTIONARY)