# DocuMind - Realistic Evaluation (3 public PDFs, 40 questions)

- **Date:** 2026-11-27 17:49
- **LLM:** groq / `qwen/qwen3.8-27b`
- **Embedding model:** `all-MiniLM-L6-v2`
- **Top-K:** 4 | **Similarity threshold:** 0.25 | **Chunk size / overlap:** 800 / 150
- **Questions:** 40 (30 answerable, 10 not in the documents)
- **Documents:** `faa_phak_ch12_weather_theory.pdf` (26 pages, 130 chunks), `irs_pub501_filing_information.pdf` (31 pages, 331 chunks), `nist_cybersecurity_framework_2.0.pdf` (32 pages, 132 chunks)

## Summary

| Metric | Result |
|---|---|
| Retrieval hit rate @4 | 93% (28/30) |
| MRR (mean reciprocal rank) | 0.77 |
| All pages retrieved (multi-page) | 71% (5/7) |
| Citation accuracy | 87% (26/30) |
| Answer accuracy (key facts present) | 80% (24/30) |
| Fully correct (cited + key facts) | 77% (23/30) |
| Correct "not found" (refusal rate) | 100% (10/10) |
| False "not found" on answerable | 7% (2/30) |
| Avg response time | 6.37s |
| Slowest response | 15.09s |
| LLM calls skipped (threshold) | 2/40 |
| Errors | 0 |

## By question type

| Type | Questions | Passed |
|---|---|---|
| direct | 7 | 86% (6/7) |
| multi_page | 7 | 71% (5/7) |
| near_miss | 8 | 100% (8/8) |
| off_topic | 2 | 100% (2/2) |
| reworded | 12 | 92% (11/12) |
| table | 4 | 25% (1/4) |

## Per question

| # | Type | Question | Expected | Rank | Cited | Facts | Result | Time (s) |
|---|---|---|---|---|---|---|---|---|
| 1 | direct | What are the six Functions of the CSF Core? | nist_cybersecurity_framework_2.0.pdf p.8/20/31 | 1 | ✅ | ✅ | ✅ | 0.97 |
| 2 | reworded | Which part of the framework covers keeping a list of all the laptops and servers a company owns? | nist_cybersecurity_framework_2.0.pdf p.23 | 1 | ✅ | ✅ | ✅ | 0.89 |
| 3 | reworded | What are the four maturity levels an organization can be rated at, from least to most rigorous? | nist_cybersecurity_framework_2.0.pdf p.12/29/31 | 2 | ✅ | ✅ | ✅ | 0.92 |
| 4 | multi_page | What is the difference between a Current Profile and a Target Profile, and what steps does an organization follow to create and use its Organizational Profile? | nist_cybersecurity_framework_2.0.pdf p.11+12 | 1 | ✅ | ❌ | ❌ | 1.22 |
| 5 | direct | Before version 2.0, what was the Cybersecurity Framework called? | nist_cybersecurity_framework_2.0.pdf p.2 | 1 | ✅ | ✅ | ✅ | 0.54 |
| 6 | table | What is the category identifier for Technology Infrastructure Resilience? | nist_cybersecurity_framework_2.0.pdf p.20/25 | 3 | ✅ | ✅ | ✅ | 0.58 |
| 7 | multi_page | Which subcategories deal with backups, both making them and checking them before they are used to restore systems? | nist_cybersecurity_framework_2.0.pdf p.25+28 | 1 | ✅ | ✅ | ✅ | 0.69 |
| 8 | reworded | What should a company plan for regarding vendor security risk once a contract with that vendor has ended? | nist_cybersecurity_framework_2.0.pdf p.23 | 1 | ❌ | ❌ | ❌ | 4.67 |
| 9 | table | What does an organization at Tier 3 (Repeatable) do about cybersecurity risks from its suppliers? | nist_cybersecurity_framework_2.0.pdf p.30 | 3 | ❌ | ❌ | ❌ | 0.90 |
| 10 | reworded | Does the framework tell you exactly which security controls you must put in place? | nist_cybersecurity_framework_2.0.pdf p.2/5/6/8 | 4 | ✅ | ✅ | ✅ | 7.46 |
| 11 | direct | What percentage of the atmosphere is nitrogen and what percentage is oxygen? | faa_phak_ch12_weather_theory.pdf p.2 | 1 | ✅ | ✅ | ✅ | 9.94 |
| 12 | reworded | If it is 85 °F outside and the dew point is 71 °F, roughly how high above the ground will the bottom of the clouds be? | faa_phak_ch12_weather_theory.pdf p.14 | 1 | ✅ | ✅ | ✅ | 0.78 |
| 13 | multi_page | How much does the weight of the air column change between sea level and 18,000 feet, and what is standard sea level pressure in inches of mercury and in millibars? | faa_phak_ch12_weather_theory.pdf p.3+5 | 1 | ✅ | ✅ | ✅ | 4.95 |
| 14 | reworded | Why might a plane float past its planned touchdown point when landing over bare, dry ground? | faa_phak_ch12_weather_theory.pdf p.8 | 1 | ✅ | ✅ | ✅ | 12.78 |
| 15 | direct | How long does a typical microburst last and how strong can its downdrafts be? | faa_phak_ch12_weather_theory.pdf p.11 | 1 | ✅ | ✅ | ✅ | 2.71 |
| 16 | direct | How fast do cold fronts move compared to warm fronts? | faa_phak_ch12_weather_theory.pdf p.18/20 | 1 | ✅ | ✅ | ✅ | 7.91 |
| 17 | reworded | At roughly what height does the average person start to have trouble functioning because of the thin air? | faa_phak_ch12_weather_theory.pdf p.7 | 1 | ✅ | ✅ | ✅ | 9.85 |
| 18 | multi_page | What are the three stages of a thunderstorm's life cycle, and how far away should a pilot stay from a severe thunderstorm? | faa_phak_ch12_weather_theory.pdf p.22+23 | 1 | ✅ | ✅ | ✅ | 6.83 |
| 19 | table | According to the takeoff distance chart, what is the ground roll at a pressure altitude of 5,000 feet? | faa_phak_ch12_weather_theory.pdf p.6 | 1 | ✅ | ❌ | ❌ | 9.77 |
| 20 | reworded | What kind of fog forms when cold, dry air blows across warmer water? | faa_phak_ch12_weather_theory.pdf p.15 | 1 | ✅ | ✅ | ✅ | 8.70 |
| 21 | table | What is the 2025 standard deduction for a head of household? | irs_pub501_filing_information.pdf p.25 | missed | ❌ | ✅ | ❌ | 9.81 |
| 22 | reworded | I'm 70, single, and earned $17,000 last year. Do I have to file a federal tax return? | irs_pub501_filing_information.pdf p.2 | 2 | ✅ | ✅ | ✅ | 11.72 |
| 23 | multi_page | What requirements must I meet to file as head of household, and which household expenses count toward the cost of keeping up a home? | irs_pub501_filing_information.pdf p.8+9 | 1 | ✅ | ✅ | ✅ | 8.39 |
| 24 | reworded | My son turned 19 in December and isn't in school or disabled. Does he still pass the age rule for a qualifying child? | irs_pub501_filing_information.pdf p.13 | 1 | ✅ | ✅ | ✅ | 15.09 |
| 25 | direct | What is the maximum amount of the enhanced deduction for seniors? | irs_pub501_filing_information.pdf p.1/26 | 1 | ✅ | ✅ | ✅ | 7.92 |
| 26 | multi_page | For a married couple filing jointly where both spouses are 65 or older, at what income must they file a return, and what is their standard deduction? | irs_pub501_filing_information.pdf p.2+25 | 4 | ✅ | ✅ | ✅ | 4.75 |
| 27 | multi_page | What is the gross income limit for someone to be a qualifying relative, and how much support must a person provide to claim them under a multiple support agreement? | irs_pub501_filing_information.pdf p.19+21 | 3 | ✅ | ❌ | ❌ | 8.03 |
| 28 | reworded | Which expenses am I not allowed to count when working out what it costs to maintain my home for head of household status? | irs_pub501_filing_information.pdf p.9 | 2 | ✅ | ✅ | ✅ | 8.76 |
| 29 | direct | How much net self-employment income makes filing a tax return mandatory? | irs_pub501_filing_information.pdf p.5 | missed | ❌ | ❌ | ❌ | 8.77 |
| 30 | reworded | My wife died in 2024, I haven't remarried, and my dependent child lives with me. Which filing status can I use for 2025? | irs_pub501_filing_information.pdf p.11 | 1 | ✅ | ✅ | ✅ | 10.01 |
| 31 | near_miss | What is the dollar amount of the child tax credit per qualifying child for 2025? | not found | - | - | - | ✅ | 8.71 |
| 32 | near_miss | How much is the penalty in dollars for failing to file a required tax return? | not found | - | - | - | ✅ | 8.65 |
| 33 | near_miss | What is the deadline for filing a California state income tax return? | not found | - | - | - | ✅ | 9.67 |
| 34 | near_miss | How does CSF 2.0 map to the controls in ISO/IEC 27001? | not found | - | - | - | ✅ | 5.68 |
| 35 | near_miss | How many Subcategories did version 1.1 of the Cybersecurity Framework have? | not found | - | - | - | ✅ | 6.66 |
| 36 | near_miss | What are the minimum visibility and cloud clearance requirements for VFR flight in Class B airspace? | not found | - | - | - | ✅ | 8.67 |
| 37 | near_miss | How do I decode a TAF terminal aerodrome forecast? | not found | - | - | - | ✅ | 10.76 |
| 38 | near_miss | At what temperature does water boil at an altitude of 10,000 feet? | not found | - | - | - | ✅ | 9.73 |
| 39 | off_topic | What is the capital city of Australia? | not found | - | - | - | ✅ | 0.01 |
| 40 | off_topic | Can you give me a recipe for chocolate chip cookies? | not found | - | - | - | ✅ | 0.01 |

## Failures

| Cause | Count |
|---|---|
| incomplete_answer | 3 |
| retrieval_miss | 2 |
| false_refusal | 1 |
| citation_error | 1 |

- **Q4** (multi_page) What is the difference between a Current Profile and a Target Profile, and what steps does an organization follow to create and use its Organizational Profile?
  - **Why:** `incomplete_answer` - Cited the right page but the answer is missing: scope (expected page retrieved at rank 1).
  - **Answer:** **Difference between Current and Target Profiles** * **Current Profile:** Specifies the Core outcomes an organization is currently achieving (or attempting to achieve) and characterizes how or to what extent each outcome is being achieved [nist_cybersecurity_framework_2.0.pdf, p.11]. * **Target Profile:** Specifies the desired outcomes an organization has selected and prioritized to achieve its cybersecurity risk management objectives; it considers anticipated changes to the organization’s cybersecurity posture, such as new requirements, technology adoption, and threat intelligence trends [nist_cybersecurity_framework_2.0.pdf, p.11]. **Steps to Create and Use the Organizational Profile** * **Create the Organizational Profile:** Determine what types of information the Profile should include for selected CSF outcomes and document that information; consider the risk implications of the Current Profile to inform Target Profile planning and prioritization, and consider using a Community Profile as the basis for the Target Profile [nist_cybersecurity_framework_2.0.pdf, p.12]. * **Analyze Gaps and Create Action Plan:** Conduct a gap analysis to identify and analyze differences between the Current and Target Profiles, and develop a prioritized action plan (e.g., risk register, risk detail report, Plan of Action and Milestones [POA&M]) to address those gaps [nist_cybersecurity_framework_2.0.pdf, p.12]. * **Implement and Update:** Implement the action plan to address gaps and move the ...
- **Q8** (reworded) What should a company plan for regarding vendor security risk once a contract with that vendor has ended?
  - **Why:** `false_refusal` - False refusal: the LLM said 'not found' although the expected page retrieved at rank 1.
  - **Answer:** I couldn't find this in the uploaded documents.
- **Q9** (table) What does an organization at Tier 3 (Repeatable) do about cybersecurity risks from its suppliers?
  - **Why:** `citation_error` - Citation error: expected page retrieved at rank 3, but the answer cited nist_cybersecurity_framework_2.0.pdf p.29, nist_cybersecurity_framework_2.0.pdf p.29.
  - **Note:** The Tier 3 row of Table 2 starts on p.29 but its supplier sentence continues on p.30, where the 'Tier 3' label no longer appears.
  - **Answer:** Based on the provided context, an organization at Tier 3 (Repeatable) does not have specific supplier risk actions described in the text. The context indicates that: * The organization is "generally unaware of the cybersecurity risks associated with its suppliers and the products and services it acquires and uses" [nist_cybersecurity_framework_2.0.pdf, p.29]. * It "does not act consistently or formally in response to those risks" [nist_cybersecurity_framework_2.0.pdf, p.29]. (Note: The context provided for Tier 3 describes general risk management practices, but the specific statements regarding supplier risk awareness and lack of formal action are located in the text block immediately preceding the Tier 3 header, which appears to describe the characteristics of the lower tier or the transition state, while the Tier 4 section explicitly mentions acting upon supplier risks.)
- **Q19** (table) According to the takeoff distance chart, what is the ground roll at a pressure altitude of 5,000 feet?
  - **Why:** `incomplete_answer` - Cited the right page but the answer is missing: 1,185 (expected page retrieved at rank 1).
  - **Answer:** * 1,075 feet [faa_phak_ch12_weather_theory.pdf, p.6]
- **Q21** (table) What is the 2025 standard deduction for a head of household?
  - **Why:** `retrieval_miss` - Retrieval miss: expected page NOT in the top-4 (retrieved irs_pub501_filing_information.pdf p.26, irs_pub501_filing_information.pdf p.26, irs_pub501_filing_information.pdf p.1, irs_pub501_filing_information.pdf p.30); answered from other pages (irs_pub501_filing_information.pdf p.26).
  - **Note:** Graded strictly: Table 6 on p.25 is the standard deduction chart. p.26 shows the same number, but only as a line in the worksheet for dependents.
  - **Answer:** * The 2025 standard deduction for a head of household is $23,625 [irs_pub501_filing_information.pdf, p.26].
- **Q27** (multi_page) What is the gross income limit for someone to be a qualifying relative, and how much support must a person provide to claim them under a multiple support agreement?
  - **Why:** `incomplete_answer` - Cited the right page but the answer is missing: 10% / 10 percent (expected page retrieved at rank 3; not all of pages [19, 21] were retrieved).
  - **Note:** The $5,200 limit is also in Table 5 on p.12; the 10% rule is only on p.21.
  - **Answer:** * The gross income limit for a qualifying relative is less than $5,200 [irs_pub501_filing_information.pdf, p.12]. * Under a multiple support agreement, no single person provides more than half of the person’s total support [irs_pub501_filing_information.pdf, p.19].
- **Q29** (direct) How much net self-employment income makes filing a tax return mandatory?
  - **Why:** `retrieval_miss` - Retrieval miss, so the LLM (correctly) had nothing to answer from: expected page NOT in the top-4 (retrieved irs_pub501_filing_information.pdf p.3, irs_pub501_filing_information.pdf p.4, irs_pub501_filing_information.pdf p.3, irs_pub501_filing_information.pdf p.4).
  - **Answer:** I couldn't find this in the uploaded documents.

## Root-cause analysis (written by hand after reviewing this run)

> The sections above are generated. This one is a human review of the 7 failures. It is overwritten if you re-run the script.

**Headline:** the old 15-question test said 100%. On 3 real public PDFs (89 pages, 593 chunks) with harder questions, **23/30 (77%) answerable questions are fully correct**, and **10/10 out-of-docs questions are correctly refused**. Every failure was checked against the PDF. None is a grading artefact.

| Root cause | Questions | What happened |
|---|---|---|
| **Tables lose their structure in PDF text extraction** | Q9, Q19 (Q21 partly) | pypdf reads tables cell by cell, so rows and columns get interleaved. Q19: the model read the ground roll for 4,000 ft (1,075) instead of 5,000 ft (1,185). Q9: the Tier 1/Tier 2 supplier sentences sit next to the "Tier 3" label in the flattened text, so the model attributed them to Tier 3. Only **1 of 4 table questions** passed. |
| **Retrieval misses short facts buried in lists and tables** | Q21, Q29 | Q29's answer ($400 of self-employment income) is item 3 of a long list in Table 3. That chunk's embedding is dominated by the other items, so it didn't make the top 4. Q21 found the right *number* on the dependents' worksheet (p.26), but never retrieved the real chart (p.25). |
| **Answers that need more than 4 chunks come back incomplete, without saying so** | Q4, Q27 | Top-4 means about 3,200 characters of context. Q4's answer skipped steps 1–2 of the 5-step profile process. Q27 never retrieved p.21 (the 10% rule), so the model gave a vague answer instead of saying it only had half the information. |
| **The strict prompt sometimes refuses when it shouldn't** | Q8 | The right sentence was retrieved at rank 1 (GV.SC-10, "after the conclusion of a partnership or service agreement"). But the question said "contract has ended", and the model wouldn't make that small leap, so it said "not found". The same strictness is what gives 10/10 correct refusals, so this is a trade-off. |

**What works well**
- **Refusals:** 8/8 near-miss questions were refused, including traps where the PDF *mentions* the topic but not the asked-for fact (child tax credit amount, failure-to-file penalty, CSF 1.1 subcategory count).
- **Rewording:** 11/12 reworded questions passed, so the embeddings handle paraphrase well.

**Where the hallucination protection really comes from**
- Near-miss questions had best similarity scores of **0.29–0.66**, which overlaps the answerable range (**0.38–0.82**).
- So the 0.25 similarity threshold only stopped the 2 truly off-topic questions (0.15 and 0.20).
- Every near-miss refusal came from the strict prompt, not the threshold.

**Caveats about these numbers**
- **Latency:** Groq's free tier returned **33 "429 Too Many Requests"** responses during this run, and the SDK silently retried after 1–5 s waits. So the 6.37 s average mostly measures rate limiting. The first 10 questions, before the limit kicked in, averaged **1.88 s**.
- **Run-to-run variance:** the LLM isn't fully deterministic (temperature 0.1). In the first run Q9 passed and Q10 failed. Q10 turned out to be an error in my answer key, since fixed (see its note). The headline stayed 77% both times, but expect ±1 question between runs.
- **Small sample:** 30 answerable questions means each question is about 3.3 percentage points.

**Ideas this baseline points to (not implemented; the pipeline is unchanged)**
- **Table-aware PDF parsing:** for example, pdfplumber tables saved as Markdown chunks.
- **Hybrid search:** BM25 keywords plus embeddings, then a cross-encoder reranker, for buried facts and number lookups.
- **Larger Top-K with reranking,** or splitting compound questions, for multi-page answers.
- **A prompt rule:** say so when the context covers only part of the question.
- **Re-run this exact file after each change,** to show each one helps.

_Generated by `python eval/evaluate.py --questions eval/test_questions_realistic.json --docs eval/real_docs --output eval/results_realistic.md --top-k 4`._
