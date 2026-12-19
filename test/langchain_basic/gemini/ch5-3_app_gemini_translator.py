from langchain_core.runnables import RunnableParallel
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

import os
from pathlib import Path
from dotenv import dotenv_values
import gradio as gr

#--讀取專案根目錄 (test/) 的 .env 設定檔
config = dotenv_values(Path(__file__).resolve().parents[2] / ".env")

#--設定 Google API Key 與 Gemini 模型名稱
os.environ["GOOGLE_API_KEY"] = config.get("GOOGLE_API_KEY")
os.environ["GEMINI_MODEL_ID"] = config.get("GEMINI_MODEL_ID")

#--共用的翻譯指示：{style} 建 chain 時填入語氣說明；{{text}} 經 format() 後變成 {text}，留到執行時才填入使用者輸入
BASE_INSTRUCTION = "你是一位日文語言專家，請將以下短文翻譯成日文。{style}只輸出翻譯結果，不要加任何說明。\n\n短文：{{text}}"

#--三種日語程度的語氣說明；要新增程度只需在此加一筆 (並同步調整 translate() 與 UI 輸出框)
STYLES = {
    "casual": "請使用日常普通的口語體（常體，だ・である／タメ口），像朋友之間聊天的語氣。",
    "polite": "請使用一般的敬體（です・ます），語氣禮貌但不過度正式，適合對陌生人或一般場合。",
    "business": "請使用商務溝通用的日文，適當運用尊敬語與謙讓語（例如「いたします」「ございます」「させていただきます」），語氣正式得體，適合商業書信或對客戶說明。",
}


def build_analyzer(temperature: float) -> RunnableParallel:
    #--初始化語言模型 (temperature 由 UI 滑桿傳入，越高越有變化)
    llm = ChatGoogleGenerativeAI(
        model=os.environ["GEMINI_MODEL_ID"],
        temperature=temperature,
    )

    #--依 STYLES 逐一建立 chain：prompt 模板 | Gemini 模型 | 字串解析器
    #--每一組產生一條 chain，最後得到 {"casual": chain1, "polite": chain2, "business": chain3}
    chains = {
        key: ChatPromptTemplate.from_template(BASE_INSTRUCTION.format(style=style)) | llm | StrOutputParser()
        for key, style in STYLES.items()
    }

    #--建立 RunnableParallel：**chains 展開成 casual=chain1, polite=chain2, business=chain3，三條平行執行
    return RunnableParallel(**chains)


def translate(text: str, temperature: float):
    #--空白輸入直接在 UI 顯示錯誤，不呼叫模型
    if not text or not text.strip():
        raise gr.Error("請輸入要翻譯的短文")
    #--同一份 {"text": ...} 同時送進三條 chain，回傳 {"casual": ..., "polite": ..., "business": ...}
    results = build_analyzer(temperature).invoke({"text": text})
    #--依 UI 輸出框順序回傳三段譯文
    return results["casual"], results["polite"], results["business"]


#--UI 預設的中文範例短文
DEFAULT_TEXT = "生成式人工智慧是一種人工智慧系統,能夠產生文字、圖像或其他媒體,而提示工程將大大的影響其生成結果。"

#--日本傳統色
WA_COLORS = {
    "kinari": "#FBFAF5",      #--生成り色：頁面底色
    "zouge": "#F8F4E6",       #--象牙色：區塊底色
    "haijiro": "#E9E4D4",     #--灰白色：邊框
    "sumi": "#433D3C",        #--檳榔子黒：文字
    "ai": "#165E83",          #--藍色：標題、滑桿
    "kurenai": "#D7003A",     #--紅色：主要按鈕
    "enji": "#B94047",        #--臙脂色：主要按鈕 hover
    "wakatake": "#68BE8D",    #--若竹色：日常普通
    "edomurasaki": "#745399", #--江戸紫：商務溝通
}

#--以 Base 主題為底，套用日本傳統色與日文明朝體 (Noto Serif JP，無法連線時退回 serif)
wa_theme = gr.themes.Base(
    font=[gr.themes.GoogleFont("Noto Serif JP"), "serif"],
).set(
    #--頁面與區塊
    body_background_fill=WA_COLORS["kinari"],
    body_text_color=WA_COLORS["sumi"],
    block_background_fill=WA_COLORS["zouge"],
    block_label_text_color=WA_COLORS["sumi"],
    block_title_text_color=WA_COLORS["sumi"],
    border_color_primary=WA_COLORS["haijiro"],
    #--輸入框與滑桿
    input_background_fill="#FFFFFF",
    input_border_color_focus=WA_COLORS["ai"],
    slider_color=WA_COLORS["ai"],
    #--主要按鈕 (翻譯)
    button_primary_background_fill=WA_COLORS["kurenai"],
    button_primary_background_fill_hover=WA_COLORS["enji"],
    button_primary_text_color="#FFFFFF",
    #--次要按鈕 (清除)
    button_secondary_background_fill=WA_COLORS["haijiro"],
    button_secondary_background_fill_hover=WA_COLORS["zouge"],
    button_secondary_text_color=WA_COLORS["sumi"],
)

#--標題用藍色，三個日文輸出框以不同傳統色的上邊框區分 (f-string 中 CSS 的大括號需寫成 {{ }})
wa_css = f"""
h1 {{ color: {WA_COLORS["ai"]} !important; }}
#casual-out {{ border-top: 4px solid {WA_COLORS["wakatake"]}; }}
#polite-out {{ border-top: 4px solid {WA_COLORS["ai"]}; }}
#business-out {{ border-top: 4px solid {WA_COLORS["edomurasaki"]}; }}
"""

with gr.Blocks(title="日語分級翻譯 (Gemini + RunnableParallel)") as demo:
    gr.Markdown("# 日語分級翻譯\n使用 LangChain `RunnableParallel` 同時將中文短文翻譯成三種程度的日文：日常普通、一般敬體、商務溝通。")

    #--上方：中文短文輸入、Temperature 滑桿與按鈕
    text_input = gr.Textbox(label="中文短文", value=DEFAULT_TEXT, lines=4)
    temperature = gr.Slider(0.0, 1.0, value=0.7, step=0.1, label="Temperature")
    with gr.Row():
        clear_btn = gr.ClearButton(value="清除")
        submit_btn = gr.Button("翻譯", variant="primary")

    #--下方：三種程度的日文翻譯並排 (elem_id 對應 wa_css 的上邊框顏色)
    with gr.Row():
        casual_out = gr.Textbox(label="日常普通（常體）", lines=6, elem_id="casual-out")
        polite_out = gr.Textbox(label="一般敬體（です・ます）", lines=6, elem_id="polite-out")
        business_out = gr.Textbox(label="商務溝通（敬語）", lines=6, elem_id="business-out")

    #--「清除」按鈕一次清空輸入與三個輸出框
    clear_btn.add([text_input, casual_out, polite_out, business_out])
    #--按「翻譯」或在輸入框按 Enter 都會觸發翻譯
    outputs = [casual_out, polite_out, business_out]
    submit_btn.click(translate, inputs=[text_input, temperature], outputs=outputs)
    text_input.submit(translate, inputs=[text_input, temperature], outputs=outputs)


if __name__ == "__main__":
    #--Gradio 6 起 theme / css 改由 launch() 傳入
    demo.launch(theme=wa_theme, css=wa_css)
