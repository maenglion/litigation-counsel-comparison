from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "project_sources"
CATALOG = ROOT / "config" / "evidence_catalog.json"
PUBLICATIONS = ROOT / "data" / "publications.json"
REPORTS = ROOT / "reports"
PUBLIC_DATA = ROOT / "public" / "data"
KST = timezone(timedelta(hours=9))


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract_original_name(text: str, fallback: str) -> str:
    match = re.search(r"^-\s*원본\s*파일명:\s*`([^`]+)`", text, flags=re.MULTILINE)
    return match.group(1).strip() if match else fallback


def extract_case_number(text: str) -> str:
    compact = re.sub(r"\s+", "", text)
    match = re.search(r"(?:사건(?:번호)?[:：]?)?(20\d{2}(?:가합|가단|가소|나|다)\d{3,})", compact)
    return match.group(1) if match else "미확인"


def masked(value: str) -> str:
    if "@" in value:
        local, domain = value.split("@", 1)
        return (local[:1] + "***@" + domain) if local else "***@" + domain
    digits = [index for index, char in enumerate(value) if char.isdigit()]
    keep = set(digits[-2:]) if len(digits) > 2 else set()
    return "".join(char if not char.isdigit() or index in keep else "*" for index, char in enumerate(value))


PATTERNS = {
    "주민등록번호 추정": re.compile(r"(?<!\d)\d{6}\s*[-–]?\s*[1-4]\d{6}(?!\d)"),
    "전화번호 추정": re.compile(r"(?<!\d)(?:0\d{1,2})[- .)]?\s*\d{3,4}[- .]?\s*\d{4}(?!\d)"),
    "이메일": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "계좌번호 추정": re.compile(r"(?<!\d)(?:\d[ -]?){10,16}(?!\d)"),
    "기타 고유식별번호 추정": re.compile(r"(?<!\d)(?:\d{6}-\d{7}|\d{3}-\d{2}-\d{5}|\d{6}-\d{7})(?!\d)"),
}
KEYWORDS = {
    "주소 추정": ("주소", "소재지", "거주지", "도로명"),
    "서명·날인 표지": ("서명", "날인", "인감", "직인", "도장"),
}
ALL_SCAN_CATEGORIES = [*PATTERNS.keys(), *KEYWORDS.keys()]


def scan_text(text: str) -> tuple[list[dict], Counter]:
    findings: list[dict] = []
    counts: Counter = Counter()
    for line_no, line in enumerate(text.splitlines(), start=1):
        for category, pattern in PATTERNS.items():
            for match in pattern.finditer(line):
                value = match.group(0)
                findings.append({"category": category, "line": line_no, "maskedMatch": masked(value)})
                counts[category] += 1
        for category, words in KEYWORDS.items():
            if any(word in line for word in words):
                excerpt = line.strip()[:80]
                findings.append({"category": category, "line": line_no, "maskedMatch": masked(excerpt)})
                counts[category] += 1
    return findings, counts


def main() -> None:
    catalog = read_json(CATALOG)
    publications = read_json(PUBLICATIONS)
    now_kst = datetime.now(KST).replace(microsecond=0)
    now_utc = now_kst.astimezone(timezone.utc)
    catalog_names = {item["sourceMarkdownName"] for item in catalog["items"]}
    actual_names = {path.name for path in SOURCES.glob("*.md")}
    if catalog_names != actual_names:
        missing = sorted(catalog_names - actual_names)
        extra = sorted(actual_names - catalog_names)
        raise SystemExit(f"원문 목록 불일치: missing={missing}, extra={extra}")

    entries = []
    scan_documents = []
    total_counts: Counter = Counter()
    for item in catalog["items"]:
        path = SOURCES / item["sourceMarkdownName"]
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        findings, counts = scan_text(text)
        total_counts.update(counts)
        entry = {
            **item,
            "originalName": extract_original_name(text, item["sourceMarkdownName"]),
            "caseNumber": extract_case_number(text),
            "publicName": f'{item["evidenceId"]}.md',
            "fileFormat": "Markdown",
            "fileSize": len(raw),
            "sha256": sha256(raw),
            "verifiedAt": now_kst.isoformat(),
            "verifiedAtKst": now_kst.isoformat(),
            "verifiedAtUtc": now_utc.isoformat().replace("+00:00", "Z"),
            "releaseRound": 1,
            "relatedPublicationIds": [],
            "firstReleaseStatus": "미확인",
            "releaseStatus": "원문 공개 보류",
            "privacyScanFindingCount": len(findings),
            "note": "공표항목 원문과의 대응관계 및 최초 공개 여부는 미확인"
        }
        entries.append(entry)
        scan_documents.append({
            "evidenceId": item["evidenceId"],
            "sourceMarkdownName": item["sourceMarkdownName"],
            "findingCount": len(findings),
            "categoryCounts": {category: counts.get(category, 0) for category in ALL_SCAN_CATEGORIES},
            "findings": findings,
        })

    manifest = {
        "manifestVersion": 1,
        "site": "Let's Check SINBO",
        "generatedAtKst": now_kst.isoformat(),
        "generatedAtUtc": now_utc.isoformat().replace("+00:00", "Z"),
        "hashAlgorithm": "SHA-256",
        "hashScope": "project_sources에 보존된 각 Markdown 파일의 최종 바이트 전체",
        "releaseRound": 1,
        "sourceCount": len(entries),
        "sourcePublicationStatus": publications["sourceStatus"],
        "selectionNote": catalog["selectionNote"],
        "entries": entries,
    }
    write_json(ROOT / "manifest.json", manifest)
    write_json(PUBLIC_DATA / "manifest.json", manifest)
    write_json(PUBLIC_DATA / "publications.json", publications)

    scan_report = {
        "reportVersion": 1,
        "generatedAtKst": now_kst.isoformat(),
        "scope": "project_sources의 Markdown 16개",
        "method": "정규식 및 문맥 표지어 기반 휴리스틱 검사",
        "limitation": "탐지 결과는 개인정보 해당 여부의 확정 판정이 아니며 오탐·누락이 가능하다. 원문은 자동 수정·마스킹·삭제하지 않았다.",
        "totalFindingCount": sum(total_counts.values()),
        "categoryCounts": {category: total_counts.get(category, 0) for category in ALL_SCAN_CATEGORIES},
        "documents": scan_documents,
    }
    write_json(REPORTS / "personal_data_scan.json", scan_report)

    manifest_lines = [
        "# 증거 매니페스트",
        "",
        f"- 생성시각(KST): {manifest['generatedAtKst']}",
        f"- 생성시각(UTC): {manifest['generatedAtUtc']}",
        f"- 해시 알고리즘: {manifest['hashAlgorithm']}",
        f"- 해시 범위: {manifest['hashScope']}",
        f"- 등록 원문: {manifest['sourceCount']}개",
        "- 원문 공개 상태: 공개 보류(개인정보 휴리스틱 검사 결과 검토 전)",
        "",
        "| 증거 ID | 원문 파일 | 문서일자 | 크기(byte) | SHA-256 |",
        "|---|---|---:|---:|---|",
    ]
    for entry in entries:
        manifest_lines.append(f"| {entry['evidenceId']} | {entry['sourceMarkdownName']} | {entry['documentDate']} | {entry['fileSize']} | `{entry['sha256']}` |")
    (ROOT / "manifest.md").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8", newline="\n")

    scan_lines = [
        "# 개인정보 포함 가능성 휴리스틱 검사",
        "",
        f"- 생성시각(KST): {scan_report['generatedAtKst']}",
        f"- 범위: {scan_report['scope']}",
        f"- 탐지 합계: {scan_report['totalFindingCount']}건",
        "- 주의: 탐지 결과는 확정 판정이 아니며 오탐·누락이 가능하다.",
        "- 처리: 원문은 자동 수정·마스킹·삭제하지 않았고 공개 디렉터리에도 복사하지 않았다.",
        "",
        "## 범주별 탐지 수",
        "",
    ]
    for category, count in scan_report["categoryCounts"].items():
        scan_lines.append(f"- {category}: {count}건")
    scan_lines.extend(["", "## 파일별 결과", "", "| 증거 ID | 파일 | 탐지 수 |", "|---|---|---:|"])
    for doc in scan_documents:
        scan_lines.append(f"| {doc['evidenceId']} | {doc['sourceMarkdownName']} | {doc['findingCount']} |")
    (REPORTS / "personal_data_scan.md").write_text("\n".join(scan_lines) + "\n", encoding="utf-8", newline="\n")
    print(f"생성 완료: 증거 {len(entries)}개, 휴리스틱 탐지 {scan_report['totalFindingCount']}건")


if __name__ == "__main__":
    main()
