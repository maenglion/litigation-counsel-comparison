# Let's Check SINBO

> 공개 저장소 사본: 개인정보 포함 가능성이 있는 원문 Markdown 16개와 상세 탐지 JSON은 포함하지 않는다. 화면·매니페스트·요약 보고서·검증 코드는 공개하지만, 원문은 사용자 검토 전까지 별도 보존한다.

신용보증기금 사전정보공표 문서의 공개 여부를 검증하기 위한 1차 정적 사이트다. 다음 세 기록을 섞지 않는다.

1. 신용보증기금이 사전정보공표 대상으로 예고한 항목(`P-000`)
2. 실제 웹에서 확인되는 공개자료
3. 별도로 확보하여 보존한 증거파일(`E-000`)

## 1차본의 확인 상태

- 기준일: 2026-08-06
- 보존 증거: Markdown 16개, `E-001`~`E-016`
- 공표항목: 원문 미제공으로 등록 0개, P 식별자 발급 보류
- 원문 공개: 개인정보 휴리스틱 검사 결과의 사용자 검토 전까지 보류
- 외부 배포: 하지 않음
- 법적·제도적 근거: 확인되지 않은 곳은 `확인 중`

P 항목과 E 증거의 연결은 직접 확인된 근거가 생긴 뒤에만 `relatedPublicationIds`에 기록한다. 현재 연결값은 모두 비어 있으며 화면에서는 `미확인`으로 표시한다.

## 폴더 구조

```text
letscheck-sinbo/
├─ config/evidence_catalog.json    고정 E 식별자와 원문 대응
├─ data/publications.json          P 항목 데이터(현재 0개)
├─ project_sources/README.txt      원문 비공개 사유(원문 Markdown은 미포함)
├─ public/                         로컬 정적 사이트(원문 미포함)
│  ├─ data/                        화면용 매니페스트·P 데이터
│  ├─ index.html
│  ├─ app.js
│  └─ styles.css
├─ reports/                        개인정보 포함 가능성 휴리스틱 결과
├─ schemas/                        P/E 데이터 구조
├─ tools/build.py                  매니페스트·보고서 생성
├─ tools/verify_manifest.py        크기·해시·식별자 검증
├─ manifest.json
└─ manifest.md
```

공개 저장소에는 `project_sources` 원문 Markdown을 커밋하지 않았다. 공개용 파일명 `E-001.md` 등은 예약값일 뿐 파일을 만들거나 원문을 복사하지 않았다. `tools/build.py`와 `tools/verify_manifest.py`의 완전한 재실행은 원문을 보유한 신뢰된 로컬 작업본에서만 가능하다.

## 실행

PowerShell에서 프로젝트 폴더로 이동한 뒤 다음 한 줄을 실행한다.

```powershell
.\run_local.ps1
```

공개 저장소 사본에서는 사전 생성된 화면을 `http://127.0.0.1:4174/`에서 연다. 원문 16개가 있는 신뢰된 로컬 작업본에서는 매니페스트와 보고서를 다시 생성하고 해시를 검증한 뒤 서버를 연다. Python 3.10 이상만 필요하며 외부 패키지는 사용하지 않는다.

개별 실행은 다음과 같다.

```powershell
python .\tools\build.py
python .\tools\verify_manifest.py
python -m http.server 4174 --bind 127.0.0.1 --directory .\public
```

## SHA-256 원칙

- 각 해시는 `project_sources` 원문의 최종 바이트 전체를 대상으로 한다.
- 원문 본문에는 해시를 삽입하지 않는다.
- 수정 또는 교체 후 `tools/build.py`를 실행해 `manifest.json`과 `manifest.md`를 다시 만든다.
- `tools/verify_manifest.py`는 파일 누락, 추가 파일, 크기 불일치, 해시 불일치, E 번호 순서 이상, 공개 매니페스트 불일치를 발견하면 종료코드 1로 실패한다.
- `verifiedAtKst`와 `verifiedAtUtc`를 함께 보존한다.

## 개인정보 포함 가능성 검사

정규식과 문맥 표지어로 주민등록번호, 계좌번호, 주소, 전화번호, 이메일, 서명·도장 표지, 기타 고유식별번호 포함 가능성을 검사한다. 결과는 `reports/personal_data_scan.json`과 `.md`에 기록한다.

이 검사는 확정 판정이 아니며 오탐과 누락이 가능하다. 원문을 자동 삭제·마스킹·수정하지 않는다. 실제 공개 여부와 마스킹 범위는 사용자가 원문과 검사 보고서를 검토한 뒤 결정해야 한다.

## 판정 표현

- `확인된 사실`: 원문 또는 웹 응답에서 직접 확인
- `사이트 내부 평가`: 통일한 Click Count·Depth·접근성 등급 기준 적용
- `보완 필요사항`: 파일 누락, 제목 불일치, 직접 링크 필요 등
- `법적 검토 필요`: 위반을 자동 확정하지 않음
- `법적 근거 확인됨`: 확인 가능한 근거만 기재

접근성 A~F는 법정 기준이 아니라 사이트 내부 비교용 계측기준이다.
