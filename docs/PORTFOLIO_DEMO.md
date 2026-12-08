# Synthetic portfolio demonstration

Use only the included synthetic documents. Start Ollama, then run `./scripts/start_changelens.ps1` in ordinary PowerShell from the project root. Confirm `http://127.0.0.1:8000/` loads and Settings shows the available `llama3.2:3b` model. At least 3 GiB RAM must be available for analysis; 4 GiB is preferable.

1. Upload `sample_documents/employee_faq.txt` as a related document and index its active version if the UI asks.
2. Upload `sample_documents/leave_policy_v1.txt` as a new policy document. Open its details page and upload `sample_documents/leave_policy_v2.txt` as **a new version of the same document**.
3. Search for the leave-request advance notice. Inspect the source document, version and quoted passage. Retrieval is a candidate search, not a guarantee that all related passages were found.
4. Compare the two policy versions. Confirm the old/new source text and the meaningful change. Keep the comparison under the eight-meaningful-change cap.
5. Run impact analysis with local Ollama. Wait for completion and inspect each finding's classification, advisory severity, cited source passage, recommendation and limitations. If evidence is insufficient, show the abstention as an intentional safety outcome. Do not promise a particular AI classification.
6. Open the report and export JSON and TXT. Check that the JSON `model_information` records `portfolio_candidate` and `llama3.2:3b`; confirm any cited quotation exists in the stored related document.
7. Stop with `./scripts/stop_changelens.ps1`. Restart to demonstrate persistence; do not delete the demo workspace unless the owner chooses to.

## Screenshot checklist

- Dashboard and local model status, with private paths hidden.
- Document library showing only synthetic files.
- Policy version history and side-by-side comparison.
- Semantic search result with source metadata.
- Completed impact report, advisory label and exact citation.
- JSON/TXT export, with no personal file path or secret shown.
- Narrow/mobile layout if relevant to the portfolio.

Capture screenshots from the actual app; do not use mock results. In the project root, run `New-Item -ItemType Directory -Force docs\screenshots | Out-Null`. At each UI step above, press **Windows+Shift+S**, select only the application area, open the Snipping Tool notification, and use **Save As** under `docs\screenshots` with names `01-dashboard.png`, `02-library.png`, `03-comparison.png`, `04-search.png`, `05-impact.png`, `06-report.png` and `07-mobile.png`. Inspect every image before staging it: hide browser profile, desktop notifications, personal paths, document names other than the synthetic examples and any secret. Do not capture the local Ollama prompt or private evaluation artifacts. The 30-case development macro-F1 of 0.737689 (agent-authored) / 0.689458 (AI-assisted R1) missed the original 0.75 target; independent human and fresh held-out review are deferred.
