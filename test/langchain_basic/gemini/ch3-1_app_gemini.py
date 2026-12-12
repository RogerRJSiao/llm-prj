from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import dotenv_values
from pathlib import Path
import os

config = dotenv_values(dotenv_path=Path(__file__).resolve().parents[2] / ".env")  # 指定 .env 為本檔往上兩層（test/）的 .env，不受執行目錄影響

# 設定 Google API Key
os.environ["GOOGLE_API_KEY"] = config.get("GOOGLE_API_KEY")
os.environ["GEMINI_MODEL_ID"] = config.get("GEMINI_MODEL_ID")

model = ChatGoogleGenerativeAI(
    model=os.environ["GEMINI_MODEL_ID"],  # 可選: gemini-flash-latest, gemini-2.5-pro
    temperature=0,
)

from langchain_core.prompts import HumanMessagePromptTemplate, AIMessagePromptTemplate

example_prompt = HumanMessagePromptTemplate.from_template(
    "{description}"
) + AIMessagePromptTemplate.from_template("{classification}")

examples = [
    {
        "description": "早餐愛吃肉圓，假日去八卦山看大佛",
        "classification": "彰化人",
    },
    {
        "description": "帶朋友逛鹿港老街，吃蚵仔煎和麵線糊",
        "classification": "彰化人",
    },
    {
        "description": "春天去田尾公路花園賞花",
        "classification": "彰化人",
    },
    {
        "description": "伴手禮首選太陽餅",
        "classification": "台中人",
    },
    {
        "description": "晚上逛逢甲夜市，再喝一杯珍珠奶茶",
        "classification": "台中人",
    },
    {
        "description": "傍晚去高美濕地看夕陽",
        "classification": "台中人",
    },
    {
        "description": "家裡常煮客家小炒，長輩會講客家話",
        "classification": "苗栗人",
    },
    {
        "description": "冬天到大湖採草莓",
        "classification": "苗栗人",
    },
    {
        "description": "假日去三義看木雕",
        "classification": "苗栗人",
    },
]


from langchain_core.prompts.few_shot import FewShotChatMessagePromptTemplate

few_shot_prompt = FewShotChatMessagePromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
)

from langchain_core.output_parsers import StrOutputParser

parser = StrOutputParser()

from langchain_core.prompts.chat import ChatPromptTemplate

# 允許的分類一律從 examples 取得，不讓模型自行產生新分類
UNKNOWN = "無法辨別"
labels = list(dict.fromkeys(e["classification"] for e in examples))  # 保留順序並去除重複
label_text = "、".join(labels)

system_message = (
    "你是分類器，只能依據下方範例中出現過的描述內容進行判斷，不可使用範例以外的知識或常識推論。\n"
    f"可用的分類只有：{label_text}。\n"
    f"若輸入內容與範例描述中的食物、地點或習慣沒有明確對應，一律回答「{UNKNOWN}」。\n"
    f"只輸出分類名稱本身（{label_text} 或 {UNKNOWN}），不要加任何說明或標點。"
)

final_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_message),
        few_shot_prompt,
        ("human", "{input}"),
    ]
)


chain = final_prompt | model | parser


def classify(text: str) -> str:
    """呼叫模型分類；結果不在允許清單內時，一律視為無法辨別"""
    result = chain.invoke({"input": text}).strip()
    return result if result in labels else UNKNOWN


# 互動式輸入：可連續輸入描述，直接按 Enter 或輸入 q 結束
# 範例：早餐愛吃肉圓、晚上逛逢甲夜市、冬天到大湖採草莓
print(f"可用分類：{label_text}（範例以外的內容會回答「{UNKNOWN}」）")
while True:
    user_input = input("\n請輸入描述（直接 Enter 或 q 離開）：").strip()
    if user_input.lower() in ("", "q", "quit", "exit"):
        print("結束。")
        break
    response = classify(user_input)
    print("描述：", user_input)
    print("分類：", response)
