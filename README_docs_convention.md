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

```bash
git config user.name  "<GitHub 帳號>"
git config user.email "<id>+<GitHub 帳號>@users.noreply.github.com"
```

並在 GitHub → Settings → Emails 勾選 **Keep my email addresses private**。
