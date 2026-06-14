"""
Uzbek Stop-So'zlarni Olib Tashlash Moduli
"""

from pathlib import Path
from typing import List, Set


BASE_DIR = Path(__file__).resolve().parent.parent
STOPWORDS_FILE = BASE_DIR / "data" / "uzbek_stopwords.txt"


BUILTIN_STOPWORDS: Set[str] = {
    # Bog'lovchilar
    "va", "ham", "yoki", "lekin", "ammo", "balki", "chunki",
    "garchi", "goh", "goho", "hatto",
    # Ko'rsatish olmoshlari
    "bu", "shu", "ul", "bular", "shular", "ular",
    "mana", "ana", "xudi",
    # Shaxs olmoshlari
    "men", "sen", "biz", "siz", "u",
    # Ko'makchilar
    "uchun", "bilan", "orqali", "haqida", "qadar", "kabi",
    "sari", "tomon", "ustida", "ostida", "ichida", "yonida",
    # Fe'l shakllari
    "edi", "ekan", "emish", "emas",
    # Yuklamalar
    "ku", "mi", "chi", "yu",
    # Boshqalar
    "juda", "yana", "faqat", "hech", "har", "barcha", "bir",
    # Normalizer o' → o qilgani uchun
    "kop", "ozim", "oz", "ozi", "bu", "da",
    "tez", "orada", "amalga", "endi", "hali",
"keyin", "avval", "beri", "qadar", "orqali",
"va", "tilida", "bilan", "uchun", "yozishga",
}


def _load_stopwords() -> Set[str]:
    stopwords = set(BUILTIN_STOPWORDS)

    try:
        with open(STOPWORDS_FILE, "r", encoding="utf-8") as fh:
            for line in fh:
                word = line.strip().lower()
                if word and not word.startswith("#"):
                    stopwords.add(word)
        print(f"✅ Stop-so'zlar yuklandi: {len(stopwords)} ta")

    except FileNotFoundError:
        print(f"⚠️  Stop-so'zlar fayli topilmadi. Ichki ro'yxat ishlatilmoqda.")

    return stopwords


STOPWORDS: Set[str] = _load_stopwords()


def remove_stopwords(tokens: List[str]) -> List[str]:
    if not tokens:
        return []
    return [
        token for token in tokens
        if token.lower().strip() not in STOPWORDS
        and len(token.strip()) > 1
    ]


def get_stopwords() -> Set[str]:
    return STOPWORDS.copy()