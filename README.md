# AccuKnox AI Security Engineer Trainee - Assignment Submission

**Candidate:** Narayana Dasari  
**Role:** AI Security Engineer Trainee - AccuKnox

## Table of Contents

- [Documented Assumptions](#documented-assumptions)
- [Problem Statement 1: API, Data Processing, and CSV Import](#problem-statement-1-api-data-processing-and-csv-import)
- [Problem Statement 2: Technical Answers](#problem-statement-2-technical-answers)
- [Problem Statement 3: Project Showcase](#problem-statement-3-project-showcase)

## Documented Assumptions

- Network access to `https://openlibrary.org` is available for `assignment_1/api_to_sqlite.py`.
- No public, stable API returns ready-made student test scores, so `assignment_1/score_visualizer.py` spins up a local Flask/Werkzeug mock endpoint on `127.0.0.1:5057` serving a fixed JSON payload of 10 students; the fetch and JSON parsing path is identical to consuming a real remote API.
- `matplotlib` uses the non-interactive `Agg` backend so the chart can be saved without a display server.
- `assignment_1/csv_to_sqlite.py` generates `users.csv` fresh on each run, making the data deterministic and self-contained.
- Re-running the database scripts recreates their tables so stale rows do not accumulate.
- Parameterized queries are used for every insert to prevent SQL injection.
- Python 3.14 with a local `.venv` virtual environment is used; dependencies are pinned in `requirements.txt`.

## Problem Statement 1: API, Data Processing, and CSV Import

Scripts:
- [`assignment_1/api_to_sqlite.py`](assignment_1/api_to_sqlite.py)
- [`assignment_1/score_visualizer.py`](assignment_1/score_visualizer.py)
- [`assignment_1/csv_to_sqlite.py`](assignment_1/csv_to_sqlite.py)

Run (from repo root):

```bash
.venv/bin/python assignment_1/api_to_sqlite.py
.venv/bin/python assignment_1/score_visualizer.py
.venv/bin/python assignment_1/csv_to_sqlite.py
```

### `api_to_sqlite.py` - captured terminal output

```text
Fetching books from: https://openlibrary.org/search.json?q=cybersecurity&limit=10
Stored 10 book records in /home/narayana/Desktop/accuknox-assignment/assignment_1/books.db

Stored book records:
ID  Title                                        Author                             Year
--------------------------------------------------------------------------------------------
1   Cybersecurity                                S. R. Westcott, Jean Riescher Wes  1900
2   Cybersecurity for Dummies                    Dummies, Steinberg, Joseph         2019
3   Cybersecurity for Beginners                  Raef Meeuwisse                     2015
4   Cybersecurity Essentials                     Charles J. Brooks, Christopher Gr  2018
5   Cybersecurity Ethics                         Mary Manjikian                     2017
6   Counterterrorism and Cybersecurity           Newton Lee                         2013
7   Cybersecurity Law                            Jeff Kosseff                       2017
8   Cybersecurity                                C. P. Gupta, K. K. Goyal           2020
9   Cybersecurity for Beginners                  Attila KOVACS                      2019
10  Cybersecurity for Dummies                    JOSEPH STEINBERG                   2020
```

### `score_visualizer.py` - captured terminal output

```text
Fetched student scores:
Student     Score
--------------------
Alice       88
Bob         72
Charlie     95
Diana       64
Ethan       79
Fiona       91
George      58
Hannah      84
Ivan        76
Julia       90

Number of students: 10
Average test score: 79.70
Chart saved to: /home/narayana/Desktop/accuknox-assignment/assignment_1/student_scores.png
```

![Student Test Scores](assignment_1/student_scores.png)

### `csv_to_sqlite.py` - captured terminal output

```text
Generated sample CSV: /home/narayana/Desktop/accuknox-assignment/assignment_1/users.csv (8 records)
Inserted 8 rows into /home/narayana/Desktop/accuknox-assignment/assignment_1/users.db

Verified rows from database:
ID  Name                Email                           Role
------------------------------------------------------------------------------
1   Alice Johnson       alice.johnson@example.com       Security Analyst
2   Bob Smith           bob.smith@example.com           DevOps Engineer
3   Charlie Lee         charlie.lee@example.com         AI Researcher
4   Diana Prince        diana.prince@example.com        SOC Lead
5   Ethan Hunt          ethan.hunt@example.com          Penetration Tester
6   Fiona Gallagher     fiona.gallagher@example.com     Data Engineer
7   George Miller       george.miller@example.com       Cloud Architect
8   Hannah Baker        hannah.baker@example.com        ML Engineer
```

### Q4 - Most Complex Python Code

Link: https://github.com/amara-narayana/iadn-intelligent-anomaly-detection-network  
One-line summary: PyTorch-based anomaly detection with imbalanced-data handling, feature engineering, and latency-aware inference.

### Q5 - Most Complex Database Code

Link: https://github.com/amara-narayana/soc-threat-detection-lab  
One-line summary: Database and log pipeline with ingestion, normalization, and querying logic for threat detection.

## Problem Statement 2: Technical Answers

Full answers: [`assignment_2/answers.md`](assignment_2/answers.md)

### Self-Rating

| Area | Rating | One-line rationale |
|------|--------|--------------------|
| LLM | A | Independently build prompt pipelines, RAG flows, and LLM API integrations with guardrails and evaluation. |
| Deep Learning | B | Can implement and train PyTorch models with guidance on architecture tuning and debugging. |
| AI | B | Solid grasp of AI system design and applied use cases, still growing on large-scale deployment. |
| ML | A | Comfortable end-to-end with data prep, feature engineering, model training, and evaluation. |

### LLM-Based Chatbot Architecture

Components: Client/UI, API Gateway & Rate Limiting, AI Security & Guardrails Layer (prompt injection filtering, PII redaction, output validation), Orchestration Engine, RAG Pipeline (embeddings + retrieval), Conversation Memory/State Store, LLM Inference Layer, Observability/Logging.

```mermaid
flowchart LR
    U[Client/UI] -->|user query| G[API Gateway & Rate Limiting]
    G --> S[AI Security & Guardrails Layer]
    S -->|sanitized query| O[Orchestration Engine]
    O --> M[Conversation Memory/State Store]
    O --> R[RAG Pipeline: embeddings + retrieval]
    R --> V[(Vector Database)]
    R -->|top-k context| O
    M -->|history| O
    O --> L[LLM Inference Layer]
    L -->|raw response| S
    S -->|validated/redacted response| O
    O --> G
    G --> U
    O --> Obs[Observability/Logging]
    S --> Obs
    L --> Obs
```

### Vector Databases

Vector databases store dense embeddings in a high-dimensional space and use ANN indexing (HNSW/IVF) with similarity metrics (cosine similarity, dot product) for fast retrieval.

Hypothetical problem: **Enterprise Security Policy & Threat Intelligence RAG Assistant for SOC analysts**, requiring filtered, low-latency, on-prem retrieval.

Selected database: **Qdrant** (rich payload filtering, HNSW, self-hosted).

| Criterion | Qdrant | Pinecone | Chroma |
|-----------|--------|----------|--------|
| Filtering | Rich payload filters combinable with vector search | Good metadata filtering, managed | Basic metadata filtering |
| Scalability | Horizontal scaling, sharding, replication | Fully managed, elastic scaling | Single-node, limited scale |
| Self-hosting / Security | Self-hosted or cloud; full data control | Cloud-only (managed) | Self-hosted only; lighter security features |
| Latency | Low latency with HNSW, local deployment | Low latency, network-bound to cloud | Low latency for small datasets, degrades at scale |

## Problem Statement 3: Project Showcase

Project link: https://github.com/amara-narayana/iadn-intelligent-anomaly-detection-network

Full details: [`assignment_3/project_showcase.md`](assignment_3/project_showcase.md)

Why it's hard:
1. Class imbalance and zero-day generalization: attack traffic is rare and novel, so the model must learn robust representations from skewed, incomplete labels.
2. Minimizing false positives in high-throughput network telemetry: every alert costs analyst time, so precision must hold at line-rate packet volumes.
3. Balancing model latency with detection accuracy: deeper models improve recall but must still meet strict per-flow inference deadlines in production.
