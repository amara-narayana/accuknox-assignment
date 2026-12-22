# Problem Statement 2 - Technical Answers

## 1. Self-Rating (LLM, Deep Learning, AI, ML)

Scale: `A` = can code independently, `B` = can code under supervision, `C` = little or no understanding.

| Area | Rating | One-line rationale |
|------|--------|--------------------|
| LLM | A | Independently build prompt pipelines, RAG flows, and LLM API integrations with guardrails and evaluation. |
| Deep Learning | B | Can implement and train PyTorch models with guidance on architecture tuning and debugging. |
| AI | B | Solid grasp of AI system design and applied use cases, still growing on large-scale deployment. |
| ML | A | Comfortable end-to-end with data prep, feature engineering, model training, and evaluation. |

## 2. LLM-Based Chatbot Architecture

### High-level components

- **Client/UI**: Web or mobile front-end that captures user input, renders streaming responses, and shows citations or tool results.
- **API Gateway & Rate Limiting**: Single entry point handling auth, TLS termination, request validation, quotas, and per-user rate limits to prevent abuse.
- **AI Security & Guardrails Layer**: Prompt-injection detection, jailbreak filtering, PII redaction on inputs/outputs, toxicity checks, and output validation against an allow-listed schema.
- **Orchestration Engine**: Coordinates the request lifecycle, decides when to call tools, manages retries, and assembles the final prompt sent to the LLM.
- **RAG Pipeline (embeddings + retrieval)**: Chunks and embeds documents, stores vectors, and retrieves the top-k most relevant passages for the current query.
- **Conversation Memory/State Store**: Persists multi-turn context, user preferences, and session metadata (short-term window + long-term store).
- **LLM Inference Layer**: Hosted or self-hosted model serving that generates the response, with temperature/top-p controls and token limits.
- **Observability/Logging**: Traces, latency metrics, token usage, guardrail hit rates, and audit logs for security review and debugging.

### End-to-end request/response flow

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

## 3. Vector Databases

### How they work

A vector database stores **dense embeddings**: fixed-length arrays of floats produced by an embedding model, where each dimension captures a latent semantic feature. These vectors live in a **high-dimensional vector space**, and semantic similarity between two items becomes geometric proximity. Because exact nearest-neighbor search is too slow at scale, vector databases use **ANN (Approximate Nearest Neighbor) indexing** such as **HNSW** (graph-based, fast recall) or **IVF** (inverted file, clusters vectors into buckets). Retrieval compares a query vector to stored vectors using **similarity metrics** like **cosine similarity** (angle between vectors, ignores magnitude) or **dot product** (magnitude-aware, common with normalized embeddings).

### Hypothetical problem

**Enterprise Security Policy & Threat Intelligence RAG Assistant for SOC analysts.** Analysts ask natural-language questions ("What is our containment procedure for ransomware on a domain controller?") and the system retrieves relevant chunks from internal runbooks, vendor advisories, and threat-intel feeds, then answers with citations. Requirements: strong metadata filtering by tenant/severity/date, low latency for interactive use, and on-prem deployment for data sovereignty.

### Selected database: Qdrant

Qdrant offers rich payload filtering, high-performance HNSW search, and easy self-hosting via Docker, which fits the SOC use case of filtered, low-latency, on-prem retrieval.

| Criterion | Qdrant | Pinecone | Chroma |
|-----------|--------|----------|--------|
| Filtering | Rich payload filters combinable with vector search | Good metadata filtering, managed | Basic metadata filtering |
| Scalability | Horizontal scaling, sharding, replication | Fully managed, elastic scaling | Single-node, limited scale |
| Self-hosting / Security | Self-hosted or cloud; full data control | Cloud-only (managed) | Self-hosted only; lighter security features |
| Latency | Low latency with HNSW, local deployment | Low latency, network-bound to cloud | Low latency for small datasets, degrades at scale |
