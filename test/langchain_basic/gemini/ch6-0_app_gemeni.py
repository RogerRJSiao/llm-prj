from langchain.chains import ConversationChain  # 0.3.x 的路徑；升級到 v1.x 要改成 langchain_classic.chains
from langchain.memory import ConversationBufferMemory, ConversationBufferWindowMemory, ConversationTokenBufferMemory, ConversationSummaryBufferMemory  # 0.3.x 的路徑；升級到 v1.x 要改成 langchain_classic.memory
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import dotenv_values
from pathlib import Path

# 載入環境變數（test/.env）
config = dotenv_values(dotenv_path=Path(__file__).resolve().parents[2] / ".env")
os.environ["GOOGLE_API_KEY"] = config.get("GOOGLE_API_KEY")
os.environ["GEMINI_MODEL_ID"] = config.get("GEMINI_MODEL_ID")

llm = ChatGoogleGenerativeAI(
    model=os.environ["GEMINI_MODEL_ID"],
    temperature=0.7,
)

#-- 範例 1：ConversationBufferMemory —— 完整保留所有對話紀錄，每次都把全部歷史送給 LLM
# memory = ConversationBufferMemory()
# conversation = ConversationChain(
#     llm=llm,
#     memory=memory,
#     verbose=True
# )
# print(conversation.predict(input="Hi, my name is Roger"))
# print(conversation.predict(input="How's the weather today in Taichuung?"))
# print(conversation.predict(input="Do you know who I am?"))

#-- 範例 2：ConversationBufferWindowMemory(k=1) —— 只保留最近 k 輪對話，較早的內容會被丟掉
# memory = ConversationBufferWindowMemory(k=1)
# conversation = ConversationChain(
#     llm=llm, 
#     memory = memory,
#     verbose=False
# )
# print(conversation.predict(input="Hi, my name is Roger"))
# print(conversation.predict(input="How's the weather today in Taichung?"))
# print(conversation.predict(input="Do you remember my name?"))

#-- 範例 3：ConversationTokenBufferMemory —— 超過 max_token_limit 時，直接丟掉最舊的訊息
# memory = ConversationTokenBufferMemory(llm=llm, max_token_limit=30)
# #--強制寫入記憶
# memory.save_context({"input": "AI is what?!"}, {"output": "Amazing!"})
# memory.save_context({"input": "Backpropagation is what?"}, {"output": "Beautiful!"})
# memory.save_context({"input": "Chatbots are what?"}, {"output": "Charming!"})
# #--印出記憶
# print(memory.load_memory_variables({}))

#-- 範例 4：記憶壓縮技術 ConversationSummaryBufferMemory —— 超過 max_token_limit 時，由 LLM 把較早的對話濃縮成摘要，最近的對話保留原文
schedule ="There is a meeting at 8am with your product team. \
You will need your powerpoint presentation prepared. \
9am-12pm have time to work on your LangChain \
project which will go quickly because Langchain is such a powerful tool. \
At Noon, lunch at the italian resturant with a customer who is driving \
from over an hour away to meet you to understand the latest in AI. \
Be sure to bring your laptop to show the latest LLM demo. \
At 3pm, review the quarterly sales report with the finance team in room 502. \
Finish the day with a 5pm call with the Tokyo office about the new product launch. \
Before the call, send the updated pricing sheet (version 3.2) to Ms. Chen in procurement. \
Remember that the parking lot B is closed for maintenance, so use the north entrance. \
Your dentist appointment has been moved from Thursday 10am to Friday 2:30pm. \
At 7pm, dinner with the family at the hot pot restaurant on Wenxin Road; the reservation is under the name Lin for 6 people."

memory = ConversationSummaryBufferMemory(llm=llm, max_token_limit=50)
#--強制寫入記憶
memory.save_context({"input": "Hello"}, {"output": "What's up"})
memory.save_context({"input": "Not much, just hanging"},
                    {"output": "Cool"})
memory.save_context({"input": "What is on the schedule today?"},
                    {"output": f"{schedule}"})
#--印出記憶
print(memory.load_memory_variables({}))

