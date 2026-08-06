$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Push-Location -LiteralPath $ProjectRoot
try {
    $SourceCount = @(Get-ChildItem -LiteralPath .\project_sources -Filter *.md -File -ErrorAction SilentlyContinue).Count
    if ($SourceCount -eq 16) {
        python .\tools\build.py
        if ($LASTEXITCODE -ne 0) { throw "데이터 생성에 실패했습니다." }
        python .\tools\verify_manifest.py
        if ($LASTEXITCODE -ne 0) { throw "매니페스트 검증에 실패했습니다." }
    }
    else {
        Write-Warning "공개 저장소에는 원문 Markdown이 포함되지 않아 사전 생성된 화면만 실행합니다."
    }
    Write-Host "로컬 사이트: http://127.0.0.1:4174/"
    python -m http.server 4174 --bind 127.0.0.1 --directory .\public
}
finally {
    Pop-Location
}
