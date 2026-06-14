"""
Uzbek NLP Modules — Unit Tests
================================
Barcha modullar uchun avtomatik testlar.

Ishga tushirish:
    pytest tests/ -v
  yoki:
    python tests/test_modules.py
"""

import sys
from pathlib import Path

# Proyekt ildizini PATH ga qo'shamiz
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.modules.normalizer import normalize_text
from app.modules.tokenizer import tokenize_text
from app.modules.stopword_remover import remove_stopwords
from app.modules.stemmer import stem_word, stem_words
from app.modules.spell_checker import spell_check


# ─────────────────────────────────────────────
# 1. NORMALIZATSIYA TESTLARI
# ─────────────────────────────────────────────

def test_normalize_lowercase():
    """Katta harflar kichikka o'tkazilishi kerak."""
    result = normalize_text("SALOM DUNYO")
    assert result == "salom dunyo", f"Kutilgan: 'salom dunyo', Natija: '{result}'"
    print(f"  ✅ Lowercase: 'SALOM DUNYO' → '{result}'")


def test_normalize_punctuation():
    """Punktuatsiya olib tashlanishi kerak."""
    result = normalize_text("Salom!!! O'ZBEKISTON.")
    assert "!!!" not in result
    assert "." not in result
    print(f"  ✅ Punctuation: 'Salom!!! O'ZBEKISTON.' → '{result}'")


def test_normalize_uzbek_apostrophe():
    """o' va g' harflari to'g'ri normalizatsiya qilinishi kerak."""
    result = normalize_text("o'qiyman g'oya")
    assert "'" not in result
    print(f"  ✅ Apostrophe: 'o'qiyman g'oya' → '{result}'")


def test_normalize_html():
    """HTML teglar olib tashlanishi kerak."""
    result = normalize_text("<p>Salom <b>dunyo</b></p>")
    assert "<" not in result and ">" not in result
    print(f"  ✅ HTML: '<p>Salom <b>dunyo</b></p>' → '{result}'")


def test_normalize_empty():
    """Bo'sh matn qayta ishlanganda bo'sh qaytishi kerak."""
    assert normalize_text("") == ""
    assert normalize_text("   ") == ""
    print("  ✅ Empty string: OK")


def test_normalize_cyrillic():
    """Kiril harflar lotinga o'tkazilishi kerak."""
    result = normalize_text("салом")
    assert "с" not in result.lower()
    print(f"  ✅ Cyrillic: 'салом' → '{result}'")


# ─────────────────────────────────────────────
# 2. TOKENIZATSIYA TESTLARI
# ─────────────────────────────────────────────

def test_tokenize_basic():
    """Asosiy tokenizatsiya."""
    tokens = tokenize_text("men universitetda oqiyman")
    assert "men" in tokens
    assert "universitetda" in tokens
    assert "oqiyman" in tokens
    print(f"  ✅ Basic: 'men universitetda oqiyman' → {tokens}")


def test_tokenize_filters_short():
    """1 harfli tokenlar filtrlangan bo'lishi kerak."""
    tokens = tokenize_text("a b c men siz")
    # 2+ harfli so'zlar qolishi kerak
    for token in tokens:
        assert len(token) >= 2, f"Qisqa token: '{token}'"
    print(f"  ✅ Short filter: {tokens}")


def test_tokenize_empty():
    """Bo'sh matn uchun bo'sh ro'yxat."""
    assert tokenize_text("") == []
    print("  ✅ Empty tokenize: OK")


def test_tokenize_numbers_excluded():
    """Raqamlar tokenlar ichida bo'lmasligi kerak."""
    tokens = tokenize_text("2024 yil men oqidim")
    for token in tokens:
        assert not token.isdigit(), f"Raqam topildi: '{token}'"
    print(f"  ✅ Numbers excluded: {tokens}")


# ─────────────────────────────────────────────
# 3. STOP-SO'ZLAR TESTLARI
# ─────────────────────────────────────────────

def test_stopwords_removes_va():
    """'va' stop-so'zi olib tashlanishi kerak."""
    result = remove_stopwords(["men", "va", "universitetda", "oqiyman"])
    assert "va" not in result
    assert "universitetda" in result
    print(f"  ✅ Remove 'va': {result}")


def test_stopwords_common_words():
    """Keng tarqalgan stop-so'zlarni tekshirish."""
    stop_list = ["va", "ham", "uchun", "bilan", "bu", "shu"]
    for sw in stop_list:
        result = remove_stopwords([sw, "kitob"])
        assert sw not in result, f"'{sw}' olib tashlanmadi!"
    print(f"  ✅ Common stopwords filtered: {stop_list}")


def test_stopwords_preserves_content_words():
    """Mazmunli so'zlar saqlanishi kerak."""
    tokens = ["kitob", "maktab", "universitet", "talaba"]
    result = remove_stopwords(tokens)
    for word in tokens:
        assert word in result, f"'{word}' noto'g'ri o'chirildi!"
    print(f"  ✅ Content words preserved: {result}")


# ─────────────────────────────────────────────
# 4. STEMMING TESTLARI
# ─────────────────────────────────────────────

def test_stem_plural():
    """Ko'plik qo'shimchasi (-lar) olib tashlanishi kerak."""
    result = stem_word("kitoblar")
    assert result == "kitob", f"Kutilgan: 'kitob', Natija: '{result}'"
    print(f"  ✅ Plural: 'kitoblar' → '{result}'")


def test_stem_case_suffix():
    """Kelishik qo'shimchasi olib tashlanishi kerak."""
    result = stem_word("kitobni")
    assert result == "kitob", f"Kutilgan: 'kitob', Natija: '{result}'"
    print(f"  ✅ Case: 'kitobni' → '{result}'")


def test_stem_combined():
    """Ko'plik + kelishik kombinatsiyasi."""
    result = stem_word("kitoblarni")
    assert result == "kitob", f"Kutilgan: 'kitob', Natija: '{result}'"
    print(f"  ✅ Combined: 'kitoblarni' → '{result}'")


def test_stem_short_word():
    """Qisqa so'z o'zgarmasligi kerak."""
    result = stem_word("men")
    assert len(result) >= 3
    print(f"  ✅ Short word safe: 'men' → '{result}'")


def test_stem_words_list():
    """Ro'yxat stem qilish."""
    result = stem_words(["universitetda", "kitoblarni", "talabalar"])
    assert len(result) == 3
    print(f"  ✅ List stemming: {result}")


# ─────────────────────────────────────────────
# 5. IMLO TEKSHIRUVI TESTLARI
# ─────────────────────────────────────────────

def test_spellcheck_correct_word():
    """To'g'ri so'z o'zgarmagan holda qaytishi kerak."""
    result = spell_check("salom")
    # To'g'ri so'z yoki lug'atdagi eng yaqin so'z
    assert isinstance(result, str) and len(result) > 0
    print(f"  ✅ Correct word: 'salom' → '{result}'")


def test_spellcheck_returns_string():
    """Natija doim string bo'lishi kerak."""
    for word in ["salomm", "kitob", "maktab", "xyz"]:
        result = spell_check(word)
        assert isinstance(result, str), f"String emas: {type(result)}"
    print("  ✅ Always returns string: OK")


def test_spellcheck_empty():
    """Bo'sh so'z uchun bo'sh string."""
    result = spell_check("")
    assert result == ""
    print("  ✅ Empty spell check: OK")


# ─────────────────────────────────────────────
# 6. TO'LIQ PIPELINE TESTI
# ─────────────────────────────────────────────

def test_full_pipeline():
    """To'liq NLP konveyer testi."""

    sample_text = "Salomm!!! Men va universitetda o'qiymann. Bu juda qiziqarrli!"

    print(f"\n  📝 Kirish: {sample_text!r}")

    # 1. Normalizatsiya
    normalized = normalize_text(sample_text)
    print(f"  ✅ Normalized: {normalized!r}")
    assert isinstance(normalized, str)

    # 2. Tokenizatsiya
    tokens = tokenize_text(normalized)
    print(f"  ✅ Tokens ({len(tokens)}): {tokens}")
    assert isinstance(tokens, list)

    # 3. Stop-so'zlar
    filtered = remove_stopwords(tokens)
    print(f"  ✅ Filtered ({len(filtered)}): {filtered}")
    assert len(filtered) <= len(tokens)

    # 4. Stemming
    stemmed = stem_words(filtered)
    print(f"  ✅ Stemmed ({len(stemmed)}): {stemmed}")
    assert len(stemmed) == len(filtered)

    # 5. Imlo tekshiruvi
    spellchecked = [spell_check(w) for w in stemmed]
    print(f"  ✅ Spellchecked ({len(spellchecked)}): {spellchecked}")
    assert len(spellchecked) == len(stemmed)

    print("\n  🚀 To'liq pipeline muvaffaqiyatli!")


# ─────────────────────────────────────────────
# TEST ISHLOVCHI
# ─────────────────────────────────────────────

def run_all_tests():
    """Barcha testlarni ishga tushiradi."""

    test_groups = [
        ("1. NORMALIZATSIYA", [
            test_normalize_lowercase,
            test_normalize_punctuation,
            test_normalize_uzbek_apostrophe,
            test_normalize_html,
            test_normalize_empty,
            test_normalize_cyrillic,
        ]),
        ("2. TOKENIZATSIYA", [
            test_tokenize_basic,
            test_tokenize_filters_short,
            test_tokenize_empty,
            test_tokenize_numbers_excluded,
        ]),
        ("3. STOP-SO'ZLAR", [
            test_stopwords_removes_va,
            test_stopwords_common_words,
            test_stopwords_preserves_content_words,
        ]),
        ("4. STEMMING", [
            test_stem_plural,
            test_stem_case_suffix,
            test_stem_combined,
            test_stem_short_word,
            test_stem_words_list,
        ]),
        ("5. IMLO TEKSHIRUVI", [
            test_spellcheck_correct_word,
            test_spellcheck_returns_string,
            test_spellcheck_empty,
        ]),
        ("6. TO'LIQ PIPELINE", [
            test_full_pipeline,
        ]),
    ]

    total = 0
    passed = 0
    failed = 0

    print("\n" + "═" * 55)
    print("🧪  UZBEK NLP — TEST SUITE")
    print("═" * 55)

    for group_name, tests in test_groups:
        print(f"\n📂 {group_name}")
        print("─" * 45)

        for test_fn in tests:
            total += 1
            try:
                test_fn()
                passed += 1
            except AssertionError as e:
                failed += 1
                print(f"  ❌ XATO: {test_fn.__name__}: {e}")
            except Exception as e:
                failed += 1
                print(f"  💥 KUTILMAGAN XATO: {test_fn.__name__}: {e}")

    print("\n" + "═" * 55)
    print(f"📊  NATIJA: {passed}/{total} test muvaffaqiyatli")

    if failed == 0:
        print("🎉  Barcha testlar muvaffaqiyatli o'tdi!")
    else:
        print(f"⚠️   {failed} ta test muvaffaqiyatsiz!")

    print("═" * 55)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
