import time
from typing import List

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.modules.normalizer import normalize_text
from app.modules.tokenizer import tokenize_text
from app.modules.stopword_remover import remove_stopwords, get_stopwords
from app.modules.stemmer import stem_words
from app.modules.spell_checker import spell_check_tokens, get_dictionary_size


# ─────────────────────────────────────────────
# ROUTER
# ─────────────────────────────────────────────

router = APIRouter(prefix="/api", tags=["NLP"])


# ─────────────────────────────────────────────
# REQUEST / RESPONSE MODELS
# ─────────────────────────────────────────────

class TextRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        max_length=10_000,
        description="Qayta ishlanadigan matn",
    )


class PipelineResponse(BaseModel):
    input: str
    normalized: str
    tokens: List[str]
    filtered: List[str]
    stemmed: List[str]
    spellchecked: List[str]
    token_count: int
    final_count: int
    processing_ms: float


# ─────────────────────────────────────────────
# PIPELINE ENDPOINT
# ─────────────────────────────────────────────

@router.post(
    "/pipeline",
    response_model=PipelineResponse,
    summary="To'liq NLP konveyer",
    description="Barcha NLP bosqichlarini ketma-ket bajaradi.",
)
def pipeline_endpoint(req: TextRequest):

    start = time.perf_counter()

    # 1. Normalizatsiya
    normalized = normalize_text(req.text)

    # 2. Tokenizatsiya
    tokens = tokenize_text(normalized)

    # 3. Stop-so'zlarni olib tashlash
    filtered = remove_stopwords(tokens)

    # 4. Stemming
    stemmed = stem_words(filtered)

    # 5. Imlo tekshiruvi — faqat oxirida, bir marta ✅
    spellchecked = spell_check_tokens(stemmed)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return PipelineResponse(
        input=req.text,
        normalized=normalized,
        tokens=tokens,
        filtered=filtered,
        stemmed=stemmed,
        spellchecked=spellchecked,
        token_count=len(tokens),
        final_count=len(spellchecked),
        processing_ms=round(elapsed_ms, 3),
    )


# ─────────────────────────────────────────────
# STATS ENDPOINT
# ─────────────────────────────────────────────

@router.get("/stats")
def stats():
    return {
        "dictionary_size": get_dictionary_size(),
        "stopwords_count": len(get_stopwords()),
        "modules": [
            "normalizer",
            "tokenizer",
            "stopword_remover",
            "stemmer",
            "spell_checker",
        ],
        "version": "2.0.0"
    }