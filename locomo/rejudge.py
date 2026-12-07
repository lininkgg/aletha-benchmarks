#!/usr/bin/env python3
"""
Independently re-judge all 1,540 Aletha LoCoMo answers in predictions_gpt4omini.jsonl
using the verbatim LLM-as-a-Judge prompt from Chhikara et al. (arXiv:2504.19413, Appendix A).

Usage:
  export OPENAI_API_KEY="sk-..."
  python3 locomo/rejudge.py locomo/predictions_gpt4omini.jsonl
"""
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MEM0_JUDGE = """Your task is to label an answer to a question as "CORRECT" or "WRONG". You will be given the following data: (1) a question (posed by one user to another user), (2) a ‘gold’ (ground truth) answer, (3) a generated answer which you will score as CORRECT/WRONG.

The point of the question is to ask about something one user should know about the other user based on their prior conversations. The gold answer will usually be a concise and short answer that includes the referenced topic, for example:
Question: Do you remember what I got the last time I went to Hawaii?
Gold answer: A shell necklace
The generated answer might be much longer, but you should be generous with your grading - as long as it touches on the same topic as the gold answer, it should be counted as CORRECT.

For time related questions, the gold answer will be a specific date, month, year, etc. The generated answer might be much longer or use relative time references (like ‘last Tuesday’ or ‘next month’), but you should be generous with your grading - as long as it refers to the same date or time period as the gold answer, it should be counted as CORRECT. Even if the format differs (e.g., ‘May 7th’ vs ‘7 May’), consider it CORRECT if it’s the same date.

Now it’s time for the real question:
Question: {question}
Gold answer: {gold_answer}
Generated answer: {generated_answer}

First, provide a short (one sentence) explanation of your reasoning, then finish with CORRECT or WRONG. Do NOT include both CORRECT and WRONG in your response, or it will break the evaluation script.

Just return the label CORRECT or WRONG in a json format with the key as "label"."""


def main():
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        sys.exit("Set OPENAI_API_KEY in your environment first.")
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "locomo/predictions_gpt4omini.jsonl")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    field = sys.argv[2] if len(sys.argv) > 2 else "aletha_answer"

    def judge_one(r):
        prompt = MEM0_JUDGE.format(question=r["question"], gold_answer=r["gold"], generated_answer=r[field])
        body = json.dumps({
            "model": "gpt-4o-mini-2024-07-18",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"},
            "temperature": 0,
            "max_tokens": 64,
        }).encode("utf-8")
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        for attempt in range(5):
            try:
                req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=body, headers=headers)
                with urllib.request.urlopen(req, timeout=60) as resp:
                    d = json.loads(resp.read().decode("utf-8"))
                out = json.loads(d["choices"][0]["message"]["content"])
                return r["category"], str(out.get("label", "")).strip().upper() == "CORRECT"
            except Exception:
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"Failed judging question: {r['question']}")

    with ThreadPoolExecutor(16) as ex:
        res = list(ex.map(judge_one, rows))

    cats = ["single-hop", "multi-hop", "temporal", "open-domain"]
    print(f"Verified {len(res)} questions ({field}, gpt-4o-mini-2024-07-18, temp=0):")
    for c in cats:
        sub = [ok for cat, ok in res if cat == c]
        print(f"  {c:12}: {100*sum(sub)/len(sub):6.2f}%  (n={len(sub)})")
    print(f"  {'ALL':12}: {100*sum(ok for _, ok in res)/len(res):6.2f}%  (n={len(res)})")


if __name__ == "__main__":
    main()
