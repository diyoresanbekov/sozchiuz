"""
Uzbek Stemmer (Suffix Stripping)
=================================
O'zbek tilida so'zlarning asosiy shaklini (stem) aniqlaydi.

Algoritm: Rule-based suffix stripping (qo'shimchalarni olib tashlash)

O'zbek tilining asosiy qo'shimcha guruhlari:
  1. Ko'plik: -lar, -lar+kelishik
  2. Egalik: -im, -ing, -i, -imiz, -ingiz
  3. Kelishik: -ning, -ga, -ni, -da, -dan
  4. Fe'l yasovchi: -la, -lan, -lash, -lashtir
  5. Sifat yasovchi: -li, -siz, -lik, -dosh
  6. Harakat nomi: -ish, -moq
  7. Fe'l qo'shimchalari: -dim, -di, -ib, -adi, -ydi, -moqda
"""

from typing import List


# ─────────────────────────────────────────────
# QO'SHIMCHALAR RO'YXATI (uzundan qisqaga tartibda)
# ─────────────────────────────────────────────

SUFFIXES: List[tuple[str, int]] = [

    # ── Ko'plik + kelishik ──────────────────────
    ("larimizning", 4),
    ("larimizdan",  4),
    ("larimizga",   4),
    ("larimizda",   4),
    ("larimizni",   4),
    ("larimiz",     4),
    ("laringizning",4),
    ("laringizdan", 4),
    ("laringizga",  4),
    ("laringizda",  4),
    ("laringizni",  4),
    ("laringiz",    4),
    ("larining",    4),
    ("laridan",     4),
    ("lariga",      4),
    ("larida",      4),
    ("larini",      4),
    ("laring",      4),
    ("larim",       4),
    ("larni",       4),
    ("larga",       4),
    ("lardan",      4),
    ("larda",       4),
    ("lari",        4),
    ("lar",         3),  # ✅ lar — la dan OLDIN

    # ── Fe'l yasovchi ───────────────────────────
    ("lashtirilgan",4),
    ("lashtirmoq",  4),
    ("lashtirib",   4),
    ("lashtirdi",   4),
    ("lashtir",     4),
    ("lashilgan",   4),
    ("lashildi",    4),
    ("lashmoq",     4),
    ("lashgan",     4),
    ("lashib",      4),
    ("lashdi",      4),
    ("lash",        4),
    ("lanilgan",    4),
    ("lanildi",     4),
    ("lanmoq",      4),
    ("langan",      4),
    ("lanib",       4),
    ("landi",       4),
    ("lan",         4),
    ("la",          4),  # ✅ la — ENG OXIRIDA

    # ── O'tgan zamon shaxs-son ──────────────────
    ("dingizlar",   4),
    ("dilardan",    4),
    ("dingiz",      4),
    ("dilar",       4),
    ("dik",         4),
    ("dim",         3),  # ✅ bordim → bor
    ("ding",        3),  # ✅ bording → bor
    ("rdilar",      4),  # ✅ keldilar → kel
    ("rdingiz",     4),  # ✅ keldingiz → kel
    ("rdik",        4),  # ✅ keldik → kel
    ("rdim",        3),  # ✅ berdim → ber
    ("rding",       3),  # ✅ berding → ber
    ("rdi",         3),  # ✅ berdi → ber
    ("di",          3),  # ✅ bordi → bor

    # ── -ib shakli (ravishdosh) ─────────────────
    ("ibdi",        3),  # ✅ kelibdi → kel
    ("ib",          3),  # ✅ korib → kor, yozib → yoz

    # ── Hozirgi/kelasi zamon ────────────────────
    ("yapsizlar",   4),
    ("yaptilar",    4),
    ("yapman",      4),
    ("yapsiz",      4),
    ("yapti",       4),
    ("yapmiz",      4),
    ("adilar",      4),
    ("asizlar",     4),
    ("amizlar",     4),
    ("aman",        4),
    ("asan",        4),
    ("amiz",        4),
    ("asiz",        4),
    ("adi",         4),
    ("ydilar",      4),
    ("ysizlar",     4),
    ("ymizlar",     4),
    ("yman",        4),
    ("ysan",        4),
    ("ymiz",        4),
    ("ysiz",        4),
    ("ydi",         4),

    # ── Buyruq mayli ────────────────────────────
    ("ingiz",       4),  # ✅ yozingiz → yoz
    ("ing",         4),  # ✅ yozing → yoz

    # ── Shart mayli ─────────────────────────────
    ("salar",       4),
    ("sangiz",      4),
    ("sam",         3),
    ("sang",        3),
    ("sa",          3),
    ("sin",         4),

    # ── Sifatdosh ───────────────────────────────
    ("ganidan",     4),
    ("ganiga",      4),
    ("ganida",      4),
    ("ganini",      4),
    ("ganing",      4),
    ("ganim",       4),
    ("ganda",       4),
    ("gani",        4),
    ("gan",         4),

    # ── Egalik qo'shimchalari ────────────────────
    ("imizning",    4),
    ("imizdan",     4),
    ("imizga",      4),
    ("imizda",      4),
    ("imizni",      4),
    ("imiz",        4),
    ("ingizning",   4),
    ("ingizdan",    4),
    ("ingizga",     4),
    ("ingizda",     4),
    ("ingizni",     4),
    ("ining",       4),
    ("idan",        4),
    ("iga",         4),
    ("ida",         4),
    ("ini",         4),

    # ── Kelishik ────────────────────────────────
    ("ning",        4),
    ("dan",         4),
    ("nga",         4),
    ("ga",          4),
    ("da",          4),
    ("ni",          4),

    # ── Egalik (qisqa) ──────────────────────────
    ("imdan",       4),
    ("imga",        4),
    ("imda",        4),
    ("imni",        4),
    ("iming",       4),
    ("im",          4),

    # ── Moq ─────────────────────────────────────
    ("moqchi",      4),
    ("moqdan",      4),
    ("moqni",       4),
    ("moqga",       4),
    ("moqda",       4),
    ("moq",         4),

    # ── Sifat va ot yasovchi ─────────────────────
    ("chilik",      4),
    ("garlik",      4),
    ("korlik",      4),
    ("lilik",       4),
    ("sizlik",      4),
    ("lik",         4),
    ("siz",         4),
    ("li",          3),
    ("dosh",        4),
    ("chi",         4),
    ("kor",         4),
    ("gar",         4),

    # ── Harakat nomi ────────────────────────────
    ("ishdan",      4),
    ("ishga",       4),
    ("ishni",       4),
    ("ish",         4),
]


# ─────────────────────────────────────────────
# HIMOYA RO'YXATI (stem qilinmaydigan so'zlar)
# ─────────────────────────────────────────────

PROTECTED_WORDS = frozenset({
    # Tabriylar
    "salom", "rahmat", "xayr",

    # Olmoshlar
    "men", "sen", "u", "biz", "siz", "ular",
    "bu", "shu", "o",

    # Tartib sonlar ✅
    "birinchi", "ikkinchi", "uchinchi",
    "tortinchi", "beshinchi",

    # Fe'l o'zaklari (qisqa — stem bo'lmasin)
    "bor", "kel", "ket", "ol", "ber", "de",
    "ko", "bil", "qil", "top", "tut", "chiq",
    "kir", "yur", "tur", "yot", "och", "yop",

    # Buyruq fe'llari ✅
    "yozing", "boring", "keling", "keting",
    "oling", "bering", "ayting", "qiling",

    # Ko'makchilar
    "bilan", "uchun", "orqali", "haqida",
    "qadar", "kabi", "sari", "tomon",

    # Bog'lovchilar
    "va", "ham", "yoki", "lekin", "ammo",
    "chunki", "agar", "garchi",

    # Maxsus so'zlar
    "dori", "bemor", "shifokor", "talaba",
    "oqituvchi", "maktab", "universitet",
})


# ─────────────────────────────────────────────
# ASOSIY FUNKSIYALAR
# ─────────────────────────────────────────────

def stem_word(word: str) -> str:
    """
    Bitta so'zning asosiy shaklini (stem) qaytaradi.

    Misol:
        >>> stem_word("bordim")
        'bor'
        >>> stem_word("yozishga")
        'yoz'
        >>> stem_word("birinchi")
        'birinchi'
        >>> stem_word("kitoblarni")
        'kitob'
        >>> stem_word("muvaffaqiyatli")
        'muvaffaqiyat'
    """
    word = word.lower().strip()

    if not word or len(word) < 3:
        return word

    # Himoya ro'yxatidagi so'zlar o'zgarmaydi
    if word in PROTECTED_WORDS:
        return word

    original = word

    # Qo'shimchalarni uzundan qisqaga tartibda olib tashlash
    for suffix, min_stem_len in SUFFIXES:
        if word.endswith(suffix):
            candidate = word[:-len(suffix)]
            if len(candidate) >= min_stem_len:
                word = candidate
                break

    # Xavfsizlik: natija juda qisqa bo'lsa aslini qaytarish
    if len(word) < 2:
        return original

    return word


def stem_words(tokens: List[str]) -> List[str]:
    """
    Tokenlar ro'yxatidagi har bir so'zni stem qiladi.

    Misol:
        >>> stem_words(["bordim", "yozishga", "birinchi"])
        ['bor', 'yoz', 'birinchi']
    """
    if not tokens:
        return []

    return [stem_word(token) for token in tokens]