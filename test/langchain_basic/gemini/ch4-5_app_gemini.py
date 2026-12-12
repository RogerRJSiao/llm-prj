# 引入Chain模組
from langchain.chains import SequentialChain,LLMChain

# 引入Google Gemini模組
from langchain_google_genai import ChatGoogleGenerativeAI

# 引入prompt模組
from langchain_core.prompts import PromptTemplate

import os
from dotenv import dotenv_values
from pathlib import Path
from datetime import datetime

config = dotenv_values(dotenv_path=Path(__file__).resolve().parents[2] / ".env")  # 指定 .env 為本檔往上兩層（test/）的 .env，不受執行目錄影響

# 設定 Google API Key
os.environ["GOOGLE_API_KEY"] = config.get("GOOGLE_API_KEY")
os.environ["GEMINI_MODEL_ID"] = config.get("GEMINI_MODEL_ID")

# 取得目前的月份
current_month = datetime.now().month

# 定義描述城市的提示樣板
describe_prompt = PromptTemplate(
    input_variables=["city"],
    template="請描述這個城市：### {city} ###"
)

# 定義描述氣候的提示樣板
climate_prompt = PromptTemplate(
    input_variables=["city","month"],
    template="現在是{month}月，請根據當前的月份描述這個城市的氣候：### {city} ###"
)

# 定義生成旅遊建議的提示樣板，根據城市描述和氣候描述
travel_prompt = PromptTemplate(
    input_variables=["description", "climate"],  # 原範例漏列 climate，補上才會把氣候傳入
    template="根據這個城市的描述和氣候，為遊客提供一些旅遊指南：### {description} ### ，氣候：### {climate} ###"
)

# 定義翻譯成英文的提示樣板
translate_prompt = PromptTemplate(
    input_variables=["travel"],
    template="請將以下內容翻譯成英文：### {travel} ###"
)

llm = ChatGoogleGenerativeAI(
    model=os.environ["GEMINI_MODEL_ID"],
    temperature=0.9,
)

# 描述城市的chain
describe_chain = LLMChain(llm=llm, prompt=describe_prompt, output_key="description")

# 建立描述氣候的 LLMChain
climate_chain = LLMChain(llm=llm, prompt=climate_prompt, output_key="climate")

# 生成旅遊建議的chain
travel_chain = LLMChain(llm=llm, prompt=travel_prompt, output_key="travel")

# 翻譯的chain
translate_chain = LLMChain(llm=llm, prompt=translate_prompt, output_key="final_advice", verbose=True)  # 印出送給模型的完整翻譯 prompt

# 建立 SequentialChain
sequential_chain = SequentialChain(
    chains=[describe_chain, climate_chain, travel_chain, translate_chain],
    input_variables=["city","month"],  # 初始輸入變數
    output_variables=["final_advice"]  # 最終輸出變數
)

# 互動式輸入：城市直接 Enter 或輸入 q 結束；月份直接 Enter 則使用目前月份
# 範例：高雄、台北、花蓮
while True:
    city = input("\n請輸入城市（直接 Enter 或 q 離開）：").strip()
    if city.lower() in ("", "q", "quit", "exit"):
        print("結束。")
        break

    month_input = input(f"請輸入月份 1-12（直接 Enter 使用目前月份 {current_month}）：").strip()
    if month_input == "":
        month = current_month
    elif month_input.isdigit() and 1 <= int(month_input) <= 12:
        month = int(month_input)
    else:
        print("月份格式錯誤，請輸入 1 到 12 的數字。")
        continue

    result = sequential_chain.invoke({"city": city, "month": month})
    print(f"\n城市：{city}，月份：{month}月")
    print(result["final_advice"])

