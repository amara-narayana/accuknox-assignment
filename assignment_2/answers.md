# Problem Statement 2 - Technical Answers

## 1. Self-Rating (LLM, Deep Learning, AI, ML)

Scale: `A` = can code independently, `B` = can code under supervision, `C` = little or no understanding.

| Area | Rating | Practical Evidence | Scope of the Rating |
|------|--------|--------------------|---------------------|
| LLM | A | Built RAG pipelines, LLM security testing workflows, and guardrail pipelines (input/output validation, PII redaction, prompt-injection filtering). | Can code production RAG and LLM security pipelines independently; does **not** include pre-training foundation models from scratch. |
| ML | A | Implemented PyTorch anomaly detection and scikit-learn pipelines (feature engineering, training, evaluation). | Can build and ship applied ML systems independently; does not imply novel algorithm research. |
| Deep Learning | B | Implemented supervised architectures and applied training workflows under guidance. | Can code models with supervision on architecture tuning and debugging. |
| AI | B | Delivered applied AI workflows and system designs with growing large-scale deployment experience. | Comfortable designing applied AI systems; still growing on production-scale operations. |

## 2. LLM-Based Chatbot Architecture

### Flow A - Offline Document Ingestion Pipeline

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

Components:
- **Data Connectors**: Pull from wikis, ticketing systems, code repos, and threat-intel feeds.
- **Document Parsing & Sanitization**: Extract text and remove hidden markup, scripts, and PII before storage.
- **Chunking Strategy**: Semantic or recursive chunking with overlap and metadata tagging for traceable retrieval.
- **Embedding Generation**: Convert chunks to dense vectors with a chosen embedding model.
- **Vector + Metadata Indexing**: Store vectors with payload metadata (source, tenant, date, sensitivity) for filtered retrieval.

### Flow B - Online Query & Generation Pipeline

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

Components:
- **Client**: User-facing interface for queries and rendered answers with citations.
- **API Gateway & Rate Limiting**: Auth, TLS, validation, quotas, and per-user rate limits.
- **Input Guardrails**: Prompt-injection detection, PII redaction, and input policy checks.
- **Orchestration Engine**: Coordinates retrieval, tool calls, retries, and prompt assembly.
- **Hybrid Retrieval & Reranking**: Dense vector search plus keyword search, then rerank for precision.
- **Context Assembly**: Build the final prompt from retrieved chunks and conversation history.
- **LLM Inference**: Generate the response with controlled parameters.
- **Citation Validation & Output Guardrails**: Verify claims map to retrieved chunk IDs; block hallucinated sources and data leakage.
- **Observability & Audit Logging**: Traces, latency, token usage, guardrail hits, and audit trails.

Additional pipeline controls:
- **Pre-Retrieval Authorization (RBAC/ABAC):** Extract the caller's `user_id`, `role`, and `tenant_id` from a verified JWT at the API Gateway/Orchestrator and inject them as mandatory Qdrant payload filters *before* vector search runs—ensuring unauthorized documents never enter the LLM context window.
- **Citation Validation:** Tag every retrieved chunk with a unique `chunk_id` in the prompt context, instruct the LLM to cite `[chunk_id]` inline, and run a deterministic post-generation verifier that confirms every cited ID exists in the retrieved candidate set (blocking or flagging fabricated citations before the response reaches the user).

### AI Security Focus: Direct vs. Indirect Prompt Injection

- **Direct prompt injection** happens when a user types malicious instructions in the prompt (for example, "ignore previous instructions").
- **Indirect prompt injection** happens when malicious instructions are embedded inside retrieved content such as documents, tickets, or logs. The model treats retrieved text as trusted context and may follow the hidden instructions.
- Mitigations:
  - Strict system/data delimiter isolation so retrieved content is clearly marked as untrusted data.
  - Document-level trust and RBAC filtering before retrieval, so users only retrieve content they are allowed to see.
  - Output policy validation to block unsafe actions, data leakage, and hallucinated sources.
  - Least-privilege tool execution so the model cannot take high-impact actions without checks.

## 3. Vector Databases

### Hypothetical problem

**Enterprise SOC & Security Policy RAG Assistant** for SOC analysts. Analysts ask natural-language questions and the system retrieves relevant chunks from runbooks, advisories, and threat-intel feeds, then answers with citations. Requirements: strong metadata filtering by tenant/severity/date, low latency, on-prem deployment for data sovereignty, and hybrid search for exact CVE IDs, IPs, and error codes.

### Selected database: Qdrant

Qdrant is selected for its rich payload filtering, HNSW-based low-latency search, and straightforward self-hosted deployment. It fits workloads that need filtered, interactive, on-prem retrieval.

### Comparison: Qdrant vs. pgvector vs. Pinecone

| Criterion | Qdrant | pgvector | Pinecone |
|-----------|--------|----------|----------|
| Metadata filtering | Rich payload filters combinable with vector search; pre-filtering can reduce candidate sets and affect recall/latency trade-offs | SQL-level filtering on the same table; flexible but shares resources with transactional queries | Good metadata filtering in a managed service; filtering happens within managed indexes |
| Access control & tenant isolation | Payload-based tenant partitioning and RBAC-style filtering before retrieval | Row-level security and tenant columns in Postgres | Namespace-based isolation; managed access controls |
| Persistence & backup | Snapshots, WAL, and replication for durability | Postgres backups, WAL, and replication; strong operational maturity | Managed backups and replication; less direct control |
| Hybrid search | Dense vector search plus sparse/BM25-style keyword search for exact CVE IDs, IPs, and error codes | Can combine vector search with full-text search in Postgres | Managed hybrid search features depending on plan |
| Deployment & operational complexity | Self-hosted container or cluster; separate stateful service to operate | Reuses an existing Postgres stack; lowest added operational surface | Fully managed SaaS; lowest ops but vendor dependency |
| Cost & scalability trade-offs | Open-source; cost scales with infra and tuning effort | Cost-effective for smaller or existing Postgres stacks; vertical scaling limits | Pay-as-you-go managed scale; higher cost at large sustained volume |

### Limitations & Trade-Offs of Qdrant

- HNSW indexes can use significant memory at scale; quantization tuning is often needed to control footprint.
- Operating a separate stateful cluster adds operational burden (upgrades, backups, monitoring).
- `pgvector` is often the better choice for smaller teams already running Postgres, where simplicity and transactional consistency matter most.
- `Pinecone` is often the better choice when a team wants zero-ops managed scale and can accept cloud dependency and cost.

Comparisons above are workload-dependent; no option is universally faster or most scalable.

## References

- OWASP Foundation. *OWASP Top 10 for Large Language Model Applications* (LLM01: Prompt Injection). https://owasp.org/www-project-top-10-for-large-language-model-applications/
- Lewis, P., et al. *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* NeurIPS 2020.
- Malkov, Y. A., and Yashunin, D. A. *Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs.* IEEE TPAMI 2020.
- Qdrant. Official architecture documentation. https://qdrant.tech/documentation/
- pgvector. Official documentation. https://github.com/pgvector/pgvector
- Pinecone. Official architecture documentation. https://docs.pinecone.io/
