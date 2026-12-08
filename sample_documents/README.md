# Synthetic development documents

These files are fictional, contain no company data and are safe for local demonstrations. They are not held-out evaluation examples.

Upload leave_policy_v1.txt, then leave_policy_v2.txt as a version using the first document ID. Upload employee_faq.txt separately and index its extracted version. Compare the two policy versions through POST /documents/{id}/compare, then submit the comparison ID to POST /analyses. Inspect actual citations and limitations; do not assume these documents guarantee a particular model result.

The API has one local workspace. A selectable demo workspace is deferred to the frontend phase; this directory is not tenant isolation. The automated scripts/verify_impact.py creates a separate synthetic workspace and tests an exact obsolete handbook requirement, an unrelated candidate and an instruction attack. Its measured results and limitations are documented in docs/PHASE_5.md. Model/download setup is already complete in the current environment.
