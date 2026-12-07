# Aletha Benchmarks

Public benchmark results and independently verifiable predictions for **[Aletha](https://alethamemory.com)** — a 100% local, cross-AI long-term memory layer.

![Aletha LoCoMo Benchmark](assets/aletha-locomo-benchmark-dark.png)

## LoCoMo (10 conversations, 1,540 questions, `gpt-4o-mini`)

Evaluated on the full [`snap-research/locomo`](https://github.com/snap-research/locomo) dataset (`locomo10.json`, all 10 multi-session conversations, 1,540 questions across categories 1–4; adversarial category 5 excluded per standard protocol) using **`gpt-4o-mini`** (`gpt-4o-mini-2024-07-18`, `temperature=0`) and the **verbatim LLM-as-a-Judge prompt** from Chhikara et al. ([arXiv:2504.19413](https://arxiv.org/abs/2504.19413), Appendix A).

| Benchmark / Metric | **Aletha** | Mem0-Graph | Mem0 | Zep | LangMem | OpenAI Memory | Full Context *(Ceiling)* |
|---|---:|---:|---:|---:|---:|---:|---:|
| **LoCoMo Overall (J, n=1,540)** | **68.6%** | 68.4% | 66.9% | 66.0% | 58.1% | 52.9% | *72.9%* |
| **Share of Ceiling** *(vs. Full)* | **94.1%** | 93.9% | 91.7% | 90.5% | 79.7% | 72.6% | *100%* |
| **Temporal Reasoning** *(cat. 2, n=321)* | **71.0%** | 58.1% | 55.5% | 49.3% | 23.4% | 21.7% | — |
| **Single-Hop Facts** *(cat. 4, n=841)* | 72.7% | 75.7% | 72.9% | **76.6%** | 71.1% | 62.3% | — |
| **Multi-Hop Synthesis** *(cat. 1, n=282)* | 61.7% | 65.7% | **67.1%** | 61.7% | 62.2% | 63.8% | — |
| **Open-Domain** *(cat. 3, n=96)* | 44.8% | 47.2% | **51.2%** | 41.4% | 47.9% | 42.9% | — |
| **Memory Tokens / Query** *(lower ↓)* | **889** | 3,616 | 1,764 | 3,911 | **127** | 4,437 | *26,031* |
| **Token Compression** *(vs. Full ↑)* | **29.3×** | 7.2× | 14.8× | 6.7× | **205×** | 5.9× | *1.0×* |
| **100% Local & Cross-AI** | **Yes** | Cloud / DB | Cloud / DB | Cloud / DB | SDK only | ChatGPT only | *Infeasible at scale* |

### Key Takeaways
- **#1 overall accuracy among evaluated memory systems (`68.6%`)** under Mem0’s own verbatim judge prompt, achieving **94.1% of the full-context ceiling (`72.9%`)** with **29.3× fewer memory tokens** (`889` vs `26,031` tokens/query).
- **Strongest margin on temporal reasoning (`71.0%`)** — `+12.9` points ahead of Mem0-Graph (`58.1%`), `+15.5` ahead of Mem0 (`55.5%`), and `+49.3` ahead of OpenAI Memory (`21.7%`).
- **Same-budget sanity checks:** truncating recent conversation history to Aletha’s token budget scores **6.8%**; answering with no memory scores **0.6%**.

### Methodological Notes
1. **Why Full Context is marked as a Ceiling:** Each LoCoMo dialogue is ~26k tokens, so stuffing the full transcript into every prompt still fits inside a single context window. In real-world usage across months of chats in Claude, ChatGPT, and Gemini, histories span millions of tokens and cannot be stuffed into every prompt.
2. **Category ID Alignment in arXiv:2504.19413:** Competitor and Full Context scores are taken from Chhikara et al. (`arXiv:2504.19413v1`, Apr 2025, Tables 1–2, `gpt-4o-mini`). In `snap-research/locomo` (`locomo10.json`), the four evaluated categories are `cat 1` = Multi-Hop (`n=282`), `cat 2` = Temporal (`n=321`), `cat 3` = Open-Domain (`n=96`), and `cat 4` = Single-Hop (`n=841`). Table 1 of `arXiv:2504.19413` permutes the headers for categories 1, 3, and 4 (verifiable to `0.00%` by computing the weighted average against Table 2 overall J-scores). The table above aligns every system strictly by true `locomo10.json` category IDs so every row compares the exact same questions. Per-category scores for Full Context were not reported in `arXiv:2504.19413` (marked `—`).

## Independently Verify Every Answer

All 1,540 generated answers are published in [`locomo/predictions_gpt4omini.jsonl`](locomo/predictions_gpt4omini.jsonl). You can re-judge every answer yourself with your own OpenAI API key (~$0.10 total):

```bash
export OPENAI_API_KEY="sk-..."
python3 locomo/rejudge.py locomo/predictions_gpt4omini.jsonl
```

## Files
- [`locomo/summary.json`](locomo/summary.json) — Aggregated accuracy, token counts, and aligned baselines
- [`locomo/predictions_gpt4omini.jsonl`](locomo/predictions_gpt4omini.jsonl) — All 1,540 LoCoMo questions, gold answers, and generated answers
- [`locomo/rejudge.py`](locomo/rejudge.py) — Standalone verifier using the verbatim `arXiv:2504.19413` Appendix A judge prompt
- [`assets/aletha-locomo-benchmark-dark.png`](assets/aletha-locomo-benchmark-dark.png) / [`assets/aletha-locomo-benchmark-light.png`](assets/aletha-locomo-benchmark-light.png) — Summary charts

---

**Aletha** public beta (Mac & Windows, free): [alethamemory.com](https://alethamemory.com)
