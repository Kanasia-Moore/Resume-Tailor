from validate_resume import ROOT, read_json
from tailor_resume import analyze_job, contextual_score, resolve_evidence


LIBRARY_PATH = ROOT / "data" / "resume_strengths.json"
DEFAULT_SELECTION = ROOT / "data" / "resume_preview.json"
MINIMUM_STRENGTHS = 3


def default_strength_ids() -> list[str]:
    return read_json(DEFAULT_SELECTION)["strengths"]


def select_strengths(master: dict, strength_ids: list[str], job_description: str = "") -> list[dict]:
    """Select verified strengths in display order, optionally ranked for a job."""
    catalog = {}
    for strength_id, strength in read_json(LIBRARY_PATH).items():
        evidence = [resolve_evidence(master, source) for source in strength["sources"]]
        if evidence and all(evidence):
            catalog[strength_id] = {
                **strength,
                "id": strength_id,
                "skill": strength["title"],
                "terms": [strength["title"], *strength["terms"]],
                "evidence": evidence,
            }

    if len(strength_ids) < MINIMUM_STRENGTHS or len(set(strength_ids)) != len(strength_ids):
        raise ValueError("Select at least three distinct strength IDs.")
    missing = [strength_id for strength_id in strength_ids if strength_id not in catalog]
    if missing:
        raise ValueError(f"Unknown strength IDs or missing master evidence: {', '.join(missing)}")

    if job_description.strip():
        # Stable ties favor the configured strengths before other library entries.
        candidates = [catalog[strength_id] for strength_id in dict.fromkeys([*strength_ids, *catalog])]
        analysis = analyze_job(job_description, candidates)
        ranked = sorted(
            candidates,
            key=lambda strength: contextual_score(strength["title"], analysis, [strength]),
            reverse=True,
        )
        return ranked[:len(strength_ids)]
    return [catalog[strength_id] for strength_id in strength_ids]
