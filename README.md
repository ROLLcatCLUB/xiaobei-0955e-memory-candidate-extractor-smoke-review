# Xiaobei 0955E Memory Candidate Extractor Smoke Review Area

This repository contains review materials for `0955E_MEMORY_CANDIDATE_EXTRACTOR_SMOKE`.

Final status: `PASS`.

Recommended next stage: `0955F_MEMORY_CANDIDATE_EXTRACTOR_SEAL`.

This is a review area only. It is not the full source repository.

## Review Files

- `docs/audit/memory_candidate_extractor_smoke_0955E_report.md`
- `docs/audit/memory_candidate_extractor_smoke_0955E_result.json`
- `docs/audit/memory_candidate_extractor_smoke_0955E_checklist.json`
- `docs/audit_packages/memory_candidate_extractor_smoke_0955E_manifest.json`
- `docs/audit_packages/memory_candidate_extractor_smoke_0955E.zip`
- `scripts/validate_memory_candidate_extractor_smoke_0955E.py`

The two 0955D output files are included in this review area so the smoke validator can verify output safety without re-running the extractor.

## Validator

```powershell
python scripts/validate_memory_candidate_extractor_smoke_0955E.py
python scripts/validate_memory_candidate_extractor_smoke_0955E.py --root .
```

Expected stdout:

```text
ALL_0955E_MEMORY_CANDIDATE_EXTRACTOR_SMOKE_CHECKS_OK
```
