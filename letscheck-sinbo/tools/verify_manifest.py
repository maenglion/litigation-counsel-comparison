from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifest.json"
SOURCES = ROOT / "project_sources"


def main() -> int:
    errors: list[str] = []
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = manifest.get("entries", [])
    ids = [entry.get("evidenceId") for entry in entries]
    expected_ids = [f"E-{number:03d}" for number in range(1, len(entries) + 1)]
    if ids != expected_ids:
        errors.append(f"E 식별자 순서 불일치: {ids}")
    names = [entry.get("sourceMarkdownName") for entry in entries]
    actual_names = sorted(path.name for path in SOURCES.glob("*.md"))
    if sorted(names) != actual_names:
        errors.append("매니페스트와 project_sources 파일 목록이 다름")
    for entry in entries:
        evidence_id = entry.get("evidenceId", "미상")
        path = SOURCES / entry.get("sourceMarkdownName", "")
        if not path.is_file():
            errors.append(f"{evidence_id}: 파일 없음")
            continue
        raw = path.read_bytes()
        actual_hash = hashlib.sha256(raw).hexdigest()
        if len(raw) != entry.get("fileSize"):
            errors.append(f"{evidence_id}: 파일 크기 불일치")
        if actual_hash != entry.get("sha256"):
            errors.append(f"{evidence_id}: SHA-256 불일치")
        if entry.get("publicName") != f"{evidence_id}.md":
            errors.append(f"{evidence_id}: 공개 파일명 규칙 불일치")
        if not re.fullmatch(r"[0-9a-f]{64}", entry.get("sha256", "")):
            errors.append(f"{evidence_id}: SHA-256 형식 오류")
    public_manifest = ROOT / "public" / "data" / "manifest.json"
    if public_manifest.read_bytes() != MANIFEST.read_bytes():
        errors.append("루트와 공개 데이터 매니페스트가 다름")
    if errors:
        print("검증 실패")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"검증 성공: {len(entries)}개 파일의 크기·SHA-256·식별자·공개 데이터 일치")
    return 0


if __name__ == "__main__":
    sys.exit(main())
