const state = { publications: [], evidence: [] };

const $ = (selector, root = document) => root.querySelector(selector);
const text = (value) => value === null || value === undefined || value === "" ? "미확인" : String(value);
const formatBytes = (bytes) => new Intl.NumberFormat("ko-KR").format(bytes) + " byte";
const symbol = (value) => ({"O":"✓ 확인","X":"✕ 미확인·부존재","미확인":"? 조사 전","해당 없음":"— 해당 없음"}[value] || text(value));

function td(value, className = "") {
  const cell = document.createElement("td");
  cell.textContent = text(value);
  if (className) cell.className = className;
  return cell;
}

function renderRegistry() {
  const body = $("#registry-body");
  body.replaceChildren();
  if (!state.publications.length) {
    const row = document.createElement("tr");
    const cell = td("공표목록 원문 미제공 — P 식별자 발급과 실제 O/X 판정을 보류했습니다.", "empty-cell");
    cell.colSpan = 19;
    row.append(cell);
    body.append(row);
    return;
  }
  state.publications.forEach((item) => {
    const row = document.createElement("tr");
    const idCell = document.createElement("td"); const idButton = document.createElement("button"); idButton.type="button"; idButton.className="row-link"; idButton.textContent=item.publicationId; idButton.addEventListener("click",()=>openPublication(item)); idCell.append(idButton); row.append(idCell);
    [item.itemName,item.disclosureTiming,symbol(item.firstWebCheck),symbol(item.attachmentMarked),symbol(item.attachmentFound),item.clickCount,item.depth,symbol(item.directLink),symbol(item.parentDocumentDependent),symbol(item.internalSearchRequired),symbol(item.exactQueryRequired),symbol(item.finalFileReached),item.accessibilityGrade,item.result,item.remediation,item.legalBasis || "확인 중",item.checkedAtKst,item.relatedEvidenceIds?.join(", ") || "미확인"].forEach((value) => row.append(td(value)));
    body.append(row);
  });
}

function openPublication(item) {
  $("#publication-dialog-id").textContent = item.publicationId;
  $("#publication-dialog-title").textContent = item.itemName;
  const fields = [
    ["공표목록 원문 정보",item.sourceEntry],["공표 예정 시기·주기",[item.disclosureTiming,item.disclosureCycle].filter(Boolean).join(" · ")],["1차 웹 확인 결과",symbol(item.firstWebCheck)],
    ["실제 접근경로",item.accessPath],["Click Count",item.clickCount],["Depth",item.depth],["검색·스크롤 등 추가 행동",item.additionalActions?.join(", ")],["게시물·파일 URL",item.documentUrl],
    ["[별첨] 표시",symbol(item.attachmentMarked)],["실제 파일 존재",symbol(item.attachmentFound)],["파일명·확장자·크기",[item.fileName,item.fileExtension,item.fileSize].filter((value)=>value!==null&&value!==undefined&&value!=="").join(" · ")],
    ["SHA-256",item.sha256],["최초 확인일시",item.firstCheckedAtKst],["판정·판정근거",[item.result,item.judgmentBasis].filter(Boolean).join(" — ")],["보완 필요사항",item.remediation],
    ["법적·제도적 근거",item.legalBasis || "확인 중"],["관련 증거파일",item.relatedEvidenceIds?.join(", ")],["이후 변경이력",item.changeHistory?.map((entry)=>`${entry.at}: ${entry.note}`).join(" / ")]
  ];
  const wrap=document.createElement("div"); wrap.className="dialog-body"; const dl=document.createElement("dl"); dl.className="detail-grid";
  fields.forEach(([label,value])=>{const div=document.createElement("div");const dt=document.createElement("dt");const dd=document.createElement("dd");dt.textContent=label;dd.textContent=text(value);if(label==="SHA-256")dd.className="full-hash";div.append(dt,dd);dl.append(div);});
  wrap.append(dl); $("#publication-dialog-content").replaceChildren(wrap); $("#publication-dialog").showModal();
}

function renderSummary() {
  const p = state.publications;
  const normal = p.filter((item) => item.result === "정상 공개").length;
  const indirect = p.filter((item) => ["간접 공개","형식적 공개","부분 공개"].includes(item.result)).length;
  const missing = p.filter((item) => ["미공개","확인 불가"].includes(item.result)).length;
  const firstRelease = state.evidence.filter((item) => item.firstReleaseStatus === "확인").length;
  const cards = [
    ["전체 공표항목", p.length, p.length ? "등록 기준" : "원문 미제공"],
    ["정상 공개", normal, "판정 기준"],
    ["간접·형식적 공개", indirect, "부분 공개 포함"],
    ["미공개·확인 불가", missing, "자동 법적판단 아님"],
    ["1차 공개 증거", firstRelease, firstRelease ? "확인 완료" : "모두 미확인"],
    ["해시 검증 대상", state.evidence.length, "SHA-256 등록"],
  ];
  const grid = $("#summary-cards");
  grid.replaceChildren(...cards.map(([label,value,note]) => {
    const card = document.createElement("article"); card.className = "stat-card";
    const labelEl = document.createElement("span"); labelEl.textContent = label;
    const valueEl = document.createElement("strong"); valueEl.textContent = value;
    const noteEl = document.createElement("small"); noteEl.textContent = note;
    card.append(labelEl,valueEl,noteEl); return card;
  }));
}

function openEvidence(item) {
  $("#dialog-id").textContent = item.evidenceId;
  $("#dialog-id").className = "status-badge status-hold";
  $("#dialog-title").textContent = item.originalName;
  const fields = [
    ["증거번호",item.evidenceId],["원본 문서명",item.originalName],["보존 Markdown 파일명",item.sourceMarkdownName],["문서일자",item.documentDate],
    ["문서종류",item.documentType],["작성·제출 주체",item.authorOrSubmitter],["상대방·제출기관",item.counterpartyOrRecipient],["사건번호",item.caseNumber],
    ["공개용 파일명(예약)",item.publicName],["파일 형식",item.fileFormat],["파일 크기",formatBytes(item.fileSize)],["SHA-256",item.sha256],
    ["검증시각(KST)",item.verifiedAtKst],["검증시각(UTC)",item.verifiedAtUtc],["1차 공개 여부",item.firstReleaseStatus],["원문 공개 상태",item.releaseStatus],
    ["관련 공표항목",item.relatedPublicationIds.length ? item.relatedPublicationIds.join(", ") : "미확인"],["개인정보 휴리스틱 탐지",`${item.privacyScanFindingCount}건(확정 판정 아님)`],["공개 차수",item.releaseRound],["비고",item.note]
  ];
  const wrap = document.createElement("div"); wrap.className = "dialog-body";
  const dl = document.createElement("dl"); dl.className = "detail-grid";
  fields.forEach(([label,value]) => { const div=document.createElement("div"); const dt=document.createElement("dt"); const dd=document.createElement("dd"); dt.textContent=label; dd.textContent=text(value); if(label==="SHA-256") dd.className="full-hash"; div.append(dt,dd); dl.append(div); });
  const note = document.createElement("div"); note.className = "notice legal dialog-note"; const b=document.createElement("b"); b.textContent="공개 보류"; const span=document.createElement("span"); span.textContent="원문은 자동 수정하지 않았으며 개인정보 포함 가능성에 대한 사용자 검토 전까지 공개 디렉터리에 복사하지 않았습니다."; note.append(b,span);
  wrap.append(dl,note); $("#dialog-content").replaceChildren(wrap); $("#evidence-dialog").showModal();
}

function renderEvidence() {
  const body = $("#evidence-body"); body.replaceChildren();
  state.evidence.forEach((item) => {
    const row = document.createElement("tr");
    [item.evidenceId,item.originalName,item.documentDate,item.documentType,item.authorOrSubmitter,item.counterpartyOrRecipient,item.caseNumber,item.publicName,item.fileFormat,formatBytes(item.fileSize),item.firstReleaseStatus,item.relatedPublicationIds.length ? item.relatedPublicationIds.join(", ") : "미확인"].forEach((value) => row.append(td(value)));
    const action = document.createElement("td"); const button = document.createElement("button"); button.type="button"; button.className="detail-button"; button.textContent="상세 보기"; button.addEventListener("click",()=>openEvidence(item)); action.append(button); row.append(action); body.append(row);
  });
  $("#evidence-count").textContent = state.evidence.length;
  $("#verified-count").textContent = state.evidence.length;
}

async function loadData() {
  try {
    const [publicationResponse, manifestResponse] = await Promise.all([fetch("/data/publications.json"), fetch("/data/manifest.json")]);
    if (!publicationResponse.ok || !manifestResponse.ok) throw new Error("데이터 응답 오류");
    const publications = await publicationResponse.json(); const manifest = await manifestResponse.json();
    state.publications = publications.records || []; state.evidence = manifest.entries || [];
    $("#publication-status").textContent = publications.note; $("#publication-count").textContent = `${state.publications.length}개`;
    renderRegistry(); renderEvidence(); renderSummary();
  } catch (error) {
    $("#registry-body .empty-cell").textContent = "데이터를 불러오지 못했습니다. 로컬 서버 경로를 확인해 주세요.";
    $("#evidence-body .empty-cell").textContent = "매니페스트를 불러오지 못했습니다.";
    console.error(error);
  }
}

const menuButton = $(".menu-button"); const gnb = $("#gnb");
menuButton.addEventListener("click",()=>{ const open=gnb.classList.toggle("open"); menuButton.setAttribute("aria-expanded",String(open)); });
gnb.addEventListener("click",(event)=>{ if(event.target.matches("a")){gnb.classList.remove("open");menuButton.setAttribute("aria-expanded","false");}});
$("#dialog-close").addEventListener("click",()=>$("#evidence-dialog").close());
$("#evidence-dialog").addEventListener("click",(event)=>{if(event.target===$("#evidence-dialog")) event.target.close();});
$("#publication-dialog-close").addEventListener("click",()=>$("#publication-dialog").close());
$("#publication-dialog").addEventListener("click",(event)=>{if(event.target===$("#publication-dialog")) event.target.close();});
const sections = [...document.querySelectorAll(".anchor-section")];
new IntersectionObserver((entries)=>{ const visible=entries.filter((entry)=>entry.isIntersecting).sort((a,b)=>b.intersectionRatio-a.intersectionRatio)[0]; if(!visible)return; document.querySelectorAll(".gnb a").forEach((link)=>link.classList.toggle("active",link.getAttribute("href")===`#${visible.target.id}`)); },{rootMargin:"-20% 0px -65%",threshold:[0,.2,.5]}).observe?.(sections[0]);
sections.slice(1).forEach((section)=>{ new IntersectionObserver((entries)=>{if(entries[0].isIntersecting){document.querySelectorAll(".gnb a").forEach((link)=>link.classList.toggle("active",link.getAttribute("href")===`#${section.id}`));}},{rootMargin:"-20% 0px -65%",threshold:.1}).observe(section); });
loadData();
