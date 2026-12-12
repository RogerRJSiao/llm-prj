# 文件與截圖撰寫規範

本專案的文件（`README*.md`、`images/` 底下的截圖等）可能會公開或分享給他人。提交前請依下列規則處理機敏資料。

## 1. 截圖遮蔽規則

### 1.1 必須遮蔽

| 類別 | 範例 | 說明 |
|---|---|---|
| 個人 Email | 登入帳號 email、Git commit 作者 email | 包含登入畫面、Commit 面板、History 的 `Author:` 欄位 |
| 密碼欄位 | 登入畫面的密碼輸入框 | 即使已顯示為 `•••`，仍需整個欄位遮蔽，避免洩漏密碼長度 |
| 電腦名稱 / 本機帳號 | `<電腦名稱>\<帳號>` | 常與 email 一起出現在 Git 作者欄（如 `<電腦名稱>\<帳號> <xxx@example.com>`）及 `Committer:` 欄位 |
| 憑證類資料 | Token、API Key、SSH 私鑰、OAuth Code、Cookie | 一律遮蔽；最好的作法是截圖前就先關閉該畫面 |

### 1.2 可保留

以下資料對外公開也不會造成風險，不需遮蔽：

- GitHub 帳號名稱與 repo URL（公開 repo 本來就看得到）
- 本機專案路徑（如 `C:\Users\<帳號>\Documents\llm-prj`）
- Commit hash、commit 時間、檔案內容 diff
- OAuth 授權權限清單、`localhost` 回呼網址

### 1.3 遮蔽方式

- **使用實心色塊（黑色）完整覆蓋**，不要用馬賽克或模糊，因為這兩種有機會被還原。
- 色塊要蓋住整個欄位或整段文字，不要只遮一部分（例如只遮 `@` 前面）。
- 撰寫文件（包括本規範）舉例時，一律用佔位符（如 `<帳號>`、`xxx@example.com`），不要寫入真實的 email、電腦名稱或帳號。
- 遮蔽後要**直接覆寫原圖**再提交，不要把未遮蔽的原圖放在 repo 裡（包括 `.gitignore` 沒有排除的暫存資料夾）。
- 提交前用肉眼再看一次每張圖，確認色塊沒有偏移。

### 1.4 提交前檢查清單

- [ ] 截圖中沒有可辨識的 email
- [ ] 密碼欄位已整欄遮蔽
- [ ] 電腦名稱 / 本機帳號已遮蔽
- [ ] 沒有 Token、Key、Cookie 等憑證
- [ ] PNG 沒有內嵌的文字中繼資料（tEXt / iTXt / eXIf 區塊）
- [ ] 未遮蔽的原圖沒有被加入 git

## 2. Git 作者資訊

截圖遮蔽只能處理圖片。若 commit 已推上 GitHub，作者 email 與電腦名稱仍會出現在公開的 commit 紀錄中。建議改用 GitHub noreply email：

本專案在 repo 層級（`--local`）設定如下：

```bash
git config --local user.name  "RogerRJSiao"
git config --local user.email "144500396+RogerRJSiao@users.noreply.github.com"
```

> noreply email 本來就會出現在每一筆公開的 commit 紀錄中，不屬於需要遮蔽的個人 email。

並在 GitHub → Settings → Emails 勾選 **Keep my email addresses private**。

## 3. Git Commit 訊息規則

### 3.1 訊息格式

標題使用 `type(scope): description` 格式：

- **type**：變更類型，常用值如下表
- **scope**：影響範圍，如 `git`、`poetry`、`images`、`ch02`
- **description**：英文、全小寫開頭、不加句點，用祈使句描述做了什麼（`add`、`fix`、`update`…）

| type | 用途 |
|---|---|
| `feat` | 新增功能 |
| `fix` | 修正錯誤 |
| `docs` | 文件、README、截圖 |
| `test` | 測試或練習用的程式碼 |
| `chore` | 設定檔、工具、雜項（如 `.gitignore`） |
| `refactor` | 不改變行為的程式重構 |

需要補充說明時，標題下空一行，再用條列寫內文：

```
test(ch02): add LangChain CH2 examples with shared dotenv path

- copy CH2 examples (2-2, 2-3, 2-4) with Azure OpenAI and Gemini versions
- add pyproject.toml and poetry.lock for the Poetry environment
```

### 3.2 不加入 AI 共同作者標註

使用 AI 工具（如 Claude）產生的 commit 草稿，結尾常會帶有下面這類標註，**提交前必須刪除**：

```
Co-Authored-By: Claude <noreply@anthropic.com>
```

原因：

- GitHub 會依照 `Co-Authored-By` 把對方列進 repo 的 **Contributors**。
- 推上 GitHub 之後，即使用 amend 或 force push 改寫歷史，被蓋掉的 commit 仍會留在 GitHub 伺服器上，Contributors 也可能繼續顯示，必須聯絡 GitHub Support 清除或重建 repo 才能完全移除。

### 3.3 檢查作者名稱與 Email

每次在新的電腦或新 clone 的 repo 第一次 commit 前，先確認作者設定：

```bash
git config --local user.name     # 應為 RogerRJSiao
git config --local user.email    # 應為 144500396+RogerRJSiao@users.noreply.github.com
```

若兩者都沒有輸出，代表這個 repo 沒有設定；若全域也沒設定，Git 會改用電腦名稱與本機帳號（如 `<電腦名稱>\<帳號>`）當作者，推上 GitHub 就會公開。請依第 2 節設定後再 commit。

`git config` 只影響之後的 commit。已經 commit 的作者要用下列指令檢查：

```bash
git log -1 --format='%an <%ae> | %cn <%ce>'    # 最新一筆的 author 與 committer
```

### 3.4 推送前檢查清單

- [ ] `git config --local user.name` 為 `RogerRJSiao`
- [ ] `git config --local user.email` 為 `144500396+RogerRJSiao@users.noreply.github.com`
- [ ] 最新 commit 的 author 與 committer 都正確（`git log -1 --format='%an <%ae> | %cn <%ce>'`）
- [ ] 訊息符合 `type(scope): description` 格式
- [ ] 訊息中沒有 `Co-Authored-By` 等 AI 標註（`git log -1 --format=%B`）

若已 commit 但尚未推送，訊息有誤可用 `git commit --amend` 修改；作者有誤則先依第 2 節修正設定，再執行 `git commit --amend --reset-author --no-edit`。
