# Gemini 範例

本資料夾收錄使用 LangChain 整合 Google Gemini API 的範例，以下以 CH2-2 文字翻譯為主要說明。

## 範例展示

| 範例 | 說明 |
|---|---|
| [日語分級翻譯](README_showcase.md) | `ch5-3_app_gemini_translator.py`：RunnableParallel + Gradio，同時翻譯成三種程度的日文 |

## 環境需求

- Python 3.8+
- langchain-google-genai
- langchain-core
- python-dotenv

## 安裝套件

### 使用 Poetry（推薦）

```bash
poetry add "langchain-google-genai<3.0.0"
```


## 設定環境變數

1. 在專案目錄下建立 `.env` 檔案
2. 新增以下內容：

```env
GOOGLE_API_KEY=your-google-api-key-here
```

### 如何取得 Google API Key

1. 前往 [Google AI Studio](https://makersuite.google.com/app/apikey)
2. 登入您的 Google 帳號
3. 點擊「Create API Key」
4. 複製生成的 API Key
5. 貼到 `.env` 檔案中

## 執行程式

### 使用 Poetry

```bash
poetry run python ch2-2_app_gemini.py
```

### 使用 Python 直接執行

```bash
python ch2-2_app_gemini.py
```

## 程式說明

此程式會將中文文言文「知之為知之，不知為不知，是知也。」翻譯成英文。

### 程式架構

1. **載入環境變數** - 使用 `dotenv` 載入 API Key
2. **初始化模型** - 建立 `ChatGoogleGenerativeAI` 實例
3. **建立訊息鏈** - 使用 LangChain 的 LCEL (LangChain Expression Language)
4. **執行翻譯** - 透過 `chain.invoke()` 執行翻譯任務

### 可用的 Gemini 模型

- `gemini-2.5-flash` - 最新快速模型（推薦）
- `gemini-flash-latest` - 自動使用最新 flash 版本
- `gemini-2.5-pro` - 更強大但較慢的模型
- `gemini-pro-latest` - 自動使用最新 pro 版本

### 調整參數

您可以在初始化模型時調整以下參數：

```python
model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.7,  # 0.0-1.0，越高越有創意
    max_output_tokens=1000,  # 最大輸出長度
)
```

## 預期輸出

```
To know is to know; not to know is not to know. This is knowledge.
```

或類似的英文翻譯。

## 進階功能

### 串流輸出

如果想要即時看到生成的內容，可以使用串流模式：

```python
for chunk in model.stream(messages):
    print(chunk.content, end="", flush=True)
```

### 多模態輸入

Gemini 也支援圖片輸入：

```python
from langchain_core.messages import HumanMessage

message = HumanMessage(
    content=[
        {"type": "text", "text": "這張圖片裡有什麼？"},
        {"type": "image_url", "image_url": "https://example.com/image.jpg"}
    ]
)
response = model.invoke([message])
```

## 故障排除

### 錯誤：API Key 無效

確認您的 `.env` 檔案格式正確，且 API Key 沒有多餘的空格或引號。

### 錯誤：模組找不到

確認已正確安裝所有依賴套件：

```bash
poetry install
# 或
pip install -r requirements.txt
```

### 錯誤：配額限制

Google Gemini API 有免費配額限制，如果超過需要等待或升級至付費方案。

## LangChain 0.3 與 v1.x 差異

本專案使用 langchain 0.3.27、langchain-google-genai 2.1.12（`<3.0.0`，3.x 需搭配 langchain-core 1.x）。

| 項目 | 0.3 | v1.x |
|---|---|---|
| Python | 3.9+ | 3.10+ |
| 舊版 Chain（`LLMChain`、`SequentialChain`、`MultiPromptChain` 等） | `langchain.chains`（已 deprecated） | 移到 `langchain-classic`，改用 `from langchain_classic.chains import ...` |
| Agent | `initialize_agent`、`AgentExecutor` | `langchain.agents.create_agent` |
| LCEL、`langchain_core`（Prompt、Parser、Runnable） | 支援 | 不變 |

> 舊版 Chain 升級後要改 import；LCEL 寫法不用改。

## 舊版 Chain 與 LCEL 的比較

| 項目 | 舊版 Chain | LCEL |
|---|---|---|
| 寫法 | `LLMChain(llm=..., prompt=...)` | `prompt \| model \| parser` |
| 回傳值 | dict（如 `result["text"]`） | 接 `StrOutputParser` 直接是字串 |
| 串流、批次、非同步 | 有限 | `stream`、`batch`、`ainvoke` 內建 |
| 平行執行 | 依序執行 | `RunnableParallel` |
| 狀態 | deprecated | 官方推薦 |

```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel

parser = StrOutputParser()

# 單一 chain
chain = prompt | model | parser

# 平行執行 chain
chain = (
    RunnableParallel(
        description=describe_prompt | llm | parser,
        climate=climate_prompt | llm | parser,
    )
    | travel_prompt | llm | parser
    | (lambda t: {"travel": t})
    | translate_prompt | llm | parser
)
result = chain.invoke({"city": "高雄"})
```

## 參考資源

- [LangChain v1 遷移指南](https://docs.langchain.com/oss/python/migrate/langchain-v1)
- [LCEL 說明](https://python.langchain.com/docs/concepts/lcel/)
- [LangChain Google GenAI 文件](https://github.com/langchain-ai/langchain-google)
- [Google AI Studio](https://makersuite.google.com/)
- [Gemini API 文件](https://ai.google.dev/docs)

