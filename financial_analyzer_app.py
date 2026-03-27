
import os
import json
import yfinance as yf
import google.generativeai as genai
import pandas as pd

# --- 安全性提醒 & API 金鑰設定 ---
# 建議從環境變數讀取 API 金鑰
try:
    api_key = os.environ['GOOGLE_API_KEY']
    if not api_key:
        raise KeyError
    genai.configure(api_key=api_key)
except KeyError:
    print("錯誤：請設定 GOOGLE_API_KEY 環境變數。")
    exit()

# --- 輔助函式 ---
def format_dataframe_for_gemini(df: pd.DataFrame):
    """將 pandas DataFrame 轉換為適合 Gemini 處理的 JSON 字串。"""
    if df.empty:
        return json.dumps({"error": "未找到數據或該公司不提供此報表。"})
    # 將 DataFrame 索引轉換為欄位，並轉換為 JSON
    df_reset = df.reset_index()
    # 將日期時間格式化
    for col in df_reset.columns:
        if pd.api.types.is_datetime64_any_dtype(df_reset[col]):
            df_reset[col] = df_reset[col].dt.strftime('%Y-%m-%d')
    return df_reset.to_json(orient='records', indent=4)

# --- 步驟 1: 定義你的工具 (Python 函式) ---

def get_income_statement(ticker_symbol: str):
    """根據股票代碼獲取年度損益表。"""
    print(f"--- 正在呼叫 get_income_statement，參數: {ticker_symbol} ---")
    try:
        ticker = yf.Ticker(ticker_symbol)
        income_stmt = ticker.income_stmt
        return format_dataframe_for_gemini(income_stmt)
    except Exception as e:
        return json.dumps({"error": f"獲取損益表時發生錯誤: {str(e)}"})

def get_balance_sheet(ticker_symbol: str):
    """根據股票代碼獲取年度資產負債表。"""
    print(f"--- 正在呼叫 get_balance_sheet，參數: {ticker_symbol} ---")
    try:
        ticker = yf.Ticker(ticker_symbol)
        balance_sheet = ticker.balance_sheet
        return format_dataframe_for_gemini(balance_sheet)
    except Exception as e:
        return json.dumps({"error": f"獲取資產負債表時發生錯誤: {str(e)}"})

def get_cash_flow(ticker_symbol: str):
    """根據股票代碼獲取年度現金流量表。"""
    print(f"--- 正在呼叫 get_cash_flow，參數: {ticker_symbol} ---")
    try:
        ticker = yf.Ticker(ticker_symbol)
        cash_flow = ticker.cash_flow
        return format_dataframe_for_gemini(cash_flow)
    except Exception as e:
        return json.dumps({"error": f"獲取現金流量表時發生錯誤: {str(e)}"})

def get_company_info(ticker_symbol: str):
    """根據股票代碼獲取公司摘要資訊和關鍵財務比率。"""
    print(f"--- 正在呼叫 get_company_info，參數: {ticker_symbol} ---")
    try:
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info
        # 篩選一些關鍵資訊以避免資訊過載
        key_info = {
            "longName": info.get("longName"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "longBusinessSummary": info.get("longBusinessSummary"),
            "marketCap": info.get("marketCap"),
            "trailingPE": info.get("trailingPE"),
            "forwardPE": info.get("forwardPE"),
            "debtToEquity": info.get("debtToEquity"),
            "returnOnEquity": info.get("returnOnEquity"),
            "totalRevenue": info.get("totalRevenue"),
            "revenueGrowth": info.get("revenueGrowth"),
        }
        return json.dumps(key_info, indent=4)
    except Exception as e:
        return json.dumps({"error": f"獲取公司資訊時發生錯誤: {str(e)}"})

# --- 步驟 2: 用 OpenAPI 格式描述你的工具 ---

# 建立一個工具函式庫，方便管理
function_library = {
    "get_income_statement": get_income_statement,
    "get_balance_sheet": get_balance_sheet,
    "get_cash_flow": get_cash_flow,
    "get_company_info": get_company_info,
}

# 為每個函式建立 Function Declaration
declarations = [
    {
        "name": "get_income_statement",
        "description": "根據股票代碼 (ticker symbol) 獲取公司的年度損益表。",
        "parameters": {
            "type": "OBJECT",
            "properties": {"ticker_symbol": {"type": "STRING", "description": "公司的股票代碼, 例如 'NVDA' 或 'TSLA'"}},
            "required": ["ticker_symbol"]
        }
    },
    {
        "name": "get_balance_sheet",
        "description": "根據股票代碼 (ticker symbol) 獲取公司的年度資產負債表。",
        "parameters": {
            "type": "OBJECT",
            "properties": {"ticker_symbol": {"type": "STRING", "description": "公司的股票代碼, 例如 'AAPL' 或 'MSFT'"}},
            "required": ["ticker_symbol"]
        }
    },
    {
        "name": "get_cash_flow",
        "description": "根據股票代碼 (ticker symbol) 獲取公司的年度現金流量表。",
        "parameters": {
            "type": "OBJECT",
            "properties": {"ticker_symbol": {"type": "STRING", "description": "公司的股票代碼, 例如 'GOOGL'"}},
            "required": ["ticker_symbol"]
        }
    },
    {
        "name": "get_company_info",
        "description": "根據股票代碼 (ticker symbol) 獲取公司的業務摘要、市值和關鍵財務比率。",
        "parameters": {
            "type": "OBJECT",
            "properties": {"ticker_symbol": {"type": "STRING", "description": "公司的股票代碼"}},
            "required": ["ticker_symbol"]
        }
    }
]

# --- 步驟 3: 設定 Gemini 模型並開始互動 ---

model = genai.GenerativeModel(model_name='gemini-2.5-flash', tools=declarations)
chat = model.start_chat(enable_automatic_function_calling=True)

print("你好！我是您的財報分析助理。")
print("您可以問我關於公司的財報問題，例如：")
print("- '顯示蘋果 (AAPL) 的損益表'")
print("- 'TSLA 的資產負債表如何？'")
print("- '我想看 NVDA 的現金流量'")
print("- '介紹一下微軟 (MSFT)'")
print("輸入 'exit' 來結束對話。")
print("-" * 30)

while True:
    prompt = input("你：")
    if prompt.lower() == 'exit':
        print("感謝使用，再見！")
        break

    try:
        response = chat.send_message(prompt)
        
        # 自動函式呼叫 (enable_automatic_function_calling=True) 會自動處理大部分流程
        # 我們只需要檢查最後的回應是否包含 Gemini 的文字回覆
        if response.text:
            print(f"Gemini：{response.text}")
        else:
            # 如果模型在呼叫函式後沒有生成文字，可以給一個提示
            print("Gemini：我已經為您取得了資料，請問需要我做什麼分析嗎？")

    except Exception as e:
        print(f"發生錯誤：{e}")
    
    print("-" * 30)
