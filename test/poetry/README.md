# LangChainLearnBook CH1 專案簡介

歡迎閱讀本專案！本章整理自 [書籍作者的 GitHub](https://github.com/iangithub/LangChainLearnBook)，主要說明如何安裝與使用 Poetry 來管理 Python 專案依賴。

---

## Poetry 介紹

Poetry 是一個現代化的 Python 專案和依賴管理工具，更詳細介紹與官方安裝指引請參考：[Poetry 官方文件](https://python-poetry.org/docs/#installing-with-the-official-installer)

---

## 安裝 Poetry

### 官方安裝指令

#### Windows (PowerShell)

```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
```

詳細圖文教學：[Windows 安裝Poetry 教學](https://realnewbie.com/coding/python/windows-install-poetry/)

#### Mac (Terminal)

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 其他安裝方式

#### 透過 Homebrew 安裝（僅 Mac）

```bash
brew install poetry
```

#### 透過 pipx 安裝

**Windows (PowerShell):**
```powershell
# 安裝 pipx
pip install pipx

# 使用 pipx 安裝 poetry
pipx install poetry
```

**Mac (Terminal):**
```bash
# 安裝 pipx
pip3 install pipx

# 使用 pipx 安裝 poetry
pipx install poetry
```

### 驗證安裝

安裝完成後，請執行以下命令確認安裝成功：

**Windows (PowerShell) / Mac (Terminal) / Git Bash:**
```bash
poetry --version
```

如顯示poetry : 無法辨識 'poetry' 詞彙是否為 Cmdlet、函數、指令檔或可執行程式的名稱。請檢查名稱拼字是否正確，如果包含  路徑的話，請確認路徑是否正確，然後再試一次。 
請執行以下指令 

```bash
$base = python -m site --user-base
$poetryPath = Join-Path $base "Scripts"
if (Test-Path (Join-Path $poetryPath "poetry.exe")) {
    $env:Path += ";$poetryPath"
    [Environment]::SetEnvironmentVariable("Path", $env:Path, "User")
    Write-Host "`n✅ Poetry path added:`n$poetryPath`n"
    poetry --version
} else {
    Write-Host "`n⚠️ 未找到 poetry.exe，請確認是否已安裝 Poetry。"
}
```


如安裝過程遇到問題，請參考以上文件或官方 FAQ。

---

## 使用 Poetry 管理專案

### 安裝專案依賴

在專案目錄下執行以下命令來安裝所有依賴：

**Windows (PowerShell) / Mac (Terminal) / Git Bash:**
```bash
poetry install
```

---

### 啟動虛擬環境（Poetry 2.0+）

**重要提示：** 從 Poetry 2.0.0 開始，`poetry shell` 命令不再預設可用。請使用以下新方法：

#### 方法 1：使用 `env activate` 命令（官方推薦）

**步驟 1：** 執行以下命令查看啟動環境的指令：

**Windows (PowerShell) / Mac (Terminal) / Git Bash:**
```bash
poetry env activate
```

該命令會顯示啟動虛擬環境所需的完整路徑。

**步驟 2：** 複製並執行上面顯示的啟動命令來真正啟動虛擬環境：

**Windows (PowerShell):**
```powershell
# 範例路徑（請使用步驟 1 顯示的實際路徑；預設在 Poetry 快取資料夾，設定 virtualenvs.in-project 時才在專案內 .venv）
<your-project-path>\.venv\Scripts\Activate.ps1
```

**Mac (Terminal):**
```bash
# 範例路徑（請使用步驟 1 顯示的實際路徑）
source <your-project-path>/.venv/bin/activate
```

**確認是否啟動成功：** 如果成功啟動，您的終端機提示符會變成：

**Windows (PowerShell):**
```powershell
(llm-test-py3.13) PS <your-project-path>
```

**Mac (Terminal):**
```bash
(llm-test-py3.13) <帳號>@<電腦名稱> poetry %
```

注意開頭會多出 `(llm-test-py3.13)` 前綴（`專案名稱-py版本`），表示您已進入虛擬環境。

> **註：** 本專案在 `poetry init` 時將專案名稱自訂為 `llm-test`（輸入 `llm_test`，Poetry 會自動轉成 `llm-test`），因此虛擬環境名稱為 `llm-test-py3.13`。名稱規則由 `poetry config virtualenvs.prompt` 設定，預設為 `{project_name}-py{python_version}`。

---

#### 方法 2：直接執行命令（推薦用於日常開發）

不需要啟動虛擬環境，直接使用 `poetry run` 執行 Python 腳本：

**Windows (PowerShell):**
```powershell
poetry run python ch1_test_dotenv.py
```

**Mac (Terminal) / Git Bash:**
```bash
poetry run python ch1_test_dotenv.py
```

---

#### 方法 3：安裝 shell 插件（如需要傳統的 shell 命令）

如果您偏好使用 `poetry shell` 命令，可以安裝插件：

**Windows (PowerShell) / Mac (Terminal) / Git Bash:**
```bash
poetry self add poetry-plugin-shell
```

安裝後即可使用：

**Windows (PowerShell) / Mac (Terminal) / Git Bash:**
```bash
poetry shell
```

---

### 退出虛擬環境

如果使用了方法 1 或方法 3 啟動虛擬環境，可以執行：

**Windows (PowerShell) / Mac (Terminal) / Git Bash:**
```bash
deactivate
```

---

## 實作 poetry 虛擬環境（venv）

以下的「虛擬環境」指 Python 的 venv（不是虛擬機器 VM）。範例以 Windows 的 Git Bash 為主，並附上 PowerShell 寫法。

### 1. 建立虛擬環境

專案目錄用來存放 `pyproject.toml`、`poetry.lock`，Poetry 也從這裡讀取設定。

```bash
#--建立並進入專案目錄
mkdir -p <專案路徑>/test/poetry
cd <專案路徑>/test/poetry
#--採互動模式建立 pyproject.toml
poetry init
#--第一次新增套件時，自動建立虛擬環境並寫出 poetry.lock
poetry add python-dotenv     
```

`poetry init` 以互動模式產生 `pyproject.toml`：

![poetry init 建立 pyproject.toml](../../images/poetry/poetry_venv_01.png)

`poetry add python-dotenv` 自動建立虛擬環境並寫出 `poetry.lock`：

![poetry add 建立虛擬環境](../../images/poetry/poetry_venv_02.png)

**三個檔案由哪些指令產生：**

| 檔案 | 用途 | 產生或修改的指令 |
|---|---|---|
| `pyproject.toml` | 專案設定，記錄想要的套件與版本範圍 | 由 `poetry init`、`poetry new` 建立；`poetry add`、`poetry remove` 會修改 |
| `poetry.lock` | 鎖定實際安裝的確切版本（含子套件） | `poetry install`（沒有 lock 時）、`poetry add`、`poetry remove`、`poetry update`、`poetry lock` |
| `poetry.toml` | 只套用在這個專案的 Poetry 設定（可選） | `poetry config ... --local` |

`pyproject.toml` 和 `poetry.lock` 都要加入 git，虛擬環境資料夾則不要。

**虛擬環境的位置：** 預設建在 Poetry 的快取資料夾（`C:\Users\<帳號>\AppData\Local\pypoetry\Cache\virtualenvs\`），不在專案裡。若想建在專案內的 `.venv`，請在建立虛擬環境之前執行：

```bash
poetry config virtualenvs.in-project true --local
```

### 2. 啟動虛擬環境

> **啟動環境怎麼選？**
> 
> | 方式 | 作用範圍 | 適合 |
> |---|---|---|
> | 輸入 `poetry run python xxx.py` 指令 | 只有單行指令，提示符不變 | 只跑一次 |
> | 用 `poetry env activate` 啟動環境（方式一、二） | 整個終端機，提示符前出現如 `(llm-test-py3.13)`，直到 `deactivate` | 連續跑好幾個指令 |
> 
> 兩者都使用同一個虛擬環境，執行結果相同。

**啟動方式**
在 `test/poetry` 或其子資料夾執行：

方式一：直接執行 `poetry env activate` 印出的指令

| Shell | 指令 |
|---|---|
| Git Bash / Mac | `eval $(poetry env activate)` |
| PowerShell | `Invoke-Expression (poetry env activate)` |

方式二：先印出指令，再複製貼上執行

```bash
poetry env activate
# 印出：source C:/Users/<帳號>/AppData/Local/pypoetry/Cache/virtualenvs/llm-test-<雜湊>-py3.13/Scripts/activate
# 複製上面印出的整行，貼回終端機執行
```

![poetry env activate 印出指令並貼上執行](../../images/poetry/poetry_venv_03-1.png)

PowerShell 印出的是 `& 'C:\...\Scripts\activate.ps1'`，一樣複製整行執行。

成功後，提示符前面會出現 `(llm-test-py3.13)`。用 `deactivate` 離開。

<details>
<summary><b>為什麼不能只執行 <code>poetry env activate</code>？（原理機制）</b></summary>

`poetry env activate` 只會「印出」啟動指令，不會真的啟動環境。
> `poetry` 在終端機裡是一個子程序，子程序只能改自己的環境變數，改不到上層 shell 的 `PATH`、`VIRTUAL_ENV`，故 Poetry 只能把該執行的指令印出來，再交給目前的 shell 用 `eval` 或 `Invoke-Expression` 執行。

**activate 腳本改的是「執行它的那個 shell (主程序)」**

這支腳本做的事情，例如：

```bash
export VIRTUAL_ENV=".../llm-test-<雜湊>-py3.13"
export PATH="$VIRTUAL_ENV/Scripts:$PATH"
```

```
Git Bash（主程序）  ← activate 要在這裡執行，修改才會留下來
   └─ poetry（子程序） ← 只負責印出指令，跑完就結束
```

**`poetry env activate` 的內部流程：**

```mermaid
flowchart TD
    A["執行 poetry env activate"] --> B{"從目前資料夾往上<br/>找到 pyproject.toml？"}
    B -- 否 --> X["報錯：找不到 pyproject.toml"]
    B -- 是 --> C{"專案內有 .venv<br/>或設定了 virtualenvs.in-project？"}
    C -- 是 --> D["使用專案內的 .venv"]
    C -- 否 --> E["使用快取資料夾的<br/>專案名稱-雜湊-py版本"]
    D --> F{"偵測是哪個 shell 呼叫它"}
    E --> F
    F -- "bash / Git Bash" --> G["印出 source .../Scripts/activate"]
    F -- PowerShell --> H["印出 #amp; '...\Scripts\activate.ps1'"]
    F -- cmd --> I["印出 ...\Scripts\activate.bat"]
    G --> J["由目前的 shell 執行印出的指令<br/>（eval / Invoke-Expression）"]
    H --> J
    I --> J
```

快取資料夾的環境名稱中，雜湊是用**專案資料夾路徑**算出來的。把專案搬到別的路徑，Poetry 會當成另一個專案、建立新的虛擬環境。

各 shell 對應的腳本與印出的指令：

| Shell | 使用的腳本 | 印出的指令 |
|---|---|---|
| bash | `Scripts/activate` | `source C:/.../Scripts/activate` |
| PowerShell | `Scripts/activate.ps1` | `& 'C:\...\Scripts\activate.ps1'` |
| cmd | `Scripts\activate.bat` | `C:\...\Scripts\activate.bat` |

</details>

### 3. 安裝 LangChain 1.x

**步驟 1：** 把 `pyproject.toml` 的 Python 版本範圍加上上限：

```toml
requires-python = ">=3.13,<4.0"
```

原因：Poetry 會檢查「專案宣稱支援的每個 Python 版本，套件都要支援」。不少 LangChain 相關套件宣告支援 `<4.0`，若專案寫的是沒有上限的 `>=3.13`，`poetry add langchain` 會出現：

```
The current project's supported Python range (>=3.13) is not compatible with some of the required packages Python requirement:
  - langchain requires Python <4.0.0,>=3.11.0, so it will not be installable for Python >=4.0.0.dev0
```

![未設定上限時 poetry add langchain 失敗](../../images/poetry/poetry_venv_04-1.png)

**步驟 2：** 安裝 LangChain：

```bash
poetry add langchain
```

![poetry add langchain 安裝成功](../../images/poetry/poetry_venv_04-2.png)

用 `poetry show langchain` 確認版本與依賴：

![poetry show langchain](../../images/poetry/poetry_venv_04-3.png)

**步驟 3：** 依使用的模型安裝整合套件，並確認結果：

```bash
poetry add langchain-google-genai    # Gemini
poetry add langchain-openai          # Azure OpenAI / OpenAI
poetry show --top-level              # 確認已安裝的套件
```

### 4. 查看虛擬環境

| 指令 | 用途 |
|---|---|
| `poetry env list --full-path` | 列出這個專案的虛擬環境與完整路徑 |
| `poetry env info --path` | 只顯示目前使用的虛擬環境路徑 |
| `poetry show --top-level` | 列出直接安裝的套件 |
| `poetry show --tree langchain` | 查看某個套件的依賴樹 |

`poetry env list` 結果中的 `(Activated)` 代表 Poetry 執行指令時預設使用這個環境，**不代表**你的終端機已經啟動它。

### 5. 刪除指定虛擬環境

```bash
deactivate                                    # 先離開，避免檔案被鎖住
poetry env list                               # 查看名稱
poetry env remove llm-test-<雜湊>-py3.13     # 刪除指定環境（全部刪除用 --all）
poetry install                                # 需要時依 poetry.lock 重建
```

![deactivate 後查看並刪除虛擬環境](../../images/poetry/poetry_venv_03-2.png)

只會刪除虛擬環境和裡面的套件，`pyproject.toml`、`poetry.lock` 與程式碼不受影響。

---

## 常用 Poetry 命令速查表

| 功能 | Windows (PowerShell) | Mac (Terminal) / Git Bash |
|------|---------------------|----------------|
| 安裝依賴 | `poetry install` | `poetry install` |
| 新增套件 | `poetry add package-name` | `poetry add package-name` |
| 移除套件 | `poetry remove package-name` | `poetry remove package-name` |
| 執行腳本 | `poetry run python script.py` | `poetry run python script.py` |
| 查看環境資訊 | `poetry env info` | `poetry env info` |
| 啟動虛擬環境 | `Invoke-Expression (poetry env activate)` | `eval $(poetry env activate)` |
| 列出虛擬環境 | `poetry env list --full-path` | `poetry env list --full-path` |
| 虛擬環境路徑 | `poetry env info --path` | `poetry env info --path` |
| 刪除虛擬環境 | `poetry env remove <名稱>` | `poetry env remove <名稱>` |
| 列出已安裝套件 | `poetry show` | `poetry show` |
| 更新套件 | `poetry update` | `poetry update` |
| 查看版本 | `poetry --version` | `poetry --version` |

---

## 參考資源

- [Poetry 官方文件 - 管理環境](https://python-poetry.org/docs/managing-environments/#activating-the-environment)
- [Poetry 2.0 更新說明](https://python-poetry.org/docs/)
- [Poetry 基本用法](https://python-poetry.org/docs/basic-usage/)

