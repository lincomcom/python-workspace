import yfinance as yf
import sys
import time
from requests.exceptions import ConnectionError
from datetime import datetime, timedelta
import pandas as pd

def calculate_pe_ratio(stock_symbol, retries=3, delay=2):
    try:
        # 將台股代碼轉換為 yfinance 格式 (e.g., 2330 -> 2330.TW)
        if not stock_symbol.endswith('.TW'):
            stock_symbol = f"{stock_symbol}.TW"
        
        # 設置 yfinance 的 Ticker 物件
        stock = yf.Ticker(stock_symbol)
        
        # 嘗試多次取得資料
        for attempt in range(retries):
            try:
                # 取得最新股價
                current_price = stock.history(period='1d')['Close'].iloc[-1]
                
                # 取得每股盈餘 (EPS)
                info = stock.info
                eps = info.get('trailingEps')
                
                if eps is None or eps == 0:
                    return f"無法取得 {stock_symbol} 的 EPS 資料或 EPS 為 0"
                
                # 計算本益比
                pe_ratio = current_price / eps
                
                return {
                    '股票代碼': stock_symbol,
                    '當前股價': round(current_price, 2),
                    '每股盈餘': round(eps, 2),
                    '本益比': round(pe_ratio, 2)
                }
            
            except ConnectionError as ce:
                if attempt < retries - 1:
                    print(f"連線失敗，重試 {attempt + 1}/{retries}...")
                    time.sleep(delay)
                    continue
                return f"連線失敗: {str(ce)}"
            except Exception as e:
                return f"計算本益比時發生錯誤: {str(e)}"
    
    except Exception as e:
        return f"初始化股票資料時發生錯誤: {str(e)}"

def get_last_trading_day(date_str):
    """Find the last trading day on or before the given date (skip weekends)."""
    date = pd.to_datetime(date_str)
    # If the date is a Saturday (5) or Sunday (6), move to Friday
    if date.weekday() >= 5:
        date = date - timedelta(days=date.weekday() - 4)
    return date.strftime('%Y-%m-%d')

def calculate_quarterly_pe_ratio(stock_symbol, year=2024, retries=3, delay=2):
    try:
        # 將台股代碼轉換為 yfinance 格式 (e.g., 2330 -> 2330.TW)
        if not stock_symbol.endswith('.TW'):
            stock_symbol = f"{stock_symbol}.TW"
        
        # 設置 yfinance 的 Ticker 物件
        stock = yf.Ticker(stock_symbol)
        
        # 定義季末日期（2024 年每季最後交易日）
        quarter_ends = [
            f"{year}-03-31",  # Q1
            f"{year}-06-30",  # Q2
            f"{year}-09-30",  # Q3
            f"{year}-12-31"   # Q4
        ]
        
        results = []
        
        for q_end in quarter_ends:
            # 取得該季末最後交易日
            q_end_trading = get_last_trading_day(q_end)
            
            for attempt in range(retries):
                try:
                    # 取得季末收盤股價（使用最後交易日）
                    history = stock.history(start=q_end_trading, end=(pd.to_datetime(q_end_trading) + timedelta(days=1)).strftime('%Y-%m-%d'))
                    if history.empty:
                        results.append({
                            '季度': q_end,
                            '錯誤': f"無法取得 {stock_symbol} 在 {q_end_trading} 的股價資料"
                        })
                        break
                    
                    close_price = history['Close'].iloc[-1]
                    
                    # 取得 TTM EPS（過去四季的 EPS 總和）
                    quarterly_financials = stock.quarterly_financials
                    eps_ttm = 0
                    quarter_count = 0
                    for date in quarterly_financials.columns:
                        if date <= pd.to_datetime(q_end):
                            eps = quarterly_financials[date].get('Diluted EPS', None)
                            if eps is not None:
                                eps_ttm += eps
                                quarter_count += 1
                            if quarter_count == 4:
                                break
                    
                    if quarter_count < 4 or eps_ttm == 0:
                        results.append({
                            '季度': q_end,
                            '錯誤': f"無法取得 {stock_symbol} 在 {q_end} 的完整 TTM EPS 資料"
                        })
                        break
                    
                    # 計算本益比
                    pe_ratio = close_price / eps_ttm
                    
                    results.append({
                        '季度': q_end,
                        '收盤股價': round(close_price, 2),
                        'TTM EPS': round(eps_ttm, 2),
                        '本益比': round(pe_ratio, 2)
                    })
                    break
                
                except ConnectionError as ce:
                    if attempt < retries - 1:
                        print(f"連線失敗，重試 {attempt + 1}/{retries}...")
                        time.sleep(delay)
                        continue
                    results.append({
                        '季度': q_end,
                        '錯誤': f"連線失敗: {str(ce)}"
                    })
                    break
                except Exception as e:
                    results.append({
                        '季度': q_end,
                        '錯誤': f"計算本益比時發生錯誤: {str(e)}"
                    })
                    break
        
        return results
    
    except Exception as e:
        return f"初始化股票資料時發生錯誤: {str(e)}"

def main():
    # 預設股票代碼為台積電 (2330)，或從命令列參數取得
    stock_code = '2330'  # 預設值
    if len(sys.argv) > 1:
        stock_code = sys.argv[1]
    
    results = calculate_quarterly_pe_ratio(stock_code)
    
    if isinstance(results, str):
        print(results)
    else:
        for result in results:
            print(f"\n季度: {result['季度']}")
            if '錯誤' in result:
                print(f"錯誤: {result['錯誤']}")
            else:
                print(f"收盤股價: {result['收盤股價']}")
                print(f"TTM EPS: {result['TTM EPS']}")
                print(f"本益比: {result['本益比']}")

if __name__ == "__main__":
    main()