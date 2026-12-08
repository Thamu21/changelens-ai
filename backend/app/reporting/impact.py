def readable(report):
    """Plain text export: document strings are never interpreted as HTML/code."""
    lines=['ChangeLens AI impact analysis',report.executive_summary,
           f'Compared versions: {report.old_version_id} -> {report.new_version_id}',
           f'Total changes: {report.total_changes}; meaningful: {report.meaningful_changes}; cosmetic: {report.cosmetic_changes}',
           f'Severity distribution: {report.severity_distribution}',f'Processing seconds: {report.processing_seconds:.3f}',
           f'Model: {report.model_information.get("name")}; digest: {report.model_information.get("digest", "not used")}',
           'Severity is advisory. Human review required.','']
    for finding in report.findings:
        lines.extend([f'{finding.classification} / {finding.severity}',f'Change: {finding.change_id}',
            f'Candidate document/version: {finding.candidate_document_id or "none"} / {finding.candidate_version_id or "none"}',
            f'Document: {finding.affected_document_title or "Not established"}',finding.explanation,finding.recommended_action])
        for ev in finding.evidence:
            lines.extend([f'Source: {ev.document_id}, version {ev.version_id}, chunk {ev.chunk_id}, passage {ev.passage_id}, offsets {ev.start}:{ev.end}',ev.excerpt])
        lines.extend(finding.limitations); lines.append('')
    lines.extend(['Limitations',*report.limitations])
    return '\n'.join(lines)
