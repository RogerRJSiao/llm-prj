# 日語分級翻譯（RunnableParallel + Gradio）

輸入一段中文，同時翻譯成三種程度的日文。

![日語分級翻譯 Gradio 介面](../../../images/langchain_basic/ch5-3_app_gemini_translator.png)

| 程度 | 文體 | 適用場合 |
|---|---|---|
| 日常普通 | 常體（だ・である） | 朋友聊天 |
| 一般敬體 | です・ます | 一般場合 |
| 商務溝通 | 尊敬語、謙讓語 | 商業書信、客戶 |

## 執行

需在 `test/.env` 設定 `GOOGLE_API_KEY` 與 `GEMINI_MODEL_ID`。

```bash
poetry run python ch5-3_app_gemini_translator.py
```

## 重點

- **平行翻譯**：`RunnableParallel` 讓三條 chain 同時執行
- **共用提示詞**：三種程度共用一個模板，只替換語氣說明
- **UI 介面**：Gradio 6，採用日本傳統色配色
