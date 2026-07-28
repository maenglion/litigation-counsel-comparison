# -*- coding: utf-8 -*-
"""
공공기관 소송위임변호사 제도 비교조사 — 산출물 생성 스크립트
환경 제약: 본 세션의 아웃바운드 egress 정책은 GitHub 전용. 모든 한국
기관/법령 사이트(law.go.kr, kodit.co.kr, nhis.or.kr, alio.go.kr,
moleg.go.kr, kibo.or.kr, hf.go.kr, kamco.or.kr, acrc.go.kr 등)는
프록시 CONNECT 403(정책 거부)으로 차단되어 원문 수집 불가.
따라서 규정 원문·조문은 단 한 건도 확보하지 못했으며, 모든 분석 항목은
'미확인 (규정 미확보)'로 기록한다. WebSearch(스니펫)만 가용하여 후보
규정명·출처 URL 로드맵만 확보했다.
"""
import csv, json, hashlib, os
from pathlib import Path

BASE = Path("/home/user/2e-studio/litigation-counsel-comparison")
EVID = BASE / "evidence"
FETCHED = "2026-07-28 (KST 2026-07-29 01:27)"
BLOCK = "접근불가 (프록시 egress 정책: 대상 호스트 CONNECT 403 정책거부, recentRelayFailures 로그 확인)"

# 미확인 사유(전 항목 공통): 규정 원문 미확보 → 추정 금지 규칙에 따라 미확인
U = "미확인 (규정 미확보)"

# 기관 데이터: 확인된 것만 기입. 후보 규정명/URL은 WebSearch 결과 기반이며
# 원문 미열람이므로 '후보(미검증)'으로만 표기.
INSTITUTIONS = [
    {
        "code": "KODIT", "name": "신용보증기금", "group": "1군 — 보증·채권회수",
        "priority": 1,
        "reg_candidate": "「소송위임변호사 선임 및 활용기준」 (지시문 기준 문서명, 미검증)",
        "domain": "kodit.co.kr",
        "urls": [
            ("사규공개 게시판", "https://www.kodit.co.kr/kodit/na/ntt/selectNttList.do?mi=2811&bbsId=46&aditCol1=270"),
            ("사규 제·개정 예고", "https://www.kodit.co.kr/kodit/na/ntt/selectNttList.do?mi=2812&bbsId=322"),
            ("사전정보공표 시스템", "https://www.kodit.co.kr/kodit/cm/cntnts/cntntsView.do?mi=2806&cntntsId=11378"),
        ],
        "note": "지시문상 기준점(신보). 사규공개 게시판 존재 확인(검색). 원문 미열람.",
    },
    {
        "code": "KIBO", "name": "기술보증기금", "group": "1군 — 보증·채권회수",
        "priority": 2,
        "reg_candidate": "「소송사무처리규정」/「법률자문 및 소송위임 운영기준」류 (후보, 미검증)",
        "domain": "kibo.or.kr",
        "urls": [
            ("정보공개>서식 자료실", "https://www.kibo.or.kr/dbranch/fomt/fomt01/fomt0107.do"),
            ("기술보증기금 규정/공지 목록", "https://www.kibo.or.kr/COMN0301/listView.do"),
        ],
        "note": "신보와 가장 유사 구조로 지목된 기관. 사규 목록 페이지 미확인, 원문 미열람.",
    },
    {
        "code": "NHIS", "name": "국민건강보험공단", "group": "2군 — 구상금 소송 다량",
        "priority": 3,
        "reg_candidate": "「법률고문 및 소송수행변호사 선정·운영에 관한 규정」류 (후보, 미검증)",
        "domain": "nhis.or.kr",
        "urls": [
            ("소송/법률고문 현황 게시판", "https://www.nhis.or.kr/nhis/together/wbhaec03700m01.do"),
            ("개인정보 처리 안내(정적)", "https://www.nhis.or.kr/static/html/wbdg/b/wbdgb0601.html"),
        ],
        "note": "구상금 소송 물량 최대. 소송/법률고문 현황 게시판 존재 확인(검색). 규정 원문 미열람.",
    },
    {
        "code": "KAMCO", "name": "한국자산관리공사", "group": "1군 — 보증·채권회수",
        "priority": 4,
        "reg_candidate": "「소송사무처리규정」류 (후보, 미검증)",
        "domain": "kamco.or.kr",
        "urls": [
            ("캠코 메인(정보공개 진입)", "https://www.kamco.or.kr/main.do"),
        ],
        "note": "검색상 노출된 '소송사무처리규정'은 국세청 훈령으로 확인되어 캠코 것과 무관. 캠코 사규 URL 미확인.",
    },
    {
        "code": "KDIC", "name": "예금보험공사", "group": "1군 — 보증·채권회수",
        "priority": 5,
        "reg_candidate": "미확인 (문서명 후보 미확보)",
        "domain": "kdic.or.kr",
        "urls": [
            ("공식 사이트(추정, 미검증)", "https://www.kdic.or.kr/"),
        ],
        "note": "검색에서 KDIC 고유 소송위임/변호사 선임 규정 미노출. 정보공개청구 후보.",
    },
    {
        "code": "HF", "name": "한국주택금융공사", "group": "1군 — 보증·채권회수",
        "priority": 6,
        "reg_candidate": "「법무사 사건위임 및 보수지급기준」(변호사 아닌 법무사 대상, 관련 규정) 외 소송위임 규정 후보(미검증)",
        "domain": "hf.go.kr",
        "urls": [
            ("자문변호사 현황", "https://www.hf.go.kr/ko/sub05/sub05_08_04.do"),
            ("법무정보(법무사 사건위임 및 보수지급기준 사전예고)", "https://hf.go.kr/ko/sub05/sub05_08_03.do?mode=view&articleNo=13696"),
            ("정보공개청구", "https://www.hf.go.kr/ko/sub06/sub06_02_01.do"),
        ],
        "note": "법무정보/자문변호사현황 페이지 확인(검색). 변호사 소송위임 규정 원문 미열람. '법무사' 규정은 대상 상이.",
    },
    {
        "code": "KOREG", "name": "지역신용보증재단중앙회", "group": "1군 — 보증·채권회수",
        "priority": 7,
        "reg_candidate": "미확인 (문서명 후보 미확보)",
        "domain": "koreg.or.kr",
        "urls": [
            ("공식 사이트(추정, 미검증)", "https://www.koreg.or.kr/"),
            ("지역신용보증재단법(참고 법령)", "https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=112392"),
        ],
        "note": "중앙회 고유 소송위임/변호사 선임 사규 검색 미노출. 개별 지역재단과 규정 상이 가능. 정보공개청구 후보.",
    },
    {
        "code": "COMWEL", "name": "근로복지공단", "group": "2군 — 구상금 소송 다량",
        "priority": 8,
        "reg_candidate": "미확인 (문서명 후보 미확보)",
        "domain": "kcomwel.or.kr",
        "urls": [
            ("공식 사이트(추정, 미검증)", "https://www.kcomwel.or.kr/"),
        ],
        "note": "구상금 소송 다량 기관. 고유 소송수행 변호사 선임 규정 검색 미노출. 정보공개청구 후보.",
    },
    # 참고
    {
        "code": "ACRC", "name": "국민권익위원회(참고)", "group": "참고 — 준수기준",
        "priority": 99,
        "reg_candidate": "「소송수행 변호사 선정·운영의 투명성 제고를 위한 준수 기준」 (지시문 기준 문서명, 미검증)",
        "domain": "acrc.go.kr",
        "urls": [
            ("보도자료 '공공기관 소송수행 변호사 선정 투명해진다'", "https://www.acrc.go.kr/board.es?mid=a10402010000&bid=4A&act=view&list_no=6557&nPage=448"),
        ],
        "note": "제도 원천 권고기준. 보도자료 존재 확인(검색). 기준 원문 PDF/본문 미열람.",
    },
]

# 분석 컬럼(원문 미확보 → 전부 U). 조항 원문 인용은 미확보 명시.
COLUMNS = [
    "기관명", "근거규정명", "규정 확보 여부", "출처 URL", "수집일시",
    "지원 단위", "전담변호사 지정 인원 상한", "결격사유 판단 기준",
    "보안서약·개인정보 서약 유무", "서약 징구 대상 범위",
    "재위탁·제3자 제공 절차 규정", "평가항목에 개인정보 항목 포함",
    "제재 단위", "전담자 교체 후 재지원 허용 여부", "재진입 제한 기간",
    "해당 조항 원문 인용", "비고",
]

def row_for(inst):
    url_join = " | ".join(f"{label}: {u}" for label, u in inst["urls"])
    return {
        "기관명": inst["name"],
        "근거규정명": inst["reg_candidate"],
        "규정 확보 여부": "미확보",
        "출처 URL": url_join,
        "수집일시": FETCHED,
        "지원 단위": U,
        "전담변호사 지정 인원 상한": U,
        "결격사유 판단 기준": U,
        "보안서약·개인정보 서약 유무": U,
        "서약 징구 대상 범위": U,
        "재위탁·제3자 제공 절차 규정": U,
        "평가항목에 개인정보 항목 포함": U,
        "제재 단위": U,
        "전담자 교체 후 재지원 허용 여부": U,
        "재진입 제한 기간": U,
        "해당 조항 원문 인용": "미확보 (규정 원문 접근불가 — 인용 불가)",
        "비고": f"[{BLOCK}] {inst['note']}",
    }

# ---- 디렉터리 트리 ----
for inst in INSTITUTIONS:
    (EVID / inst["code"] / "raw").mkdir(parents=True, exist_ok=True)
    (EVID / inst["code"] / "extracted").mkdir(parents=True, exist_ok=True)
    # 추출본 자리표: 원문 미확보이므로 텍스트 없음 (extracted/ 디렉터리 유지)
    (EVID / inst["code"] / "extracted" / f"{inst['code']}.README.txt").write_text(
        f"{inst['name']} — 추출 텍스트 없음.\n원문(raw) 미확보(접근불가)로 텍스트 추출본 생성 불가.\n"
        f"원문 확보 시 여기에 {{문서명}}.txt 를 저장한다.\n", encoding="utf-8")

    # 접근 시도 로그 — 실제 문서 metadata.json 의 자리표. 규격상 raw/ 에 위치.
    access = {
        "institution": inst["name"],
        "code": inst["code"],
        "collector": "Claude Code (원격 실행 환경)",
        "fetched_at_kst": FETCHED,
        "network_policy": "GitHub 전용 egress. 비-GitHub 호스트 CONNECT 403 정책거부.",
        "attempts": [
            {
                "source_url": u,
                "label": label,
                "method": "WebFetch / curl (HTTPS via egress proxy)",
                "http_status": "403 (proxy CONNECT rejected — policy denial)",
                "content_type": None,
                "content_length": None,
                "result": "접근불가 — 원문 미수집",
            } for label, u in inst["urls"]
        ],
        "note": inst["note"],
        "sha256": None,
    }
    (EVID / inst["code"] / "raw" / f"{inst['code']}.access.metadata.json").write_text(
        json.dumps(access, ensure_ascii=False, indent=2), encoding="utf-8")

    # clauses.md (조항 발췌 — 미확보 템플릿)
    clauses = f"""# {inst['name']} — 핵심 3개 질문 관련 조문 발췌

> **상태: 규정 원문 미확보 (접근불가).** 아래 3개 질문에 해당하는 조문을
> 원문 그대로 옮겨야 하나, 본 세션 egress 정책으로 대상 사이트
> ({inst['domain']} 등)에 접근할 수 없어 원문을 확보하지 못했다.
> 규칙에 따라 **추정으로 채우지 않고 전부 미확인으로 둔다.**
> 아래 후보 출처에서 원문을 확보한 뒤 조문 번호와 문언을 그대로 채울 것.

## 후보 근거규정
- {inst['reg_candidate']}

## 후보 출처 URL (WebSearch 기반, 원문 미열람)
""" + "".join(f"- {label}: {u}\n" for label, u in inst["urls"]) + f"""
---

## Q1. 보안서약·개인정보 보호 의무를 **누구에게** 부과하는가
> (전담변호사 개인 / 소속 구성원 전원)

- **해당 조문:** 미확보 (원문 접근불가)
- **원문 인용:** _확보 후 조문 번호 + 원문 그대로 기입_

## Q2. 위반·결격 시 제재가 **누구에게** 미치는가
> (개인 / 법무법인)

- **해당 조문:** 미확보 (원문 접근불가)
- **원문 인용:** _확보 후 조문 번호 + 원문 그대로 기입_

## Q3. 제재받은 자의 **다른 명의 재진입**을 제한하는 규정이 있는가

- **해당 조문:** 미확보 (원문 접근불가)
- **원문 인용:** _확보 후 조문 번호 + 원문 그대로 기입_

---
_수집 시도일시: {FETCHED} · 접근결과: {BLOCK}_
"""
    (EVID / inst["code"] / "clauses.md").write_text(clauses, encoding="utf-8")

# ---- MANIFEST_SHA256.txt ----
manifest_lines = [
    "# MANIFEST_SHA256.txt",
    "# 원문(raw) 파일 SHA-256 목록.",
    f"# 생성: {FETCHED}",
    "# 상태: 확보된 원문 0건 — egress 정책으로 전 대상 사이트 접근불가(CONNECT 403).",
    "# 원문을 확보하면 각 파일의 SHA-256을 아래에 기록할 것.",
    "#",
    "# <sha256>  <상대경로>",
    "",
]
# 실제 존재하는 생성 파일(access log, clauses, gitkeep)의 해시는 기록하여 무결성 추적
for inst in INSTITUTIONS:
    for rel in [
        f"{inst['code']}/raw/{inst['code']}.access.metadata.json",
        f"{inst['code']}/clauses.md",
        f"{inst['code']}/extracted/{inst['code']}.README.txt",
    ]:
        p = EVID / rel
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        manifest_lines.append(f"{h}  {rel}")
(EVID / "MANIFEST_SHA256.txt").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

# ---- CSV ----
BASE.mkdir(parents=True, exist_ok=True)
csv_path = BASE / "comparison.csv"
with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLUMNS)
    w.writeheader()
    for inst in sorted(INSTITUTIONS, key=lambda x: x["priority"]):
        w.writerow(row_for(inst))

# ---- XLSX ----
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "비교표"
hdr_fill = PatternFill("solid", fgColor="1F4E78")
hdr_font = Font(color="FFFFFF", bold=True, size=10)
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")
un_fill = PatternFill("solid", fgColor="FCE4D6")  # 미확인 강조(연주황)

ws.append(COLUMNS)
for c in range(1, len(COLUMNS) + 1):
    cell = ws.cell(row=1, column=c)
    cell.fill = hdr_fill; cell.font = hdr_font
    cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    cell.border = border

for inst in sorted(INSTITUTIONS, key=lambda x: x["priority"]):
    r = row_for(inst)
    ws.append([r[c] for c in COLUMNS])
    ridx = ws.max_row
    for cidx, col in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=ridx, column=cidx)
        cell.alignment = wrap; cell.border = border; cell.font = Font(size=9)
        if col not in ("기관명", "근거규정명", "규정 확보 여부", "출처 URL", "수집일시", "해당 조항 원문 인용", "비고") \
           and str(r[col]).startswith("미확인"):
            cell.fill = un_fill

widths = {
    "기관명": 16, "근거규정명": 34, "규정 확보 여부": 12, "출처 URL": 46,
    "수집일시": 22, "지원 단위": 14, "전담변호사 지정 인원 상한": 16,
    "결격사유 판단 기준": 14, "보안서약·개인정보 서약 유무": 16, "서약 징구 대상 범위": 16,
    "재위탁·제3자 제공 절차 규정": 16, "평가항목에 개인정보 항목 포함": 16,
    "제재 단위": 12, "전담자 교체 후 재지원 허용 여부": 16, "재진입 제한 기간": 14,
    "해당 조항 원문 인용": 30, "비고": 60,
}
for cidx, col in enumerate(COLUMNS, start=1):
    ws.column_dimensions[openpyxl.utils.get_column_letter(cidx)].width = widths.get(col, 16)
ws.freeze_panes = "A2"
ws.row_dimensions[1].height = 42

# 범례 시트
ws2 = wb.create_sheet("범례·수집상태")
legend = [
    ["항목", "설명"],
    ["수집 환경", "Claude Code 원격 실행 환경 (GitHub 전용 egress 정책)"],
    ["수집일시", FETCHED],
    ["접근 결과", "law.go.kr·kodit·nhis·alio·moleg·kibo·hf·kamco·acrc 등 전 대상 호스트 CONNECT 403 정책거부"],
    ["'미확인 (규정 미확보)'", "규정 원문을 열지 못해 확인 불가. 추정 금지 규칙에 따라 공란 대신 미확인 기입."],
    ["'무'와의 구분", "'무'는 '규정 전문 확보했으나 조항 없음'. 본 조사엔 전문 확보분이 0건이므로 '무'는 사용하지 않음."],
    ["'미확보'", "규정 확보 여부 = 원문 자체를 못 얻음."],
    ["후보 규정명/URL", "WebSearch 스니펫 기반 후보. 원문 미열람 → 미검증."],
    ["다음 단계", "① 한국 IP/브라우저 세션 재실행 또는 ② 각 기관 정보공개청구(open.go.kr)"],
]
for row in legend:
    ws2.append(row)
ws2.column_dimensions["A"].width = 24
ws2.column_dimensions["B"].width = 90
for c in range(1, 3):
    cell = ws2.cell(row=1, column=c); cell.fill = hdr_fill; cell.font = hdr_font
for r in range(1, ws2.max_row + 1):
    ws2.cell(row=r, column=2).alignment = wrap
wb.save(BASE / "comparison.xlsx")

print("생성 완료")
print("CSV:", csv_path)
print("XLSX:", BASE / "comparison.xlsx")
print("기관 수:", len(INSTITUTIONS))
