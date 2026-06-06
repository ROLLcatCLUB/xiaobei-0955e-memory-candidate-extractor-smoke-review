from __future__ import annotations

import argparse
import json
import py_compile
import sys
import zipfile
from pathlib import Path


STAGE_ID = "0955E_MEMORY_CANDIDATE_EXTRACTOR_SMOKE"
OK = "ALL_0955E_MEMORY_CANDIDATE_EXTRACTOR_SMOKE_CHECKS_OK"
NEXT_STAGE = "0955F_MEMORY_CANDIDATE_EXTRACTOR_SEAL"
ZIP_PATH = "docs/audit_packages/memory_candidate_extractor_smoke_0955E.zip"

REQUIRED_FILES = [
    "docs/audit/memory_candidate_extractor_smoke_0955E_report.md",
    "docs/audit/memory_candidate_extractor_smoke_0955E_result.json",
    "docs/audit/memory_candidate_extractor_smoke_0955E_checklist.json",
    "docs/audit_packages/memory_candidate_extractor_smoke_0955E_manifest.json",
    "scripts/validate_memory_candidate_extractor_smoke_0955E.py",
]

LEGAL_OUTPUT = "outputs/memory_line_0955D/legal_memory_patch_candidates_0955D.json"
INVALID_OUTPUT = "outputs/memory_line_0955D/invalid_forbidden_field_rejection_0955D.json"

MUST_BE_FALSE = [
    "active_memory_created",
    "approved_context_preview_created",
    "memory_store_written",
    "memory_store_connected",
    "memory_read",
    "memory_write",
    "retrieval_enabled",
    "generation_context_injection",
    "provider_context_injection",
    "provider_called",
    "frontend_modified",
    "backend_modified",
    "runtime_modified",
    "endpoint_created",
    "server_deploy",
    "feishu_read",
    "feishu_writeback",
    "student_data_read",
    "env_secret_read",
    "database_write",
    "formal_scoring",
    "formal_export",
    "automatic_learning_loop",
    "fix_0954H",
]


def fail(message: str) -> None:
    raise AssertionError(message)


def read_text(root: Path, path: str) -> str:
    file_path = root / path
    if not file_path.is_file():
        fail(f"missing file: {path}")
    return file_path.read_text(encoding="utf-8")


def read_json(root: Path, path: str) -> dict:
    try:
        value = json.loads(read_text(root, path))
    except json.JSONDecodeError as exc:
        fail(f"invalid json: {path}: {exc}")
    if not isinstance(value, dict):
        fail(f"json must be object: {path}")
    return value


def clean_zip_name(name: str) -> bool:
    if "\\" in name:
        return False
    if name.startswith("/") or name.startswith("../") or "/../" in name or name == "..":
        return False
    if ":" in name:
        return False
    return True


def validate_required_files(root: Path) -> None:
    for path in REQUIRED_FILES:
        if not (root / path).is_file():
            fail(f"required file missing: {path}")
    py_compile.compile(str(root / "scripts/validate_memory_candidate_extractor_smoke_0955E.py"), doraise=True)


def validate_0955d_outputs(root: Path) -> None:
    legal = read_json(root, LEGAL_OUTPUT)
    invalid = read_json(root, INVALID_OUTPUT)
    if legal.get("legal_candidates_generated") != 3:
        fail("legal_candidates_generated must be 3")
    for key in ["active_memory_created", "approved_context_preview_created", "memory_store_written", "retrieval_enabled", "provider_context_injection"]:
        if legal.get(key) is not False:
            fail(f"legal output {key} must be false")
    statuses = []
    candidate_statuses = []
    for candidate in legal.get("candidates") or []:
        statuses.append(candidate.get("teacher_review_status"))
        candidate_statuses.append(candidate.get("candidate_status"))
        if candidate.get("teacher_review_status") != "pending_review":
            fail("legal candidate must be pending_review")
        if candidate.get("candidate_status") != "draft_candidate":
            fail("legal candidate must be draft_candidate")
    rejection = invalid.get("rejection") or {}
    statuses.append(rejection.get("teacher_review_status"))
    candidate_statuses.append(rejection.get("candidate_status"))
    if invalid.get("invalid_fixture_rejected") != 1 or invalid.get("forbidden_scan_pass") is not True:
        fail("invalid rejection count or scan mismatch")
    if rejection.get("teacher_review_status") != "rejected":
        fail("invalid rejection must be rejected")
    if rejection.get("candidate_status") != "blocked_by_forbidden_scan":
        fail("invalid rejection must be blocked_by_forbidden_scan")
    detected = set(rejection.get("detected_registry_ids") or [])
    for required in ["student_name", "feishu_token", "provider_raw_prompt"]:
        if required not in detected:
            fail(f"invalid rejection missing detected id: {required}")
    for key in ["active_memory_created", "memory_store_written", "retrieval_enabled", "provider_context_injection"]:
        if rejection.get(key) is not False:
            fail(f"rejection {key} must be false")


def validate_result(root: Path) -> None:
    result = read_json(root, "docs/audit/memory_candidate_extractor_smoke_0955E_result.json")
    if result.get("stage_id") != STAGE_ID:
        fail("result stage mismatch")
    if result.get("previous_apply_status") != "PASS":
        fail("previous_apply_status must be PASS")
    if result.get("final_status") != "PASS":
        fail("final_status must be PASS")
    if result.get("recommended_next_stage") != NEXT_STAGE:
        fail("next stage mismatch")
    if result.get("next_stage_requires_explicit_decision") is not False:
        fail("next_stage_requires_explicit_decision must be false")
    if result.get("legal_candidates_generated") != 3:
        fail("result legal count mismatch")
    if result.get("invalid_fixture_rejected") != 1:
        fail("result invalid count mismatch")
    if result.get("forbidden_scan_pass") is not True:
        fail("forbidden_scan_pass must be true")
    caveat = result.get("reproducibility_caveat") or {}
    expected = {
        "extractor_input_dependency_on_0955C_fixtures": True,
        "standalone_0955D_review_package_extractor_rerun": False,
        "composite_rerun_with_0955C_fixtures": True,
        "validator_checks_outputs_but_does_not_reexecute_extractor": True,
    }
    for key, value in expected.items():
        if caveat.get(key) is not value:
            fail(f"caveat mismatch: {key}")
    flags = result.get("boundary_flags") or {}
    for key in MUST_BE_FALSE:
        if flags.get(key) is not False:
            fail(f"boundary flag must be false: {key}")


def validate_checklist(root: Path) -> None:
    checklist = read_json(root, "docs/audit/memory_candidate_extractor_smoke_0955E_checklist.json")
    items = checklist.get("checklist")
    if not isinstance(items, list) or not items:
        fail("checklist missing")
    for item in items:
        if item.get("pass") is not True:
            fail(f"checklist item failed: {item.get('id')}")
    required_ids = {
        "previous_apply_status",
        "legal_candidates_generated",
        "invalid_fixture_rejected",
        "forbidden_scan_pass",
        "standalone_0955D_review_package_extractor_rerun",
        "composite_rerun_with_0955C_fixtures",
        "validator_checks_outputs_but_does_not_reexecute_extractor",
    }
    seen = {item.get("id") for item in items}
    missing = required_ids - seen
    if missing:
        fail(f"checklist missing ids: {sorted(missing)}")


def validate_report(root: Path) -> None:
    text = read_text(root, "docs/audit/memory_candidate_extractor_smoke_0955E_report.md")
    for term in [
        STAGE_ID,
        "final_status=PASS",
        f"recommended_next_stage={NEXT_STAGE}",
        "0955D output smoke PASS",
        "composite extractor rerun PASS",
        "extractor_input_dependency_on_0955C_fixtures=true",
        "standalone_0955D_review_package_extractor_rerun=false",
        "composite_rerun_with_0955C_fixtures=true",
        "validator_checks_outputs_but_does_not_reexecute_extractor=true",
        "active_memory_created=false",
        "provider_context_injection=false",
        "fix_0954H=false",
        OK,
    ]:
        if term not in text:
            fail(f"report missing term: {term}")


def validate_manifest_and_zip(root: Path) -> None:
    manifest = read_json(root, "docs/audit_packages/memory_candidate_extractor_smoke_0955E_manifest.json")
    if manifest.get("stage_id") != STAGE_ID:
        fail("manifest stage mismatch")
    if manifest.get("final_status") != "PASS":
        fail("manifest final_status mismatch")
    if manifest.get("zip_path") != ZIP_PATH:
        fail("manifest zip_path mismatch")
    if manifest.get("zip_entry_count") != 5:
        fail("ZIP_ENTRY_COUNT must be 5")
    entries = manifest.get("zip_entries")
    if entries != REQUIRED_FILES:
        fail("manifest zip_entries mismatch")
    if manifest.get("manifest_minus_zip") != [] or manifest.get("zip_minus_manifest") != []:
        fail("manifest/zip diffs must be empty")
    for entry in entries:
        if not clean_zip_name(entry):
            fail(f"unclean manifest path: {entry}")
        if any(entry.startswith(prefix) for prefix in ["frontend/", "backend/", "provider/", "memory/", "server/"]):
            fail(f"forbidden path in package: {entry}")
    zip_file = root / ZIP_PATH
    if not zip_file.is_file():
        fail(f"zip missing: {ZIP_PATH}")
    with zipfile.ZipFile(zip_file, "r") as handle:
        names = sorted(handle.namelist())
    if any(name.endswith("/") for name in names):
        fail("zip must not contain directory entries")
    for name in names:
        if not clean_zip_name(name):
            fail(f"unclean zip entry: {name}")
    if names != sorted(entries):
        fail(f"manifest_minus_zip={sorted(set(entries) - set(names))}; zip_minus_manifest={sorted(set(names) - set(entries))}")


def validate(root: Path) -> None:
    validate_required_files(root)
    validate_0955d_outputs(root)
    validate_result(root)
    validate_checklist(root)
    validate_report(root)
    validate_manifest_and_zip(root)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate 0955E memory candidate extractor smoke.")
    parser.add_argument("--root", default=".", help="Repository or isolated review tree root.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    validate(Path(args.root).resolve())
    print(OK)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
