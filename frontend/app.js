/* ════════════════════════════════════════════════
   O'ZBEK NLP TIZIMI — app.js v2.0
   Pipeline visualization + API integration
   ════════════════════════════════════════════════ */

"use strict";

// ─────────────────────────────────────────────
// CONFIG
// ─────────────────────────────────────────────

const API_BASE   = "";           // Same origin — FastAPI serves frontend
const PIPELINE   = `${API_BASE}/api/pipeline`;
const STATS_URL  = `${API_BASE}/api/stats`;

// Pipeline step definitions
const STEPS = [
  {
    id:       "normalize",
    label:    "Normalizatsiya",
    dataKey:  "normalized",
    color:    "blue",
    render:   (d) => d.normalized || "—",
    isText:   true,
  },
  {
    id:       "tokenize",
    label:    "Tokenizatsiya",
    dataKey:  "tokens",
    color:    "blue",
    render:   (d) => d.tokens,
    isText:   false,
  },
  {
    id:       "filter",
    label:    "Stop-so'zlar",
    dataKey:  "filtered",
    color:    "amber",
    render:   (d) => d.filtered,
    isText:   false,
  },
  {
    id:       "stem",
    label:    "Stemming",
    dataKey:  "stemmed",
    color:    "purple",
    render:   (d) => d.stemmed,
    isText:   false,
  },
  {
    id:       "spell",
    label:    "Imlo Tekshiruvi",
    dataKey:  "spellchecked",
    color:    "green",
    render:   (d) => d.spellchecked,
    isText:   false,
  },
];


// ─────────────────────────────────────────────
// DOM HELPERS
// ─────────────────────────────────────────────

const $  = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

function setStep(stepId, state, countText = "") {
  const el      = $(`#step-${stepId}`);
  const statusEl = el?.querySelector(".pipe-status");
  if (!el) return;

  el.classList.remove("active", "done", "loading");

  if (state === "loading") {
    el.classList.add("loading");
    statusEl.className = "pipe-status loading";
    statusEl.textContent = "⌛";
  } else if (state === "done") {
    el.classList.add("done");
    statusEl.className = "pipe-status done";
    statusEl.textContent = countText || "✓";
  } else {
    statusEl.className = "pipe-status idle";
    statusEl.textContent = "—";
  }
}

function renderStepContent(stepId, data, color, isText) {
  const content = $(`#content-${stepId}`);
  if (!content) return;

  content.classList.add("visible");

  if (isText) {
    // For text content (normalizatsiya result)
    content.innerHTML = `<span style="color:var(--text-2)">${escapeHtml(data)}</span>`;
  } else if (Array.isArray(data)) {
    // Token chips
    const chips = data
      .map((tok, i) => {
        const delay = Math.min(i * 30, 600);
        return `<span class="t-chip ${color}" style="animation-delay:${delay}ms">${escapeHtml(tok)}</span>`;
      })
      .join("");
    content.innerHTML = `<div class="token-chips">${chips}</div>`;
  }
}

function clearStepContent(stepId) {
  const content = $(`#content-${stepId}`);
  if (content) {
    content.classList.remove("visible");
    content.innerHTML = "";
  }
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function showToast(msg, duration = 4000) {
  const toast = $("#errorToast");
  if (!toast) return;
  toast.textContent = "⚠ " + msg;
  toast.style.display = "block";
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => {
    toast.style.display = "none";
  }, duration);
}

function resetPipeline() {
  STEPS.forEach((s) => {
    setStep(s.id, "idle");
    clearStepContent(s.id);
  });
  const metricsBar    = $("#metricsBar");
  const resultSection = $("#resultSection");
  if (metricsBar)    metricsBar.style.display    = "none";
  if (resultSection) resultSection.style.display = "none";
}


// ─────────────────────────────────────────────
// MAIN PROCESS FUNCTION
// ─────────────────────────────────────────────

async function processText() {
  const inputEl = $("#inputText");
  const btn     = $("#processBtn");
  const text    = inputEl?.value.trim();

  if (!text) {
    showToast("Matn kiriting!");
    inputEl?.focus();
    return;
  }

  // Reset previous results
  resetPipeline();

  // Disable button during processing
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<span class="btn-icon loading-text">⌛</span> Qayta ishlanmoqda...`;
  }

  // Show all steps as loading sequentially
  for (const step of STEPS) {
    setStep(step.id, "loading");
    await delay(60);
  }

  try {
    const response = await fetch(PIPELINE, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ text }),
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData?.detail || `Server xatosi: ${response.status}`);
    }

    const data = await response.json();

    // Animate steps one by one
    for (let i = 0; i < STEPS.length; i++) {
      const step    = STEPS[i];
      const content = step.render(data);
      const count   = Array.isArray(content) ? `${content.length} ta` : "✓";

      setStep(step.id, "done", count);
      renderStepContent(step.id, content, step.color, step.isText);

      await delay(120);
    }

    // Show metrics
    showMetrics(data);

    // Show final result
    showFinalResult(data.spellchecked);

  } catch (err) {
    console.error("Pipeline error:", err);

    // Reset loading states
    STEPS.forEach((s) => setStep(s.id, "idle"));

    showToast(
      err.message.includes("fetch")
        ? "Server bilan aloqa yo'q. python run.py buyrug'ini bajaring."
        : err.message,
      6000
    );
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<span class="btn-icon">▶</span> Qayta Ishlash <span class="btn-shortcut">Enter</span>`;
    }
  }
}


// ─────────────────────────────────────────────
// METRICS
// ─────────────────────────────────────────────

function showMetrics(data) {
  const bar = $("#metricsBar");
  if (!bar) return;

  const mTokens = $("#mTokens");
  const mFinal  = $("#mFinal");
  const mTime   = $("#mTime");

  if (mTokens) mTokens.textContent = data.token_count   ?? data.tokens?.length ?? 0;
  if (mFinal)  mFinal.textContent  = data.final_count   ?? data.spellchecked?.length ?? 0;
  if (mTime)   mTime.textContent   = data.processing_ms != null
    ? `${data.processing_ms.toFixed(1)}ms`
    : "—";

  bar.style.display = "flex";
}


// ─────────────────────────────────────────────
// FINAL RESULT
// ─────────────────────────────────────────────

function showFinalResult(tokens) {
  const section = $("#resultSection");
  const box     = $("#resultTokens");
  if (!section || !box) return;

  box.innerHTML = tokens
    .map((tok, i) => {
      const delay = Math.min(i * 40, 800);
      return `<span class="result-token" style="animation-delay:${delay}ms">${escapeHtml(tok)}</span>`;
    })
    .join("");

  section.style.display = "block";
  section.scrollIntoView({ behavior: "smooth", block: "nearest" });
}


// ─────────────────────────────────────────────
// STATS (on load)
// ─────────────────────────────────────────────

async function loadStats() {
  try {
    const res  = await fetch(STATS_URL);
    if (!res.ok) return;
    const data = await res.json();

    const statDict = $("#statDict");
    const statStop = $("#statStop");

    if (statDict) statDict.textContent = `${data.dictionary_size.toLocaleString()} lug'at`;
    if (statStop) statStop.textContent = `${data.stopwords_count} stopword`;
  } catch {
    // Stats load failed silently
  }
}


// ─────────────────────────────────────────────
// CHAR COUNTER
// ─────────────────────────────────────────────

function updateCharCount() {
  const inp   = $("#inputText");
  const count = $("#charCount");
  if (!inp || !count) return;
  const len = inp.value.length;
  count.textContent = len === 0
    ? "0 belgi"
    : `${len.toLocaleString()} belgi`;
  count.style.color = len > 9000 ? "var(--amber)" : "";
}


// ─────────────────────────────────────────────
// SAMPLE TEXTS
// ─────────────────────────────────────────────

function initSampleButtons() {
  $$(".sample-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const inp = $("#inputText");
      if (inp) {
        inp.value = btn.dataset.text || "";
        updateCharCount();
        inp.focus();
      }
    });
  });
}


// ─────────────────────────────────────────────
// KEYBOARD SHORTCUT  (Ctrl+Enter / Cmd+Enter)
// ─────────────────────────────────────────────

function initKeyboardShortcuts() {
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      processText();
    }
  });
}


// ─────────────────────────────────────────────
// CLEAR BUTTON
// ─────────────────────────────────────────────

function initClearButton() {
  const btn = $("#clearBtn");
  if (!btn) return;
  btn.addEventListener("click", () => {
    const inp = $("#inputText");
    if (inp) {
      inp.value = "";
      updateCharCount();
      resetPipeline();
      inp.focus();
    }
  });
}


// ─────────────────────────────────────────────
// UTIL
// ─────────────────────────────────────────────

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}


// ─────────────────────────────────────────────
// INIT
// ─────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
  // Character counter
  const inp = $("#inputText");
  if (inp) {
    inp.addEventListener("input", updateCharCount);
  }

  initSampleButtons();
  initKeyboardShortcuts();
  initClearButton();
  loadStats();
});
