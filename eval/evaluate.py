"""
evaluate.py - measure how well DocuMind works, with numbers instead of "it seems fine".

For every question in a question file we run:
  1. RETRIEVAL ONLY - is an expected (file, page) among the top-K chunks?
  2. THE FULL PIPELINE - answer_question(): is the answer cited, factually right,
     or correctly "not found"? How long did it take?

Metrics (printed and saved to a Markdown report):
  * Retrieval hit rate @K - % of answerable questions where an expected page was retrieved.
                            If retrieval misses, the LLM can't possibly answer correctly.
  * All pages retrieved   - multi-page questions only: were ALL the needed pages retrieved?
  * MRR (Mean Reciprocal Rank) - average of 1/rank of the first correct chunk
                            (1.0 = always ranked first, 0.5 = usually second, 0 = never found).
  * Citation accuracy     - % of answerable questions answered AND citing an expected page.
  * Answer accuracy       - % of answerable questions whose answer contains the key facts
                            (`answer_keywords` - a cheap, transparent check, not an LLM judge).
  * Fully correct         - cited correctly AND contains the key facts.
  * Correct "not found"   - % of out-of-docs questions where the app refused instead of guessing.
  * False refusals        - % of answerable questions where the app wrongly said "not found".
  * Avg response time     - end-to-end seconds per question (retrieval + LLM).
Every failure gets an automatic reason (retrieval miss, citation error, ...).

Question format (JSON list):
    {"id": 1, "question": "...", "type": "reworded",          # type is optional
     "expected_source": "file.pdf",   # null = NOT in the documents, the app should refuse
     "expected_pages": [3, 4],        # any of these pages counts (old files: "expected_page": 3)
     "needs_all_pages": true,         # optional: the answer needs ALL the pages above
     "answer_keywords": ["29.92", ["half", "50"]]}   # optional: all must appear; a list = any of

Run:
    python eval/evaluate.py                     # the 15 sample-doc questions, uses the app's database
    python eval/evaluate.py --top-k 2
    python eval/evaluate.py --questions eval/test_questions_realistic.json \\
        --docs eval/real_docs --output eval/results_realistic.md
`--docs` indexes that folder into its own database (eval/.chroma/<folder>), so the
evaluation never touches - or depends on - what you uploaded in the app.
"""

import argparse
import json
import re
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

# Allow `from src...` imports when running this file directly.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import vector_store  # noqa: E402
from src.config import settings  # noqa: E402
from src.embedder import embed_query  # noqa: E402
from src.ingest import ingest_file  # noqa: E402
from src.llm import LLMError  # noqa: E402
from src.loader import SUPPORTED_EXTENSIONS  # noqa: E402
from src.rag_pipeline import answer_question  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EVAL_DIR.parent
DEFAULT_QUESTIONS = EVAL_DIR / "test_questions.json"
DEFAULT_OUTPUT = EVAL_DIR / "results.md"

RATE_LIMIT_RETRIES = 3       # Groq's free tier allows only so many tokens per minute
RATE_LIMIT_WAIT_SECONDS = 30

# Citations look like [file.pdf, p.3] (the format the system prompt asks for).
CITATION = re.compile(r"\[([^\[\]]+?),\s*p\.\s*(\d+)\]")


# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
def use_isolated_store(docs_dir: Path) -> None:
    """Point the vector store at eval/.chroma/<folder> and index every document in `docs_dir`."""
    store = EVAL_DIR / ".chroma" / docs_dir.name
    # Settings are frozen for the app; for this one evaluation process we redirect the DB.
    object.__setattr__(settings, "chroma_dir", store)
    vector_store.get_collection.cache_clear()
    for path in sorted(docs_dir.iterdir()):
        if path.suffix.lower() in SUPPORTED_EXTENSIONS:
            print(f"  {path.name}: {ingest_file(path)['message']}")


# ---------------------------------------------------------------------------
# Scoring helpers
# ---------------------------------------------------------------------------
def expected_pages(item: dict) -> list[int]:
    return item.get("expected_pages") or [item["expected_page"]]


def _normalise(text: str) -> str:
    """Lower-case, straight quotes/dashes, and '15,750' -> '15750' so formatting doesn't matter."""
    text = text.lower().replace("’", "'").replace("–", "-").replace("—", "-")
    return re.sub(r"(?<=\d),(?=\d)", "", text)


def missing_keywords(answer: str, keywords: list) -> list[str]:
    """Return the key facts the answer doesn't mention. A keyword list means 'any of these'."""
    answer = _normalise(answer)
    missing = []
    for keyword in keywords:
        options = keyword if isinstance(keyword, list) else [keyword]
        if not any(_normalise(option) in answer for option in options):
            missing.append(" / ".join(options))
    return missing


def cited_pages(answer: str) -> list[tuple[str, int]]:
    return [(source.strip(), int(page)) for source, page in CITATION.findall(answer)]


def run_pipeline(question: str, top_k: int) -> dict:
    """answer_question(), retried a few times when Groq's free-tier rate limit is hit."""
    for attempt in range(RATE_LIMIT_RETRIES + 1):
        try:
            return answer_question(question, top_k=top_k)
        except LLMError as e:
            if "rate limit" not in str(e).lower() or attempt == RATE_LIMIT_RETRIES:
                raise
            print(f"    rate limited - waiting {RATE_LIMIT_WAIT_SECONDS}s and retrying...")
            time.sleep(RATE_LIMIT_WAIT_SECONDS)


def evaluate_question(item: dict, top_k: int) -> dict:
    """Run retrieval and the full pipeline for one test question."""
    answerable = item["expected_source"] is not None
    pages = expected_pages(item) if answerable else []
    row = {**item, "answerable": answerable, "pages": pages, "type": item.get("type", "-")}

    # 1) Retrieval only: where (if anywhere) does an expected page rank?
    chunks = vector_store.search(embed_query(item["question"]), top_k)
    row["retrieved"] = [(c["source"], c["page"]) for c in chunks]
    row["rank"] = next((position for position, (source, page) in enumerate(row["retrieved"], start=1)
                        if source == item["expected_source"] and page in pages), None)
    retrieved_pages = {page for source, page in row["retrieved"] if source == item["expected_source"]}
    row["all_pages_retrieved"] = set(pages) <= retrieved_pages

    # 2) Full pipeline, exactly as the app runs it.
    try:
        result = run_pipeline(item["question"], top_k)
    except LLMError as e:
        return {**row, "error": str(e), "passed": False, "found": False, "used_llm": True,
                "time_taken": None, "best_score": None, "answer": "", "cited": [],
                "citation_ok": False, "answer_ok": False, "missing": []}

    cited = cited_pages(result["answer"]) if result["found"] else []
    citation_ok = result["found"] and any((item["expected_source"], p) in cited for p in pages)
    missing = missing_keywords(result["answer"], item.get("answer_keywords", [])) if result["found"] else []
    answer_ok = result["found"] and not missing
    passed = (citation_ok and answer_ok) if answerable else not result["found"]

    return {**row, "error": None, "passed": passed, "found": result["found"],
            "used_llm": result["used_llm"], "time_taken": result["time_taken"],
            "best_score": result["best_score"], "answer": result["answer"], "cited": cited,
            "citation_ok": citation_ok, "answer_ok": answer_ok, "missing": missing}


def _fmt_pages(pairs: list[tuple[str, int]]) -> str:
    return ", ".join(f"{source} p.{page}" for source, page in pairs) or "nothing"


def failure_reason(r: dict, top_k: int) -> tuple[str, str]:
    """Explain why a question failed: (short cause, longer explanation)."""
    if r["error"]:
        return "error", f"LLM error: {r['error']}"
    if not r["answerable"]:
        return "hallucination", (f"Answered a question the documents don't cover "
                                 f"(best similarity {r['best_score']:.2f}, cited {_fmt_pages(r['cited'])}).")
    where = (f"expected page retrieved at rank {r['rank']}" if r["rank"]
             else f"expected page NOT in the top-{top_k} (retrieved {_fmt_pages(r['retrieved'])})")
    if r.get("needs_all_pages") and not r["all_pages_retrieved"]:
        where += f"; not all of pages {r['pages']} were retrieved"
    if not r["found"]:
        if not r["used_llm"]:
            return "threshold_skip", (f"Similarity guard: best score {r['best_score']:.2f} < "
                                      f"{settings.similarity_threshold}, so the LLM was skipped ({where}).")
        if r["rank"]:
            return "false_refusal", f"False refusal: the LLM said 'not found' although the {where}."
        return "retrieval_miss", f"Retrieval miss, so the LLM (correctly) had nothing to answer from: {where}."
    if not r["citation_ok"]:
        if r["rank"]:
            return "citation_error", f"Citation error: {where}, but the answer cited {_fmt_pages(r['cited'])}."
        return "retrieval_miss", f"Retrieval miss: {where}; answered from other pages ({_fmt_pages(r['cited'])})."
    return "incomplete_answer", f"Cited the right page but the answer is missing: {'; '.join(r['missing'])} ({where})."


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def percent(part: int, whole: int) -> str:
    return f"{100 * part / whole:.0f}% ({part}/{whole})" if whole else "n/a"


def summarise(rows: list[dict], top_k: int) -> dict:
    answerable = [r for r in rows if r["answerable"]]
    unanswerable = [r for r in rows if not r["answerable"]]
    multi_page = [r for r in answerable if r.get("needs_all_pages")]
    with_keywords = [r for r in answerable if r.get("answer_keywords")]
    times = [r["time_taken"] for r in rows if r["time_taken"] is not None]
    summary = {
        f"Retrieval hit rate @{top_k}": percent(sum(r["rank"] is not None for r in answerable), len(answerable)),
        "MRR (mean reciprocal rank)": f"{sum(1 / r['rank'] for r in answerable if r['rank']) / len(answerable):.2f}"
                                      if answerable else "n/a",
    }
    if multi_page:
        summary["All pages retrieved (multi-page)"] = percent(sum(r["all_pages_retrieved"] for r in multi_page),
                                                              len(multi_page))
    summary["Citation accuracy"] = percent(sum(r["citation_ok"] for r in answerable), len(answerable))
    if with_keywords:
        summary["Answer accuracy (key facts present)"] = percent(sum(r["answer_ok"] for r in with_keywords),
                                                                 len(with_keywords))
        summary["Fully correct (cited + key facts)"] = percent(sum(r["passed"] for r in answerable), len(answerable))
    summary.update({
        'Correct "not found" (refusal rate)': percent(sum(r["passed"] for r in unanswerable), len(unanswerable)),
        'False "not found" on answerable': percent(sum(not r["found"] and not r["error"] for r in answerable),
                                                   len(answerable)),
        "Avg response time": f"{sum(times) / len(times):.2f}s" if times else "n/a",
        "Slowest response": f"{max(times):.2f}s" if times else "n/a",
        "LLM calls skipped (threshold)": f"{sum(not r['used_llm'] for r in rows)}/{len(rows)}",
        "Errors": str(sum(r["error"] is not None for r in rows)),
    })
    return summary


def _display_path(path: Path) -> str:
    """Path relative to the project when possible (for the report and the console)."""
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


def _cell(text: str) -> str:
    """Make text safe for a Markdown table cell."""
    return " ".join(str(text).split()).replace("|", "\\|")


def write_markdown(rows: list[dict], summary: dict, top_k: int, title: str, output: Path,
                   questions_file: Path, docs_dir: Path | None) -> None:
    command = f"python eval/evaluate.py --questions {_display_path(questions_file)}"
    if docs_dir:
        command += f" --docs {_display_path(docs_dir)}"
    command += f" --output {_display_path(output)} --top-k {top_k}"

    lines = [
        f"# {title}",
        "",
        f"- **Date:** {datetime.now():%Y-%m-%d %H:%M}",
        f"- **LLM:** {settings.llm_provider} / `{settings.model_name}`",
        f"- **Embedding model:** `{settings.embedding_model}`",
        f"- **Top-K:** {top_k} | **Similarity threshold:** {settings.similarity_threshold} | "
        f"**Chunk size / overlap:** {settings.chunk_size} / {settings.chunk_overlap}",
        f"- **Questions:** {len(rows)} ({sum(r['answerable'] for r in rows)} answerable, "
        f"{sum(not r['answerable'] for r in rows)} not in the documents)",
    ]
    documents = vector_store.list_documents()
    lines.append(f"- **Documents:** " + ", ".join(f"`{d['source']}` ({d['pages']} pages, {d['chunks']} chunks)"
                                                   for d in documents))
    lines += ["", "## Summary", "", "| Metric | Result |", "|---|---|",
              *[f"| {name} | {value} |" for name, value in summary.items()]]

    types = sorted({r["type"] for r in rows})
    if types != ["-"]:
        lines += ["", "## By question type", "", "| Type | Questions | Passed |", "|---|---|---|"]
        for question_type in types:
            group = [r for r in rows if r["type"] == question_type]
            lines.append(f"| {question_type} | {len(group)} | {percent(sum(r['passed'] for r in group), len(group))} |")

    lines += ["", "## Per question", "",
              "| # | Type | Question | Expected | Rank | Cited | Facts | Result | Time (s) |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["answerable"]:
            expected = f"{r['expected_source']} p.{'+'.join(map(str, r['pages'])) if r.get('needs_all_pages') else '/'.join(map(str, r['pages']))}"
            rank = str(r["rank"]) if r["rank"] else "missed"
            cited = "✅" if r["citation_ok"] else "❌"
            facts = ("✅" if r["answer_ok"] else "❌") if r.get("answer_keywords") else "-"
        else:
            expected, rank, cited, facts = "not found", "-", "-", "-"
        status = "⚠️ error" if r["error"] else ("✅" if r["passed"] else "❌")
        time_taken = f"{r['time_taken']:.2f}" if r["time_taken"] is not None else "-"
        lines.append(f"| {r['id']} | {r['type']} | {_cell(r['question'])} | {_cell(expected)} | {rank} | "
                     f"{cited} | {facts} | {status} | {time_taken} |")

    failures = [r for r in rows if not r["passed"]]
    reasons = {r["id"]: failure_reason(r, top_k) for r in failures}
    lines += ["", "## Failures", ""]
    if not failures:
        lines.append("None - every question passed.")
    else:
        lines += ["| Cause | Count |", "|---|---|",
                  *[f"| {cause} | {count} |" for cause, count in Counter(c for c, _ in reasons.values()).most_common()],
                  ""]
        for r in failures:
            cause, explanation = reasons[r["id"]]
            answer = " ".join(r["answer"].split())
            lines += [f"- **Q{r['id']}** ({r['type']}) {r['question']}",
                      f"  - **Why:** `{cause}` - {explanation}"]
            if r.get("note"):
                lines.append(f"  - **Note:** {r['note']}")
            if answer:
                lines.append(f"  - **Answer:** {answer[:1500]}{'...' if len(answer) > 1500 else ''}")

    lines += ["", f"_Generated by `{command}`._", ""]
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console + emoji / curly quotes
    parser = argparse.ArgumentParser(description="Evaluate DocuMind retrieval and answers.")
    parser.add_argument("--top-k", type=int, default=settings.top_k, help="chunks to retrieve")
    parser.add_argument("--questions", type=Path, default=DEFAULT_QUESTIONS, help="question file (JSON)")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Markdown report to write")
    parser.add_argument("--docs", type=Path, help="folder of documents to index into a separate eval database")
    parser.add_argument("--title", default="DocuMind - Evaluation Results", help="report heading")
    args = parser.parse_args()
    top_k = args.top_k
    questions_file, output = args.questions.resolve(), args.output.resolve()
    docs_dir = args.docs.resolve() if args.docs else None

    if docs_dir:
        print(f"Indexing {docs_dir.name}/ into its own evaluation database...")
        use_isolated_store(docs_dir)
    if vector_store.count_chunks() == 0:
        print("The vector store is empty. Run `python scripts/ingest_samples.py` first (or pass --docs).")
        return

    questions = json.loads(questions_file.read_text(encoding="utf-8"))
    print(f"\nEvaluating {len(questions)} questions | {settings.llm_provider}/{settings.model_name} | Top-K {top_k}\n")

    rows = []
    for item in questions:
        row = evaluate_question(item, top_k)
        rows.append(row)
        status = "ERROR" if row["error"] else ("PASS" if row["passed"] else "FAIL")
        time_taken = f"{row['time_taken']:.2f}s" if row["time_taken"] is not None else "-"
        print(f"  [{status:>5}] Q{row['id']:<2} {time_taken:>6}  {row['question']}")

    summary = summarise(rows, top_k)
    print("\nSummary")
    for name, value in summary.items():
        print(f"  {name:<38} {value}")

    write_markdown(rows, summary, top_k, args.title, output, questions_file, docs_dir)
    print(f"\nSaved to {_display_path(output)}")


if __name__ == "__main__":
    main()
