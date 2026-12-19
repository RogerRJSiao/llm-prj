<#
.SYNOPSIS
  從零建立 test\langchain_basic 的執行環境（Windows），並以 gemini\ch2-2_app_gemini.py 驗證。

.DESCRIPTION
  1. 以 winget 安裝 Git、Python 3.12、Antigravity IDE
  2. 安裝 Poetry
  3. 下載兩個 repo：
       https://github.com/roapple10/python_langchain_gemini_azure.git -> D:\lin\python_langchain_gemini_azure
       https://github.com/RogerRJSiao/llm-prj.git                   -> D:\rjsiao\llm-prj
     並設定 llm-prj 的 local git 作者（README_docs_convention.md 第 2 節）
  4. 建立 test\.env（GOOGLE_API_KEY、GEMINI_MODEL_ID）
  5. poetry install（test\langchain_basic）
  6. 在 Antigravity IDE 安裝 Claude Code for VS Code 擴充套件（anthropic.claude-code）
  7. 執行 2-2 測試

  已安裝的軟體、已存在的資料夾與 .env 一律略過，不重裝、不覆蓋。
  某一步失敗時會繼續做其他步驟，依賴它的步驟標為「未執行」。
  最後印出 checklist，並存成腳本同資料夾的 setup_langchain_basic_result.md（不含 API Key）。

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\setup_langchain_basic.ps1
  powershell -ExecutionPolicy Bypass -File .\setup_langchain_basic.ps1 -SkipTest
#>
param(
    [string]$LinRoot    = "D:\lin",
    [string]$RjsiaoRoot = "D:\rjsiao",
    [string]$DefaultModel = "gemini-2.5-flash",
    [string]$GitUserName  = "RogerRJSiao",
    [string]$GitUserEmail = "144500396+RogerRJSiao@users.noreply.github.com",
    [switch]$SkipTest
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

$AntigravityCli = Join-Path $env:LOCALAPPDATA "Programs\Antigravity IDE\bin\antigravity-ide.cmd"
$LlmPrj         = Join-Path $RjsiaoRoot "llm-prj"
$LinRepo        = Join-Path $LinRoot "python_langchain_gemini_azure"
$LangchainBasic = Join-Path $LlmPrj "test\langchain_basic"
$EnvFile        = Join-Path $LlmPrj "test\.env"
$ResultFile     = Join-Path $PSScriptRoot "setup_langchain_basic_result.md"
$StartTime      = Get-Date
$TestOutput     = $null

# ------------------------------------------------------------------
# 共用函式
# ------------------------------------------------------------------
$Results = New-Object System.Collections.Generic.List[object]

function Update-SessionPath {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
                [Environment]::GetEnvironmentVariable("Path", "User")
}

# 執行原生程式並取回 stdout；stderr 的警告不視為錯誤（PowerShell 5.1 的老問題）
function Invoke-Native([scriptblock]$cmd) {
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { $out = & $cmd 2>$null } finally { $ErrorActionPreference = $prev }
    return $out
}

# 一個 checklist 項目：$body 回傳 @{ Status = "已存在" | "新安裝" | "新設定" | "通過"; Detail = "..." }
function Invoke-Check([string]$No, [string]$Name, [string[]]$Requires, [scriptblock]$Body) {
    Write-Host "`n==== $No. $Name ====" -ForegroundColor Cyan
    $blocked = @($Requires | Where-Object { $_ } | Where-Object {
        $r = $_; -not ($Results | Where-Object { $_.No -eq $r -and $_.Status -in @("已存在", "新安裝", "新設定", "通過") })
    })
    if ($blocked.Count -gt 0) {
        $item = [pscustomobject]@{ No = $No; Name = $Name; Status = "未執行"; Detail = "前置步驟 $($blocked -join ', ') 未完成" }
    } else {
        try {
            $r = & $Body
            $item = [pscustomobject]@{ No = $No; Name = $Name; Status = $r.Status; Detail = $r.Detail }
        } catch {
            $item = [pscustomobject]@{ No = $No; Name = $Name; Status = "失敗"; Detail = $_.Exception.Message }
        }
    }
    $color = @{ "已存在" = "DarkGray"; "新安裝" = "Green"; "新設定" = "Green"; "通過" = "Green"; "失敗" = "Red"; "未執行" = "Yellow"; "略過" = "DarkGray" }[$item.Status]
    Write-Host "  [$($item.Status)] $($item.Detail)" -ForegroundColor $color
    $Results.Add($item)
}

function Install-WingetPackage($id, $name, [scriptblock]$getVersion, [string]$extraArgs = "") {
    $v = & $getVersion
    if ($v) { return @{ Status = "已存在"; Detail = "$name $v" } }
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "找不到 winget，請先從 Microsoft Store 安裝「應用程式安裝程式 (App Installer)」"
    }
    Write-Host "  安裝 $name ($id) ..."
    $wingetArgs = @("install", "--id", $id, "-e", "--accept-source-agreements", "--accept-package-agreements")
    if ($extraArgs) { $wingetArgs += $extraArgs.Split(" ") }
    & winget @wingetArgs
    if ($LASTEXITCODE -ne 0) { throw "winget 安裝 $name 失敗（exit $LASTEXITCODE）" }
    Update-SessionPath
    return @{ Status = "新安裝"; Detail = "$name $(& $getVersion)" }
}

function Get-Repo($url, $dest) {
    if (Test-Path (Join-Path $dest ".git")) {
        $commit = Invoke-Native { git -C $dest log -1 --format="%h %cs" }
        return @{ Status = "已存在"; Detail = "$dest（$commit）" }
    }
    New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
    Invoke-Native { git clone $url $dest } | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "git clone $url 失敗" }
    return @{ Status = "新安裝"; Detail = "已 clone 到 $dest" }
}

# ------------------------------------------------------------------
# 1. 軟體
# ------------------------------------------------------------------
Invoke-Check "1a" "Git" @() {
    Install-WingetPackage "Git.Git" "Git" {
        if (Get-Command git -ErrorAction SilentlyContinue) { (git --version) -replace "git version ", "" }
    }
}
Invoke-Check "1b" "Python 3.12" @() {
    Install-WingetPackage "Python.Python.3.12" "Python" {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            $v = Invoke-Native { py -3.12 --version }
            if ($LASTEXITCODE -eq 0) { $v -replace "Python ", "" }
        }
    } "--scope user"
}
Invoke-Check "1c" "Antigravity IDE" @() {
    Install-WingetPackage "Google.AntigravityIDE" "Antigravity IDE" {
        if (Test-Path $AntigravityCli) { (Invoke-Native { & $AntigravityCli --version } | Select-Object -First 1) }
    } "--scope user"
}

# ------------------------------------------------------------------
# 2. Poetry
# ------------------------------------------------------------------
Invoke-Check "2" "Poetry" @("1b") {
    if (Get-Command poetry -ErrorAction SilentlyContinue) {
        return @{ Status = "已存在"; Detail = (Invoke-Native { poetry --version }) }
    }
    Invoke-Native { py -3.12 -m pip install --upgrade pip poetry } | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "pip 安裝 poetry 失敗" }
    $scripts = Join-Path (Split-Path (py -3.12 -c "import sys;print(sys.executable)")) "Scripts"
    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    if ($userPath -notlike "*$scripts*") {
        [Environment]::SetEnvironmentVariable("Path", "$userPath;$scripts", "User")
    }
    Update-SessionPath
    @{ Status = "新安裝"; Detail = (Invoke-Native { poetry --version }) }
}

# ------------------------------------------------------------------
# 3. Repo
# ------------------------------------------------------------------
Invoke-Check "3a" "repo python_langchain_gemini_azure" @("1a") {
    Get-Repo "https://github.com/roapple10/python_langchain_gemini_azure.git" $LinRepo
}
Invoke-Check "3b" "repo llm-prj" @("1a") {
    Get-Repo "https://github.com/RogerRJSiao/llm-prj.git" $LlmPrj
}
# 未設定時 Git 會用「電腦名稱\本機帳號」當作者，推上 GitHub 就會公開
Invoke-Check "3c" "llm-prj 的 git 作者（local）" @("3b") {
    $want = [ordered]@{ "user.name" = $GitUserName; "user.email" = $GitUserEmail }
    $current = @{}
    foreach ($k in $want.Keys) { $current[$k] = Invoke-Native { git -C $LlmPrj config --local $k } }
    $unset = @($want.Keys | Where-Object { -not $current[$_] })
    $wrong = @($want.Keys | Where-Object { $current[$_] -and $current[$_] -ne $want[$_] })
    if ($wrong) { throw "local $($wrong -join ', ') 與規範不符，請手動確認後再執行（不自動覆蓋）" }
    foreach ($k in $unset) {
        git -C $LlmPrj config --local $k $want[$k]
        if ($LASTEXITCODE -ne 0) { throw "git config --local $k 設定失敗" }
    }
    $status = if ($unset) { "新設定" } else { "已存在" }
    @{ Status = $status; Detail = "$GitUserName <$GitUserEmail>" }
}

# ------------------------------------------------------------------
# 4. .env
# ------------------------------------------------------------------
Invoke-Check "4" "test\.env" @("3b") {
    $status = "已存在"
    if (-not (Test-Path $EnvFile)) {
        $secure = Read-Host "請貼上 Google AI Studio 的 GOOGLE_API_KEY" -AsSecureString
        $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
        try { $apiKey = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr) }
        finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
        $model = Read-Host "GEMINI_MODEL_ID（直接 Enter 使用 $DefaultModel）"
        if ([string]::IsNullOrWhiteSpace($model)) { $model = $DefaultModel }
        # 不帶 BOM 的 UTF-8，避免 dotenv 把 BOM 讀進第一個 key
        [IO.File]::WriteAllText($EnvFile, "GOOGLE_API_KEY=$apiKey`nGEMINI_MODEL_ID=$model`n",
            (New-Object System.Text.UTF8Encoding $false))
        $apiKey = $null
        $status = "新安裝"
    }
    # 只檢查變數有沒有值，不讀出、不顯示 Key
    $missing = foreach ($k in "GOOGLE_API_KEY", "GEMINI_MODEL_ID") {
        if (-not (Select-String -Path $EnvFile -Pattern "^\s*$k\s*=\s*\S" -Quiet)) { $k }
    }
    if ($missing) { throw "$EnvFile 缺少或未填：$($missing -join ', ')" }
    $model = ((Select-String -Path $EnvFile -Pattern "^\s*GEMINI_MODEL_ID\s*=").Line -split "=", 2)[1].Trim().Trim('"', "'")
    @{ Status = $status; Detail = "GOOGLE_API_KEY 已設定；GEMINI_MODEL_ID=$model" }
}

# ------------------------------------------------------------------
# 5. poetry install
# ------------------------------------------------------------------
Invoke-Check "5" "poetry install（test\langchain_basic）" @("2", "3b") {
    Push-Location $LangchainBasic
    try {
        Invoke-Native { poetry env use (py -3.12 -c "import sys;print(sys.executable)") } | Out-Null
        $out = Invoke-Native { poetry install --no-root }
        if ($LASTEXITCODE -ne 0) { throw "poetry install 失敗" }
        $pkg = Invoke-Native { poetry run python -c "import importlib.metadata as m;print('langchain', m.version('langchain'), '/ langchain-google-genai', m.version('langchain-google-genai'))" }
        $status = if ($out -match "No dependencies to install") { "已存在" } else { "新安裝" }
        @{ Status = $status; Detail = "$pkg" }
    } finally { Pop-Location }
}

# ------------------------------------------------------------------
# 6. Claude Code 擴充套件
# ------------------------------------------------------------------
Invoke-Check "6" "Claude Code 擴充套件（Antigravity IDE）" @("1c") {
    $find = { Invoke-Native { & $AntigravityCli --list-extensions --show-versions } |
              Where-Object { $_ -like "anthropic.claude-code@*" } }
    $ext = & $find
    if ($ext) { return @{ Status = "已存在"; Detail = $ext } }
    Invoke-Native { & $AntigravityCli --install-extension anthropic.claude-code } | Out-Null
    $ext = & $find
    if (-not $ext) { throw "擴充套件安裝失敗；可在 IDE 的 Extensions 搜尋 Claude Code 手動安裝" }
    @{ Status = "新安裝"; Detail = $ext }
}

# ------------------------------------------------------------------
# 7. 測試 2-2
# ------------------------------------------------------------------
if ($SkipTest) {
    $Results.Add([pscustomobject]@{ No = "7"; Name = "測試 ch2-2_app_gemini.py"; Status = "略過"; Detail = "使用了 -SkipTest" })
} else {
    Invoke-Check "7" "測試 ch2-2_app_gemini.py" @("4", "5") {
        Push-Location $LangchainBasic
        try {
            $sw = [Diagnostics.Stopwatch]::StartNew()
            $script:TestOutput = (Invoke-Native { poetry run python gemini\ch2-2_app_gemini.py }) -join "`n"
            $code = $LASTEXITCODE
            $sw.Stop()
            if ($code -ne 0 -or -not $script:TestOutput.Trim()) {
                throw "執行失敗（exit $code），請檢查 test\.env 的 API Key 與模型名稱"
            }
            Write-Host $script:TestOutput
            @{ Status = "通過"; Detail = "Gemini 有回應，耗時 {0:N1} 秒" -f $sw.Elapsed.TotalSeconds }
        } finally { Pop-Location }
    }
}

# ------------------------------------------------------------------
# Checklist
# ------------------------------------------------------------------
$failed = @($Results | Where-Object Status -eq "失敗").Count
$blocked = @($Results | Where-Object Status -eq "未執行").Count
$mark = @{ "已存在" = "[x]"; "新安裝" = "[x]"; "新設定" = "[x]"; "通過" = "[x]"; "略過" = "[-]"; "失敗" = "[ ]"; "未執行" = "[ ]" }
$overall = if ($failed -eq 0 -and $blocked -eq 0) { "全部完成" } else { "未完成：失敗 $failed 項、未執行 $blocked 項" }

Write-Host "`n================ Checklist ================" -ForegroundColor Cyan
foreach ($r in $Results) {
    $color = @{ "已存在" = "Gray"; "新安裝" = "Green"; "新設定" = "Green"; "通過" = "Green"; "略過" = "DarkGray"; "失敗" = "Red"; "未執行" = "Yellow" }[$r.Status]
    Write-Host ("{0} {1,-4} {2}" -f $mark[$r.Status], $r.No, $r.Name) -ForegroundColor $color -NoNewline
    Write-Host ("  —  {0}：{1}" -f $r.Status, $r.Detail) -ForegroundColor DarkGray
}
Write-Host "`n結果：$overall" -ForegroundColor $(if ($failed + $blocked -eq 0) { "Green" } else { "Red" })

$md = @(
    "# langchain_basic 環境建置結果"
    ""
    "- 執行時間：$($StartTime.ToString('yyyy-MM-dd HH:mm:ss'))"
    "- 結果：**$overall**"
    ""
    "## Checklist"
    ""
    "| | 步驟 | 項目 | 狀態 | 說明 |"
    "|---|---|---|---|---|"
)
foreach ($r in $Results) {
    $md += "| {0} | {1} | {2} | {3} | {4} |" -f $mark[$r.Status], $r.No, $r.Name, $r.Status, ($r.Detail -replace "\|", "\|")
}
$md += @("", "狀態說明：已存在＝已安裝而略過；新安裝＝本次安裝；新設定＝本次寫入設定；通過＝測試成功；未執行＝前置步驟沒完成。")
if ($TestOutput) {
    $md += @("", "## ch2-2 輸出", "", '```text', $TestOutput, '```')
}
[IO.File]::WriteAllText($ResultFile, ($md -join "`n") + "`n", (New-Object System.Text.UTF8Encoding $true))
Write-Host "Checklist 已存到：$ResultFile"

if ($failed + $blocked -gt 0) { exit 1 }
