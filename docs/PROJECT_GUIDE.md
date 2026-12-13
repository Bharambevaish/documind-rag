# DocuMind – The Complete Beginner's Guide

This guide explains **every part** of DocuMind in simple English, with **real examples**
taken from running the project. Read it from top to bottom once. After that, use it as a
reference when you run, test or explain the project.

**Contents**
1. [What is DocuMind? (the motto)](#1-what-is-documind-the-motto)
2. [Why do we need it?](#2-why-do-we-need-it)
3. [Words you need to know](#3-words-you-need-to-know)
4. [The big picture: two journeys](#4-the-big-picture-two-journeys)
5. [One question, followed step by step (real output)](#5-one-question-followed-step-by-step-real-output)
6. [Every file explained](#6-every-file-explained)
7. [How to run the project](#7-how-to-run-the-project)
8. [How to test everything (checklist)](#8-how-to-test-everything-checklist)
9. [How DocuMind avoids making things up](#9-how-documind-avoids-making-things-up)
10. [How we measure quality (evaluation)](#10-how-we-measure-quality-evaluation)
11. [The public demo (Streamlit Cloud)](#11-the-public-demo-streamlit-cloud)
12. [Common problems and fixes](#12-common-problems-and-fixes)
13. [Explain it in 30 seconds](#13-explain-it-in-30-seconds)

---

## 1. What is DocuMind? (the motto)

> **"Ask your documents a question. Get an answer with proof, or an honest
> 'I couldn't find this.'"**

DocuMind is a website where you:
1. **Upload** your own files (PDF, TXT or Markdown).
2. **Ask a question** in normal English, for example *"How many sick days do I get?"*
3. **Get an answer** written by an AI, built **only** from your files.
4. **See the proof**: every fact has a citation like `[company_leave_policy.pdf, p.2]`,
   so you can open that page and check it.
5. If the answer is **not** in your files, it says
   **"I couldn't find this in the uploaded documents."** It does not guess.

**A simple comparison:** imagine an exam.
- A normal chatbot is a student answering **from memory**. Sometimes it confidently invents
  answers.
- DocuMind is a student in an **open-book exam**. Before answering, it opens your book, finds
  the right page, answers from that page, and writes the page number next to the answer. If
  the book doesn't cover the question, it says so.

This technique is called **RAG: Retrieval-Augmented Generation**.
- **Retrieval** = find the right pages.
- **Augmented** = add those pages to the AI's input.
- **Generation** = the AI writes the answer.

---

## 2. Why do we need it?

| Problem with a normal AI chatbot | How DocuMind solves it |
|---|---|
| It doesn't know **your** private files (company policy, notes, contracts) | You upload them; DocuMind searches them |
| It sometimes **makes things up** (called "hallucination") | Two safety layers force it to answer only from your files (see section 9) |
| You can't tell **where** an answer came from | Every fact has a file + page citation |
| Reading a 30-page PDF to find one rule takes time | The answer comes in about 1 second |

**Real-world uses:** HR policy Q&A, studying from lecture notes, searching legal or tax
documents, company knowledge bases.

---

## 3. Words you need to know

| Word | Simple meaning | Example from this project |
|---|---|---|
| **Document** | A file you upload | `company_leave_policy.pdf` |
| **Page** | One page of a PDF. TXT and MD files count as "page 1" | page 2 of the leave policy |
| **Chunk** | A small piece of a page (about 800 characters, a paragraph or two) | The leave policy (3 pages) becomes 6 chunks |
| **Overlap** | The last 150 characters of a chunk are repeated at the start of the next, so a sentence on the border isn't cut in half | – |
| **Embedding / vector** | A list of 384 numbers that captures the *meaning* of a text | `[0.056, 0.028, 0.001, ...]` |
| **Similarity score** | How close two meanings are: 1.0 = same meaning, 0 = unrelated | "fever" vs "sick leave" = **0.41**; "fever" vs "machine learning" = **0.02** |
| **Vector database** | A database that stores chunks + vectors and finds the closest ones quickly. We use **ChromaDB** | saved in `data/chroma/` |
| **Top-K** | How many chunks we fetch per question. Default **K = 4** | – |
| **Threshold** | Minimum score (**0.25**). If even the best chunk scores lower, the question is unrelated, so we skip the AI | "Who won the World Cup?" scores 0.10, so it's skipped |
| **LLM** | Large Language Model: the AI that writes the answer. We use **Qwen3** on **Groq** (free cloud) or **Llama 3** on **Ollama** (on your laptop) | `qwen/qwen3.8-27b` |
| **Prompt** | The text we send to the LLM: rules + chunks + question | see section 5, step 6 |
| **Citation** | The `[file, p.N]` tag after a fact | `[company_leave_policy.pdf, p.2]` |
| **Hallucination** | When an AI states something false as if it were true | – |
| **Hash (SHA-256)** | A "fingerprint" of a file's content. It changes if even 1 byte changes | `a2828fd7cc1bb5c9...` |

---

## 4. The big picture: two journeys

DocuMind does two different jobs.

### Journey A: adding a document (happens once per file)

```
 Your file (PDF/TXT/MD)
        │
        ▼
 [1] LOAD ─────► read the text page by page            (src/loader.py)
        │
        ▼
 [2] FINGERPRINT ► SHA-256 hash: already stored? skip  (src/ingest.py)
        │
        ▼
 [3] CHUNK ─────► cut pages into ~800-char pieces      (src/chunker.py)
        │
        ▼
 [4] EMBED ─────► turn each chunk into 384 numbers     (src/embedder.py)
        │
        ▼
 [5] STORE ─────► save chunk + numbers + file + page   (src/vector_store.py → ChromaDB)
```

### Journey B: asking a question (happens every time you ask)

```
 Your question
        │
        ▼
 [1] EMBED the question (same model as the documents)   (src/embedder.py)
        │
        ▼
 [2] SEARCH: find the 4 closest chunks                  (src/vector_store.py)
        │
        ▼
 [3] GUARD: best score < 0.25?  ──yes──► "I couldn't find this..."  (no AI call, 0.01 s)
        │ no
        ▼
 [4] PROMPT: rules + the chunks + the question          (src/rag_pipeline.py)
        │
        ▼
 [5] GENERATE: the LLM writes the answer with citations (src/llm.py → Groq or Ollama)
        │
        ▼
 [6] SHOW: answer + sources + time, and save to the log (app.py, src/logger.py)
```

---

## 5. One question, followed step by step (real output)

Everything below is **real output** from running the project on the sample documents.

### Step 1 – Load the PDF (`loader.py`)
`company_leave_policy.pdf` → **3 pages**. The start of page 2:
```
Northwind Tech Pvt. Ltd. - Employee Leave Policy (2026)
Section 2: Sick Leave and Casual Leave
Employees receive 10 days of paid sick leave per year. Sick leave cannot be carried forward and
cannot be encashed. For sick leave of more than 2 consecutive days, the employee must upload
a medical certificate from a registered doctor ...
```

### Step 2 – Fingerprint (`ingest.py`)
SHA-256 of the file = `a2828fd7cc1bb5c9...`
- If a file with **this exact content** is already stored → **skipped** (no wasted work).
- If a file with the **same name but new content** is uploaded → the old version is
  **replaced**.

### Step 3 – Chunk (`chunker.py`)
3 pages → **6 chunks**. One chunk looks like this:
```json
{
  "id": "a2828fd7cc1b-p2-c0",
  "text": "Northwind Tech Pvt. Ltd. - Employee Leave Policy (2026)\nSection 2: Sick Leave ...",
  "metadata": { "source": "company_leave_policy.pdf", "page": 2, "chunk_index": 0 }
}
```
The id means: *file fingerprint* – *page 2* – *chunk 0*. The `source` and `page` here are what
later become the citation `[company_leave_policy.pdf, p.2]`.

### Step 4 – Embed (`embedder.py`)
The question *"How many sick days do employees get?"* becomes **384 numbers**:
`[0.056, 0.028, 0.001, 0.028, -0.008, ...]`

Why this works: similar meanings give similar numbers, **even with different words**.

| Text A | Text B | Similarity |
|---|---|---|
| "I need a day off because I have a fever" | "sick leave" | **0.41** (related) |
| "I need a day off because I have a fever" | "banana bread recipe" | 0.10 |
| "I need a day off because I have a fever" | "machine learning" | 0.02 (unrelated) |

Notice that "fever" and "sick leave" share **no words**, but the model still knows they're
related.

### Step 5 – Search (`vector_store.py`)
The database has 3 documents (16 chunks). The 4 closest chunks are:
```
1. company_leave_policy.pdf p.2  score 0.62  "...Section 2: Sick Leave and Casual Leave..."
2. company_leave_policy.pdf p.3  score 0.47  "...days per week, with their manager's approval. WFH..."
3. company_leave_policy.pdf p.2  score 0.43  "...should be informed to the manager at least one day..."
4. company_leave_policy.pdf p.1  score 0.39  "...approval from both the reporting manager..."
```
The best score is 0.62, which is above the 0.25 threshold, so we continue.

### Step 6 – Build the prompt (`rag_pipeline.py`)
What the LLM actually receives:
```
SYSTEM RULES:
1. Answer ONLY using the information in the CONTEXT below. Do not use outside knowledge.
2. After each fact, cite its source exactly as it appears in the context header, e.g. [notes.pdf, p.3].
3. If the context does not contain the answer, reply with exactly this sentence and nothing else:
   I couldn't find this in the uploaded documents.
4. Be concise and clear.

CONTEXT:
[company_leave_policy.pdf, p.2]
Northwind Tech Pvt. Ltd. - Employee Leave Policy (2026)
Section 2: Sick Leave and Casual Leave
Employees receive 10 days of paid sick leave per year. ...
---
[company_leave_policy.pdf, p.3]
...
QUESTION: How many sick days do employees get?
ANSWER:
```

### Step 7 – Generate the answer (`llm.py`)
```
* Employees receive 10 days of paid sick leave per year [company_leave_policy.pdf, p.2].
```
**Time: 1.3 seconds.** The app also marks which sources were actually cited (✅ for p.2).

### Three more real examples showing the safety features

| Question | Best score | What happened | Time |
|---|---|---|---|
| "How much maternity leave do employees get?" | 0.62 | ✅ "26 weeks of paid maternity leave for their first two children… up to 8 weeks before the delivery date `[company_leave_policy.pdf, p.3]`" | 0.99 s |
| "Who won the FIFA World Cup in 2022?" | **0.10** | Below 0.25, so the **AI was never called**: "I couldn't find this in the uploaded documents." | **0.01 s** |
| "What is the notice period if I resign from the company?" | **0.57** | The score passed the threshold (it *sounds* like HR policy), but the **AI read the chunks, found no notice period, and refused** | 3.09 s |

The last row is the most important one. The threshold alone can't catch every unanswerable
question, so the strict prompt is the second safety net. Section 9 explains both.

---

## 6. Every file explained

```
documind-rag/
├── app.py                     ← the website (Streamlit)
├── src/                       ← the "engine": one job per file
│   ├── config.py              ← all settings in one place
│   ├── loader.py              ← read PDF/TXT/MD → pages
│   ├── chunker.py             ← pages → small chunks
│   ├── embedder.py            ← text → 384 numbers
│   ├── vector_store.py        ← save/search/delete in ChromaDB
│   ├── ingest.py              ← load → fingerprint → chunk → embed → store
│   ├── llm.py                 ← talk to Groq or Ollama
│   ├── rag_pipeline.py        ← question → answer (the heart of the project)
│   └── logger.py              ← save every question to a log file
├── scripts/                   ← small command-line tools for testing
├── eval/                      ← tests that measure quality with numbers
├── data/sample_docs/          ← 3 demo documents
├── data/chroma/               ← the database (created automatically, not in Git)
├── logs/queries.jsonl         ← question history (created automatically, not in Git)
├── docs/                      ← interview notes, this guide, screenshots
└── config files               ← requirements.txt, .env, .gitignore, ...
```

**Design idea:** each file in `src/` does **one job**. If we wanted to swap ChromaDB for
another database, only `vector_store.py` would change. If we swapped Groq for another AI,
only `llm.py` would change.

### `app.py` – the website
Built with **Streamlit**, a Python library that turns a script into a website. **Streamlit
re-runs the whole script every time you click something.** That's why we use:
- `st.session_state` – memory for **one visitor** (chat history, their uploads, question
  count).
- `@st.cache_resource` – something done **once per server** (loading the sample documents at
  startup).

What you see on screen:

| Area | What it does |
|---|---|
| **Sidebar → Upload documents** | Pick files, then click **"Add to knowledge base"**. You'll see "Added: 3 pages -> 6 chunks." |
| **Sidebar → Your documents** | Every stored file with its page and chunk count. 🗑️ deletes one file. **"Clear all documents"** deletes everything (it asks "Are you sure?" first) |
| **Sidebar → Settings** | **Top-K slider** (1–10 chunks per question), **Clear chat**, and which LLM is in use |
| **💬 Chat tab** | Ask questions. Each answer shows `⏱ time · best match score`, and a **📚 Sources** box with every chunk used, its score and ✅ if cited |
| **📜 Query Logs tab** | A history of all questions: 4 summary numbers (questions asked, average time, answered from docs, errors) and a table |

Also: when the database is **empty** (for example on a fresh server), the app loads the 3
sample documents by itself and shows "Loading sample documents...".

### `src/config.py` – settings
Reads every setting from one place, in this order (first match wins):
1. `.streamlit/secrets.toml` (or the Secrets box on Streamlit Cloud)
2. `.env` file / environment variables
3. Built-in defaults

Example: `python -m src.config` prints:
```
LLM provider     : groq
Model name       : qwen/qwen3.8-27b
Groq API key     : ********xxxx        ← never printed in full
Top-K            : 4
Demo mode        : True
Embedding model  : all-MiniLM-L6-v2
Chunk size       : 800 chars (overlap 150)
Min similarity   : 0.25
```
Fixed project settings: chunk size 800, overlap 150, threshold 0.25, embedding model
`all-MiniLM-L6-v2`.

### `src/loader.py` – read files
- **PDF:** reads page by page with `pypdf`. Page numbers start at 1, like in a PDF viewer.
  Empty pages are skipped.
- **TXT / MD:** the whole file is "page 1".
- **Errors:** an unsupported type (for example `.docx`) gives *"Unsupported file type"*. A
  scanned PDF with no text layer gives *"No text found… Scanned image PDFs need OCR, which
  isn't supported."*

### `src/chunker.py` – cut into pieces
- Uses LangChain's `RecursiveCharacterTextSplitter`. It tries to cut at a paragraph break
  first, then a line break, then a sentence end (`. `), then a space. So chunks usually end
  at natural places.
- **Each page is split separately,** so a chunk never mixes two pages. That keeps every
  citation accurate.
- **Why not one big chunk per document?** One vector for a 30-page PDF would be a blurry
  average of everything. Small chunks each hold one idea, so search finds the exact
  paragraph.

### `src/embedder.py` – text to numbers
- Model: `all-MiniLM-L6-v2`. It's free, runs on a normal laptop CPU, is about a 90 MB
  download (only the first time), and outputs 384 numbers.
- Vectors are **normalised** (made length 1), so similarity is a simple multiplication (the
  "dot product").
- **Important rule:** questions and documents must use **the same model**, or the numbers
  won't be comparable.

### `src/vector_store.py` – the database
All ChromaDB work happens here: `add_chunks`, `search`, `delete_document`, `list_documents`,
`count_chunks`, `clear_all`.
- **Persistent:** saved to `data/chroma/`, so your documents survive restarts.
- Uses **cosine similarity**. ChromaDB returns a "distance", and we convert it:
  `score = 1 − distance`.
- **A small fix at the top:** on Linux servers, Python's built-in SQLite can be too old for
  ChromaDB, so we swap in a newer one (`pysqlite3`). On Windows nothing changes.

### `src/ingest.py` – adding a document, start to finish
Load → fingerprint → chunk → embed → store, with these duplicate rules:

| You upload… | Result | Message example |
|---|---|---|
| A new file | `added` | "Added: 3 pages -> 6 chunks." |
| The **exact same content** again (even with another name) | `skipped` | "Already ingested (same content as 'company_leave_policy.pdf')." |
| The **same name, changed content** | `replaced` | e.g. "Replaced: 3 pages -> 7 chunks." (old chunks deleted first) |

### `src/llm.py` – talking to the AI
- One function, `generate()`, works with **Groq** (cloud, free API key, fast) or **Ollama**
  (on your laptop, no internet needed).
- Temperature **0.1**, so answers are focused and nearly the same every time.
- Turns technical errors into **friendly messages**: missing key, wrong key, rate limit
  ("Wait a minute and try again"), no internet, model not found.
- Removes the model's hidden "thinking" text (`<think>…</think>`) before showing the
  answer.

### `src/rag_pipeline.py` – the heart of the project
`answer_question(question, top_k)` runs Journey B and returns:
```python
{"question": ..., "answer": ..., "found": True/False, "used_llm": True/False,
 "sources": [{"source", "page", "snippet", "score", "cited"}],
 "best_score": 0.62, "time_taken": 1.3}
```
Two guards stop hallucination (section 9). Weak chunks (score < 0.25) are removed even when
the best chunk is good, so they can't distract the AI.

### `src/logger.py` – history
Every question is **appended** as one line of JSON to `logs/queries.jsonl` ("JSON Lines").
Appending is fast, and a crash can't damage earlier lines. The **Query Logs** tab reads this
file.

### `scripts/` – command-line tools
| Script | What it does |
|---|---|
| `make_sample_docs.py` | Creates the 2 sample PDFs (already done; they're in `data/sample_docs/`) |
| `ingest_samples.py` | Adds the 3 sample documents to the database and prints the chunk counts |
| `ask_questions.py` | Asks 3 questions that are in the docs + 1 that isn't, and prints answers, sources and scores. You can also pass your own question |

### `eval/` – quality tests (see section 10)
| File | What it is |
|---|---|
| `evaluate.py` | Runs every test question and computes the scores |
| `test_questions.json` + `results.md` | Easy test: 15 questions on the 3 sample docs |
| `real_docs/` | 3 real public government PDFs (89 pages) |
| `test_questions_realistic.json` + `results_realistic.md` | Hard test: 40 questions on those PDFs, with an explanation of every failure |

### `data/sample_docs/` – demo documents
| File | Content |
|---|---|
| `company_leave_policy.pdf` (3 pages) | Leave rules for a made-up company "Northwind Tech": annual, sick, casual, maternity, paternity leave, work from home |
| `machine_learning_notes.pdf` (4 pages) | ML basics: types of ML, regression, overfitting, precision/recall |
| `python_data_structures.md` | Lists, tuples, dictionaries, sets |

### Config files
| File | Purpose | In Git? |
|---|---|---|
| `requirements.txt` | Exact library versions (CPU-only PyTorch, to keep the install small) | ✅ |
| `.env.example` | Template for your settings | ✅ |
| `.env` | **Your real settings + API key** | ❌ never (git-ignored) |
| `.streamlit/secrets.toml.example` | Template for Streamlit secrets | ✅ |
| `.streamlit/secrets.toml` | **Your real key** + `DEMO_MODE` | ❌ never (git-ignored) |
| `.gitignore` | Tells Git which files to never upload | ✅ |
| `.python-version` | Says the project uses Python 3.13 | ✅ |
| `PLAN.md` | The original 5-phase build plan | ✅ |
| `docs/interview-notes.md` | Interview-style explanation of every phase | ✅ |

---

## 7. How to run the project

> Your laptop is **already set up** (the `venv` folder exists and your key is saved).
> If you're on a new computer, start at "First-time setup".

### Everyday start (Windows)
Open a terminal in the `documind-rag` folder, then:
```bash
venv\Scripts\activate
```
```bash
streamlit run app.py
```
Open **http://localhost:8501** in your browser. Stop the app with `Ctrl + C` in the terminal.

> If PowerShell refuses to run `activate`, skip activation and call Python inside the venv
> directly: `venv\Scripts\python.exe -m streamlit run app.py`.

### ⚠️ Important: local demo mode
Your local `.streamlit/secrets.toml` contains `DEMO_MODE = "true"`, and secrets win over
`.env`. So **locally the app also runs in demo mode**:
- the yellow banner
- upload limits and a 20-question limit
- 🗑️ only on files you uploaded in *this* browser session, so you can't delete the sample
  docs or your older uploads, and there's no "Clear all"

For full local testing, open `.streamlit/secrets.toml`, change the line to
`DEMO_MODE = "false"`, and restart the app. Change it back to `"true"` if you want to test the
demo behaviour. (The live website uses its own Secrets box, so this local file doesn't affect
it.)

### First-time setup (new computer)
```bash
git clone https://github.com/Bharambevaish/documind-rag.git
```
```bash
cd documind-rag
```
```bash
python -m venv venv
```
```bash
venv\Scripts\activate
```
```bash
pip install -r requirements.txt
```
```bash
copy .env.example .env
```
Then:
- Open `.env` and paste your key from https://console.groq.com/keys after `GROQ_API_KEY=`.
- The install downloads PyTorch, so it takes a few minutes.
- The first app start downloads the embedding model (about 90 MB, 30–60 seconds).

### Using Ollama instead of Groq (no internet, no key)
1. Install Ollama from https://ollama.com.
2. Run `ollama pull llama3`.
3. In `.env`, set `LLM_PROVIDER=ollama`, and remove `LLM_PROVIDER` from
   `.streamlit/secrets.toml` (secrets win over `.env`).
4. Restart the app. Demo mode always forces Groq, so also set `DEMO_MODE = "false"`.

---

## 8. How to test everything (checklist)

Run these in order with the venv activated. ✅ shows what you should see.

### Test 1 – Settings load correctly
```bash
python -m src.config
```
✅ Provider `groq`, the key shown as `********` plus its last 4 characters, Top-K 4.

### Test 2 – Adding documents works, and duplicates are skipped
```bash
python scripts/ingest_samples.py
```
✅ The first time: `added` for each file. Run it **again**: every file says `skipped`
(the fingerprint check works). The final list shows every document in your database.

> Your local database also contains your own uploads (your resume and the court PDF), so
> they'll appear in the list too. That's normal.

### Test 3 – Questions from the command line
```bash
python scripts/ask_questions.py
```
✅ 3 answers with citations (`company_leave_policy.pdf, p.2`, `machine_learning_notes.pdf, p.4`
and `p.3`), then the World Cup question says **"I couldn't find this…"** with
**"LLM skipped"**.

Ask your own:
```bash
python scripts/ask_questions.py "Can I carry forward unused leave?"
```

### Test 4 – The website (set `DEMO_MODE = "false"` first, see section 7)
Start it with `streamlit run app.py` and try each row:

| # | Do this | ✅ Expected |
|---|---|---|
| 1 | Ask **"How many sick days do employees get?"** | "10 days of paid sick leave" with `[company_leave_policy.pdf, p.2]` |
| 2 | Open **📚 Sources** under the answer | 4 chunks with scores; p.2 marked ✅ cited |
| 3 | Ask **"How much maternity leave is there?"** | 26 weeks, cited p.3 |
| 4 | Ask **"Who won the FIFA World Cup in 2022?"** | "I couldn't find this…" + "LLM skipped", in about 0.01 s |
| 5 | Ask **"What is the notice period if I resign?"** | "I couldn't find this…" (the AI read the chunks and refused) |
| 6 | Ask **"What is overfitting and how do I reduce it?"** | Cited answer from `machine_learning_notes.pdf` |
| 7 | Upload any small PDF or TXT of your own → **Add to knowledge base** | "Added: N pages -> M chunks." It appears in *Your documents* |
| 8 | Ask a question about **your** file | Answer cites your file name and page |
| 9 | Upload the **same file again** | "Already ingested (same content as …)" |
| 10 | Edit the file, keep the same name, and upload it | "Replaced: …" |
| 11 | Click 🗑️ next to your file | It disappears; questions about it now say "not found" |
| 12 | Move the **Top-K slider** to 1, then ask question 1 again | Still answered, now with only 1 source |
| 13 | Click **Clear chat** | The conversation empties (documents stay) |
| 14 | Open **📜 Query Logs** | All your questions, times, scores and sources; the summary numbers at the top |
| 15 | Try to upload a `.docx` or an image | The uploader refuses it ("file type not allowed"); only PDF, TXT and MD are accepted. (A *scanned* PDF is accepted but gives "No text found… OCR".) |

### Test 5 – Demo mode (set `DEMO_MODE = "true"`, restart)
✅ What you should see:
- the yellow banner "Public demo – please don't upload private documents"
- no 🗑️ on sample docs and no "Clear all"
- "N of 20 demo questions left"
- uploads limited to 5 MB per file and 3 files
- Query Logs shows only your own questions

### Test 6 – Quality numbers (evaluation)
Easy test, on a clean copy of the sample docs:
```bash
python eval/evaluate.py --docs data/sample_docs --output eval/my_sample_run.md
```
✅ About 100% hit rate, 100% citations, 3/3 correct "not found".

Hard test, on the real PDFs (takes about 5 minutes):
```bash
python eval/evaluate.py --questions eval/test_questions_realistic.json --docs eval/real_docs --output eval/my_realistic_run.md
```
✅ About 77% fully correct and 10/10 correct refusals. Expect ±1 question between runs.

> **Always use `--output` with a new file name, as above.** Without it, the script
> overwrites the committed reports, and `results_realistic.md` would lose its hand-written
> analysis. `--docs` builds a separate test database, so your own uploads never mix into
> the scores.

### Test 7 – The live website
Open https://documind-rag-gj29pautkaopcgeanv7cbh.streamlit.app
✅ The banner, the 3 sample docs, and test rows 1, 4 and 5 from Test 4 work.

---

## 9. How DocuMind avoids making things up

Two safety layers work together:

**Layer 1 – The similarity threshold (before the AI)**
- If even the best chunk scores below **0.25**, the question has nothing to do with your
  files.
- DocuMind answers "I couldn't find this…" **without calling the AI**. That's faster (0.01 s),
  free, and the AI can't invent anything.
- Example: "Who won the World Cup?" scored 0.10.
- How 0.25 was chosen: real questions scored 0.34–0.72 and unrelated ones 0.08–0.14, so 0.25
  sits in the gap.

**Layer 2 – The strict prompt (inside the AI)**
- The AI must use **only** the given chunks, cite every fact, and reply with the exact
  "couldn't find" sentence if the chunks don't contain the answer.
- Example: "What is the notice period?" scored 0.57 because it *sounds* like HR policy, but
  the AI saw no notice period and refused.

**Why both?** On the realistic test, the tricky "near-miss" questions scored **0.29–0.66**,
the same range as real questions (0.38–0.82). No threshold can separate them, so Layer 2 did
all 8 of those refusals. Layer 1 handles clearly unrelated questions cheaply.

**Also:**
- Temperature 0.1 keeps the AI focused.
- Citations let you check every fact yourself.

---

## 10. How we measure quality (evaluation)

"It seems to work" isn't proof. `eval/evaluate.py` gives **numbers**:

| Metric | Simple meaning |
|---|---|
| **Hit rate @4** | Was the page with the answer among the 4 chunks found? (If not, the AI can't answer.) |
| **MRR** | On average, how high was the right chunk ranked? 1.0 = always first |
| **Citation accuracy** | Did the answer cite the right page? |
| **Answer accuracy** | Does the answer contain the key facts (for example "23,625")? |
| **Correct "not found"** | For questions NOT in the docs, did it refuse instead of guessing? |
| **False "not found"** | For questions that ARE in the docs, how often did it wrongly refuse? |
| **Response time** | Seconds from question to answer |

### Results
| | Easy test (3 sample docs, 15 Qs) | **Hard test (3 real PDFs, 40 Qs)** |
|---|---|---|
| Hit rate @4 | 100% | 93% |
| Citation accuracy | 100% | 87% |
| Fully correct | 100% | **77%** |
| Correct "not found" | 3/3 | **10/10** |
| Table questions | – | **1/4** (weakest area) |

**Why the hard test scores lower (honest weaknesses):**
1. **Tables:** PDF text extraction mixes up rows and columns, so the AI sometimes reads the
   wrong row.
2. **Facts buried in long lists** are sometimes not among the top 4 chunks.
3. **Answers that need many chunks** (more than 4) come back incomplete.
4. **Rare over-caution:** once, the AI refused although the right text was found.

**Ideas for next time** (not done yet):
- table-aware PDF reading
- keyword search + vector search together ("hybrid search")
- a reranker
- a larger Top-K for big questions

Full details: [`eval/results_realistic.md`](../eval/results_realistic.md).

---

## 11. The public demo (Streamlit Cloud)

Live link: https://documind-rag-gj29pautkaopcgeanv7cbh.streamlit.app
- **Redeploys automatically:** every `git push` to `main` updates the site within a few
  minutes.
- **The API key** lives in the app's **Settings → Secrets** box on share.streamlit.io, never
  in GitHub.
- **Sample docs load by themselves:** the server starts with an empty disk, so the app adds
  the 3 sample docs on first start.
- **Demo mode** protects the public site:
  - a banner
  - sample docs can't be deleted
  - uploads limited to 5 MB per file and 3 files per visitor
  - 20 questions per visitor
  - each visitor sees only their own logs
- **Known limit:** uploads are shared by all visitors until the server restarts. That's why
  the banner says not to upload private files.

---

## 12. Common problems and fixes

| Problem | Fix |
|---|---|
| "GROQ_API_KEY is missing" | Locally: put the key in `.env` (or `.streamlit/secrets.toml`). On the website: add `GROQ_API_KEY = "gsk_..."` in Settings → Secrets. The message lists which secret names the app can see |
| "Groq rate limit reached" | The free tier limits requests per minute. Wait about 1 minute |
| `streamlit` is not recognized | The venv isn't active. Run `venv\Scripts\activate`, or use `venv\Scripts\python.exe -m streamlit run app.py` |
| First start is slow | The embedding model downloads once (about 90 MB). Later starts are fast |
| "No text found… OCR" | It's a scanned image PDF. Use a PDF with selectable text |
| Upload limits / no delete buttons locally | Your `secrets.toml` has `DEMO_MODE = "true"` (see section 7) |
| Answers mention old files | Delete them with 🗑️, or use "Clear all documents" (normal mode only) |
| Computer runs out of memory | Close other apps. The model + PyTorch need about 2 GB of RAM |

---

## 13. Explain it in 30 seconds

> "DocuMind is a RAG app: you upload PDFs and ask questions in plain English.
>
> When you upload a file, I split it into small overlapping chunks and turn each chunk into a
> 384-number embedding that captures its meaning. I store those in ChromaDB, together with the
> file name and page number.
>
> When you ask a question, I embed it the same way, find the 4 closest chunks, and give only
> those to an LLM with strict rules: answer only from this text, and cite the page. If nothing
> relevant is found, it says 'I couldn't find this' instead of guessing.
>
> I measured it too. It's 100% on my own small test, and 77% fully correct on 40 harder
> questions about real government PDFs, with every out-of-scope question correctly refused.
> I know exactly why the failures happen: mainly tables and facts buried in long lists."

**Tech stack in one line:**
- Python + Streamlit (UI)
- pypdf (reading)
- LangChain text splitter (chunking)
- sentence-transformers `all-MiniLM-L6-v2` (embeddings)
- ChromaDB (vector database)
- Groq Qwen3 / Ollama Llama 3 (LLM)
- deployed on Streamlit Community Cloud
