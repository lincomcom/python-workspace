
import os
import google.generativeai as genai
import json

# --- 安全性提醒 ---
# 務必使用安全的方式 (如環境變數、金鑰管理服務) 來管理你的 API 金鑰
# 不要直接將金鑰寫在程式碼中
# GOOGLE_API_KEY = "YOUR_API_KEY" 
# genai.configure(api_key=GOOGLE_API_KEY)

# 建議從環境變數讀取
try:
    api_key = os.environ['GOOGLE_API_KEY']
    genai.configure(api_key=api_key)
except KeyError:
    print("錯誤：請設定 GOOGLE_API_KEY 環境變數。")
    exit()


# --- 第 1 步：定義你的工具 (Python 函式) ---

def get_stock_price(ticker_symbol: str):
    """
    一個模擬的函式，用來獲取股票價格。
    在真實世界中，這裡會呼叫一個真正的股票 API。
    """
    print(f"--- 正在呼叫 get_stock_price 函式，參數為: {ticker_symbol} ---")
    if ticker_symbol == "GOOG":
        return json.dumps({"company": "Google", "ticker": "GOOG", "price": 3400.50})
    elif ticker_symbol == "AAPL":
        return json.dumps({"company": "Apple", "ticker": "AAPL", "price": 195.80})
    else:
        return json.dumps({"error": "找不到該股票代碼"})

# --- 第 2 步：用 OpenAPI 格式描述你的工具 ---

# 這是 Function Declaration，告訴 Gemini 我們的工具是什麼
get_stock_price_declaration = {
    "name": "get_stock_price",
    "description": "根據股票代碼 (ticker symbol) 獲取最新的股票價格。",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "ticker_symbol": {
                "type": "STRING",
                "description": "股票的代碼，例如 'GOOG' 代表 Google。"
            }
        },
        "required": ["ticker_symbol"]
    }
}

# --- 第 3 步：設定 Gemini 模型 ---

# 將我們的工具和模型整合
tools = [get_stock_price_declaration]
model = genai.GenerativeModel(model_name='gemini-2.5-flash', tools=tools)
chat = model.start_chat()

print("你好！我是一個可以幫你查詢股價的助理。")
print("你可以問我 'GOOG 的股價是多少？' 或 '幫我查一下 AAPL 的價格'")
print("輸入 'exit' 來結束對話。")
print("-" * 20)

# --- 第 4-6 步：與 Gemini 互動循環 ---

while True:
    prompt = input("你：")
    if prompt.lower() == 'exit':
        break

    # 將使用者的問題發送給模型
    response = chat.send_message(prompt)
    
    try:
        # 檢查模型是否決定要呼叫函式
        function_call = response.candidates[0].content.parts[0].function_call
        
        # 如果 Gemini 決定呼叫我們的函式
        if function_call.name == "get_stock_price":
            # 解析參數
            ticker = function_call.args['ticker_symbol']
            
            # 實際執行函式
            api_response = get_stock_price(ticker)
            
            # 將函式的執行結果回傳給模型
            response = chat.send_message(
                genai.types.Part(
                    function_response={
                        "name": "get_stock_price",
                        "response": {"content": api_response}
                    }
                )
            )
        
        # 輸出 Gemini 根據函式結果生成的最終回覆
        print(f"Gemini：{response.text}")

    except (AttributeError, IndexError):
        # 如果模型沒有呼叫函式，直接輸出它的回覆
        print(f"Gemini：{response.text}")
    
    print("-" * 20)
