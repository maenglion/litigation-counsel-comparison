# evidence/ — 원문 보존 디렉터리

기관별 규정 원문(raw)과 텍스트 추출본(extracted), 접근 메타데이터를 보존하는 곳.

## 현재 상태: 원문 0건

본 세션의 egress 정책(GitHub 전용)으로 전 대상 사이트가 CONNECT 403 정책거부되어
**원문을 단 한 건도 확보하지 못했다.** 따라서:

- 각 기관 `raw/{코드}.access.metadata.json` 에 **접근 시도 기록**을 남겼다
  (source_url, http_status=403, 결과=접근불가). 실제 문서 metadata.json 의 자리표.
- 각 기관 `extracted/{코드}.README.txt` 는 추출본 없음을 명시(원문 미확보).
- 각 기관 `clauses.md` 는 3개 핵심질문 조문 발췌 템플릿(원문 확보 후 채움).
- `MANIFEST_SHA256.txt` 에는 원문 해시 대신, 생성한 로그/템플릿 파일의 SHA-256만
  기록(무결성 추적용). 원문 확보 시 raw 파일 해시를 추가한다.

## 원문 확보 시 채우는 규격 (지시문 기준)

```
evidence/{기관코드}/
  raw/
    {문서명}.pdf|hwp|html
    {문서명}.metadata.json   ← source_url, fetched_at_kst, http_status,
                                content_type, content_length (최소)
  extracted/
    {문서명}.txt              ← 텍스트 추출본
  clauses.md                  ← 3개 핵심질문 조문 원문 발췌
MANIFEST_SHA256.txt           ← 각 raw 파일 SHA-256
```

각 파일 SHA-256 을 `MANIFEST_SHA256.txt` 에 `<sha256>  <상대경로>` 형식으로 기록.

## 기관 코드
KODIT 신용보증기금 · KIBO 기술보증기금 · KAMCO 한국자산관리공사 ·
KDIC 예금보험공사 · HF 한국주택금융공사 · KOREG 지역신용보증재단중앙회 ·
NHIS 국민건강보험공단 · COMWEL 근로복지공단 · ACRC 국민권익위원회(참고)
