# 引入Chain模組
from langchain.chains import LLMChain

# 引入Google Gemini模組
from langchain_google_genai import ChatGoogleGenerativeAI

# 引入prompt模組
from langchain_core.prompts import PromptTemplate

import os
from dotenv import dotenv_values
from pathlib import Path

config = dotenv_values(dotenv_path=Path(__file__).resolve().parents[2] / ".env")  # 指定 .env 為本檔往上兩層（test/）的 .env，不受執行目錄影響

# 設定 Google API Key
os.environ["GOOGLE_API_KEY"] = config.get("GOOGLE_API_KEY")
os.environ["GEMINI_MODEL_ID"] = config.get("GEMINI_MODEL_ID")

llm = ChatGoogleGenerativeAI(
    model=os.environ["GEMINI_MODEL_ID"],
    temperature=0.5,
)

# 定義情緒分析的提示樣板
sentiment_analysis_prompt = PromptTemplate(
    input_variables=["user_input"],
    template="根據這段話分析情緒，並僅回答 'positive' 或 'negative'：'{user_input}'"
)
# 建立情緒分析的 LLMChain
sentiment_analysis_chain = LLMChain(llm=llm, prompt=sentiment_analysis_prompt)

# 日式餐廳的回應口吻：兩種回應共用，確保每一句句尾都是完整敬語
RESTAURANT_STYLE = (
    "你是一間日式餐廳的服務人員，正在回覆客人的意見。"
    "請以繁體中文回應，語氣謙恭有禮，每一句的句尾都必須使用完整敬語，"
    "例如「…，敬請見諒。」「…，誠摯感謝您的光臨。」「…，衷心期待您再次蒞臨。」，"
    "不可使用「喔」「啦」「呢」等口語化結尾。"
    "回應的最後，請另外加上一句符合情境的日文敬語作結，"
    "每次答覆的句尾是「誠に申し訳ございませんでした。」「ご来店誠にありがとうございました。」「またのお越しを心よりお待ちしております。」。"
)

# 負面情緒應對的 PromptTemplate
negative_response_prompt = PromptTemplate(
    input_variables=["user_input"],
    template=RESTAURANT_STYLE + "客人說了這段話：'{user_input}'。請給出一段致歉並安撫客人的回應。"
)
negative_response_chain = LLMChain(llm=llm, prompt=negative_response_prompt)

# 正面情緒應對的 PromptTemplate
positive_response_prompt = PromptTemplate(
    input_variables=["user_input"],
    template=RESTAURANT_STYLE + "客人說了這段話：'{user_input}'。請給出一段感謝客人的正向回應。"
)
positive_response_chain = LLMChain(llm=llm, prompt=positive_response_prompt)

# 回應審查的 PromptTemplate：檢查服務人員的回覆是否得體（不是判斷情緒）
review_prompt = PromptTemplate(
    input_variables=["user_input", "reply"],
    template=(
        "你是日式餐廳的客服主管，請審查服務人員對客人的回覆是否得體。\n"
        "客人的話：'{user_input}'\n"
        "服務人員的回覆：'{reply}'\n"
        "得體的標準：語氣謙恭有禮、有回應到客人的內容、不推卸責任、不冒犯客人、不做無法兌現的承諾。\n"
        "請僅回答 'pass' 或 'fail'。"
    ),
)
review_chain = LLMChain(llm=llm, prompt=review_prompt)


# 句尾檢查：回應最後一句必須是下列日文敬語之一（需與 RESTAURANT_STYLE 中列出的句子一致）
JAPANESE_ENDINGS = [
    "誠に申し訳ございませんでした。",
    "ご来店誠にありがとうございました。",
    "またのお越しを心よりお待ちしております。",
]
MAX_ATTEMPTS = 2  # 檢查不通過時最多重新產生的總次數
# 檢查始終不通過時的拒答訊息（不把未通過檢查的回應給客人）
REFUSAL_MESSAGE = "非常抱歉，目前無法提供合適的回覆，敬請見諒。"


def check_ending(text):
    """檢查回應的最後是否為指定的日文敬語"""
    return any(text.strip().endswith(ending) for ending in JAPANESE_ENDINGS)


def execute_conditional_chain(user_input):
    # 第一步：使用 LLM 來分析情緒
    sentiment_result = sentiment_analysis_chain.run({"user_input": user_input})
    print("情緒判斷：", sentiment_result.strip())

    # 第二步：根據情緒結果選擇要執行的chain
    if sentiment_result.strip().lower() == "negative":
        # 如果情緒為負面，執行負面應對chain
        response_chain = negative_response_chain
    else:
        # 如果情緒為正面，執行正面應對鏈結
        response_chain = positive_response_chain

    # 第三步：產生回應並檢查，任一檢查不通過就重新產生；仍不通過則拒答
    for attempt in range(1, MAX_ATTEMPTS + 1):
        result = response_chain.invoke({"user_input": user_input})

        # 檢查一：句尾必須是指定的日文敬語
        if not check_ending(result["text"]):
            print(f"句尾檢查：未通過（第 {attempt} 次）")
            continue
        print(f"句尾檢查：通過（第 {attempt} 次）")

        # 檢查二：用 review_chain 審查最終要顯示的回應是否得體
        review_result = review_chain.run({"user_input": user_input, "reply": result["text"]})
        verdict = review_result.strip().lower().strip("'\"")  # 去掉模型可能多加的引號
        if verdict != "pass":
            print(f"回應審查：未通過，判斷為 {review_result.strip()}（第 {attempt} 次）")
            continue
        print(f"回應審查：通過（第 {attempt} 次）")
        return result

    print("檢查多次未通過，拒答")
    result["text"] = REFUSAL_MESSAGE
    return result

# 互動式輸入：可連續輸入客人意見，直接按 Enter 或輸入 q 結束
# 範例：
#   正面：我對於你們的服務感到非常滿意，服務人員很用心，環境也很整潔。
#   負面：等了四十分鐘才上菜，生魚片也不新鮮，非常失望。
while True:
    user_input = input("\n請輸入客人意見（直接 Enter 或 q 離開）：").strip()
    if user_input.lower() in ("", "q", "quit", "exit"):
        print("結束。")
        break
    result = execute_conditional_chain(user_input)
    print("回應：", result["text"])


