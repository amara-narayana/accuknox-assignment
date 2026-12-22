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
- Running the scripts regenerates `books.db` and `users.db` locally; these database files are intentionally not tracked in git.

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

Note: `assignment_1/score_visualizer.py` uses a local mock API endpoint instead of an external public API, and `books.db`/`users.db` are regenerated locally on each run.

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

| Area | Rating | Practical Evidence | Scope of the Rating |
|------|--------|--------------------|---------------------|
| LLM | A | Built RAG pipelines, LLM security testing workflows, and guardrail pipelines (input/output validation, PII redaction, prompt-injection filtering). | Can code production RAG and LLM security pipelines independently; does not include pre-training foundation models from scratch. |
| ML | A | Implemented PyTorch anomaly detection and scikit-learn pipelines (feature engineering, training, evaluation). | Can build and ship applied ML systems independently; does not imply novel algorithm research. |
| Deep Learning | B | Implemented supervised architectures and applied training workflows under guidance. | Can code models with supervision on architecture tuning and debugging. |
| AI | B | Delivered applied AI workflows and system designs with growing large-scale deployment experience. | Comfortable designing applied AI systems; still growing on production-scale operations. |

### LLM-Based Chatbot Architecture

#### Flow A - Offline Document Ingestion Pipeline

```mermaid
flowchart LR
    D[Data Connectors] --> P[Document Parsing & Sanitization]
    P --> C[Chunking Strategy]
    C --> E[Embedding Generation]
    E --> I[Vector + Metadata Indexing]
    P -->|strip hidden markup/scripts, PII redaction| P
    C -->|semantic/recursive chunking, overlap, metadata tags| C
    I --> V[(Vector Database)]
```

#### Flow B - Online Query & Generation Pipeline

```mermaid
flowchart LR
    U[Client] --> G[API Gateway & Rate Limiting]
    G --> IG[Input Guardrails]
    IG --> O[Orchestration Engine]
    O --> HR[Hybrid Retrieval & Reranking]
    HR --> V[(Vector Database)]
    HR --> CA[Context Assembly]
    CA --> L[LLM Inference]
    L --> CG[Citation Validation & Output Guardrails]
    CG --> G
    G --> U
    O --> Obs[Observability & Audit Logging]
    CG --> Obs
```

Additional pipeline controls:
- **Pre-Retrieval Authorization (RBAC/ABAC):** Extract the caller's `user_id`, `role`, and `tenant_id` from a verified JWT at the API Gateway/Orchestrator and inject them as mandatory Qdrant payload filters *before* vector search runs—ensuring unauthorized documents never enter the LLM context window.
- **Citation Validation:** Tag every retrieved chunk with a unique `chunk_id` in the prompt context, instruct the LLM to cite `[chunk_id]` inline, and run a deterministic post-generation verifier that confirms every cited ID exists in the retrieved candidate set (blocking or flagging fabricated citations before the response reaches the user).

#### AI Security Focus: Direct vs. Indirect Prompt Injection

- Direct prompt injection comes from the user prompt.
- Indirect prompt injection comes from retrieved content such as documents, tickets, or logs.
- Mitigations: strict system/data delimiter isolation, document-level trust/RBAC filtering before retrieval, output policy validation, and least-privilege tool execution.

### Vector Databases

Vector databases store dense embeddings in a high-dimensional space and use ANN indexing (HNSW/IVF) with similarity metrics (cosine similarity, dot product) for fast retrieval.

Hypothetical problem: **Enterprise Security Policy & Threat Intelligence RAG Assistant for SOC analysts**, requiring filtered, low-latency, on-prem retrieval.

Selected database: **Qdrant** (rich payload filtering, HNSW, self-hosted).

| Criterion | Qdrant | pgvector | Pinecone |
|-----------|--------|----------|----------|
| Metadata filtering | Rich payload filters combinable with vector search; pre-filtering can reduce candidate sets and affect recall/latency trade-offs | SQL-level filtering on the same table; flexible but shares resources with transactional queries | Good metadata filtering in a managed service; filtering happens within managed indexes |
| Access control & tenant isolation | Payload-based tenant partitioning and RBAC-style filtering before retrieval | Row-level security and tenant columns in Postgres | Namespace-based isolation; managed access controls |
| Persistence & backup | Snapshots, WAL, and replication for durability | Postgres backups, WAL, and replication; strong operational maturity | Managed backups and replication; less direct control |
| Hybrid search | Dense vector search plus sparse/BM25-style keyword search for exact CVE IDs, IPs, and error codes | Can combine vector search with full-text search in Postgres | Managed hybrid search features depending on plan |
| Deployment & operational complexity | Self-hosted container or cluster; separate stateful service to operate | Reuses an existing Postgres stack; lowest added operational surface | Fully managed SaaS; lowest ops but vendor dependency |
| Cost & scalability trade-offs | Open-source; cost scales with infra and tuning effort | Cost-effective for smaller or existing Postgres stacks; vertical scaling limits | Pay-as-you-go managed scale; higher cost at large sustained volume |

**Limitations & Trade-Offs of Qdrant:** HNSW indexes can use significant memory at scale (quantization tuning often needed); operating a separate stateful cluster adds operational burden; pgvector is often better for smaller teams already running Postgres; Pinecone is often better for zero-ops managed scale. Comparisons are workload-dependent; no option is universally faster or most scalable.

## Problem Statement 3: Project Showcase

Project link: https://github.com/amara-narayana/iadn-intelligent-anomaly-detection-network

Full details: [`assignment_3/project_showcase.md`](assignment_3/project_showcase.md)

Why it's hard:
1. Class imbalance and zero-day generalization: attack traffic is rare and novel, so the model must learn robust representations from skewed, incomplete labels.
2. Minimizing false positives in high-throughput network telemetry: every alert costs analyst time, so precision must hold at line-rate packet volumes.
3. Balancing model latency with detection accuracy: deeper models improve recall but must still meet strict per-flow inference deadlines in production.

## References

- OWASP Foundation. *OWASP Top 10 for Large Language Model Applications* (LLM01: Prompt Injection). https://owasp.org/www-project-top-10-for-large-language-model-applications/
- Lewis, P., et al. *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* NeurIPS 2020.
- Malkov, Y. A., and Yashunin, D. A. *Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs.* IEEE TPAMI 2020.
- Qdrant. Official architecture documentation. https://qdrant.tech/documentation/
- pgvector. Official documentation. https://github.com/pgvector/pgvector
- Pinecone. Official architecture documentation. https://docs.pinecone.io/
