# Portfolio and interview notes

## Resume bullets

- Built a Windows-local document impact analysis application with React, FastAPI, SQLite, Chroma, CPU embeddings and Ollama; implemented PDF/DOCX/TXT ingestion, version comparison, semantic search and JSON/TXT reports.
- Designed evidence-grounded hybrid classification with exact stored-source citation checks, workspace/version isolation, prompt-injection screening and RAM/model-size guards; kept a baseline rollback route.
- Created reproducible synthetic evaluation and deployment regression workflows. The selected route reached 0.737689 agent-label and 0.689458 AI-assisted R1 impact macro-F1 on 30 development cases, below the original 0.75 goal; documented failures rather than claiming production accuracy.

## Interview questions

**Why use retrieval?** A changed clause may affect another document. Chroma retrieves candidate passages so classification can examine bounded source text. Retrieval cannot prove there are no other affected documents.

**Why combine rules and an LLM?** Explicit relationships such as changed values can be checked deterministically; ambiguous relationships need local model reasoning. Both routes must pass applicability and citation validation.

**What does an exact citation prove?** The quoted bytes correspond to a stored authorized source passage. It does not prove that the passage entails the conclusion, which is why separate evidence checks and human review matter.

**What was the hardest quality failure?** The small Llama model often abstained on answerable development cases. Staging evidence, classification and explanation improved development macro-F1, but the 0.75 target was still missed.

**Why cap an analysis at eight meaningful changes?** Each change can trigger retrieval and local inference. The cap bounds memory, context and run time on a 16 GB laptop; larger documents need separate comparisons or a future approved batching design.

**How is local deployment safe?** FastAPI binds to localhost, startup checks RAM/disk/Ollama, shutdown verifies managed process identity, and backup/restore validate checksums and refuse overwrite. This is a portfolio prototype, not an enterprise security certification.

**How would you validate further?** Obtain independent qualified human labels and a fresh sealed held-out set, freeze configuration before scoring, and measure four-class macro-F1, citation relevance, unsupported positives and latency. That review is deferred, not complete.
