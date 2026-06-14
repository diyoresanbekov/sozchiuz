"""
Uzbek Text Normalizer
=====================
Matnni normalizatsiya qilish moduli.

Bajaradigan ishlari:
  1. HTML teglarni olib tashlash
  2. Katta harflarni kichikka o'tkazish
  3. Kiril → Lotin konvertatsiya
  4. o' → o, g' → g (apostrafsiz)
  5. Keraksiz belgilar va punktuatsiyalarni tozalash
  6. Ko'p bo'shliqlarni birlashtirish
"""

import re
from bs4 import BeautifulSoup


# ─────────────────────────────────────────────
# KIRIL → LOTIN HARITAR
# ─────────────────────────────────────────────

CYRILLIC_TO_LATIN: dict[str, str] = {
    "а": "a",  "б": "b",  "в": "v",  "г": "g",  "д": "d",
    "е": "e",  "ё": "yo", "ж": "j",  "з": "z",  "и": "i",
    "й": "y",  "к": "k",  "л": "l",  "м": "m",  "н": "n",
    "о": "o",  "п": "p",  "р": "r",  "с": "s",  "т": "t",
    "у": "u",  "ф": "f",  "х": "x",  "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "sh", "ъ": "",   "ы": "i",  "ь": "",
    "э": "e",  "ю": "yu", "я": "ya",
    # O'zbekcha maxsus harflar
    "ў": "o",  "ғ": "g",  "қ": "q",  "ҳ": "h",
}


# ─────────────────────────────────────────────
# YORDAMCHI FUNKSIYALAR
# ─────────────────────────────────────────────

def remove_html_tags(text: str) -> str:
    """HTML/XML teglarni matndan tozalaydi."""
    return BeautifulSoup(text, "html.parser").get_text(separator=" ")


def normalize_uzbek_chars(text: str) -> str:
    """
    O'zbekcha apostrof variantlarini standartlashtiradi,
    so'ng o' → o, g' → g ga almashtiradi (apostrafsiz).

    Misol:
        do'stim  → dostim
        ko'cha   → kocha
        g'oya    → goya
    """
    # 1. Hamma apostrof turlarini bitta belgiga keltirish
    for apos in ("ʻ", "\u2018", "\u2019", "\u0060", "\u00b4"):
        text = text.replace(apos, "'")

    # 2. o' → o, g' → g (apostrafsiz, oddiy harf)
    text = text.replace("o'", "o")
    text = text.replace("g'", "g")

    # 3. Qolgan barcha apostrof belgilarni o'chirish
    text = text.replace("'", "")

    return text


def cyrillic_to_latin(text: str) -> str:
    """Kiril harflarini Lotin harflariga almashtiradi."""
    result = []
    for ch in text:
        lower_ch = ch.lower()
        if lower_ch in CYRILLIC_TO_LATIN:
            result.append(CYRILLIC_TO_LATIN[lower_ch])
        else:
            result.append(ch)
    return "".join(result)


# ─────────────────────────────────────────────
# ASOSIY FUNKSIYA
# ─────────────────────────────────────────────

def normalize_text(text: str) -> str:
    """
    Matnni to'liq normalizatsiya qiladi.

    Parametrlar:
        text (str): Xom matn

    Qaytaradi:
        str: Normalizatsiya qilingan matn

    Misol:
        >>> normalize_text("Men do'stim bilan ko'chada uchrashib qoldim.")
        'men dostim bilan kochada uchrashib qoldim'

        >>> normalize_text("Salom!!! O'ZBEKISTON 123.")
        'salom ozbekiston'

        >>> normalize_text("<b>G'oya</b> yaxshi.")
        'goya yaxshi'
    """
    if not text or not isinstance(text, str):
        return ""

    # 1. HTML teglarni olib tashlash
    text = remove_html_tags(text)

    # 2. Kichik harfga o'tkazish
    text = text.lower()

    # 3. Kiril → Lotin konvertatsiya
    text = cyrillic_to_latin(text)

    # 4. o' → o, g' → g, boshqa apostroflarni o'chirish
    text = normalize_uzbek_chars(text)

    # 5. Punktuatsiya va maxsus belgilarni bo'shliqqa almashtirish
    text = re.sub(r"[^\w\s]", " ", text)

    # 6. Raqamlarni olib tashlash
    text = re.sub(r"\d+", " ", text)

    # 7. Faqat lotin harflari va bo'shliqlar qolsin
    text = re.sub(r"[^a-z\s]", " ", text)

    # 8. Ko'p bo'shliqlarni birlashtirish
    text = re.sub(r"\s+", " ", text).strip()

    return text