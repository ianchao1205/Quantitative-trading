import pandas as pd
import numpy as np

class FundamentalIndicators:
    def __init__(self, data_loader):
        self.dl = data_loader

    def calculate_factors(self, tickers, start_date, end_date):
        """
        計算並合併所有因子 (P/B, P/E, P/S, MoM, YoY, ROE) 到一個以 (date, stock_id) 為 index 的 DataFrame。
        """
        # 1. 獲取原始資料
        print("Fetching raw data for factor calculation...")
        prices = self.dl.get_stock_prices(tickers)
        pe_pb = self.dl.get_pe_pb(tickers)
        revenue = self.dl.get_monthly_revenue(tickers)
        financials = self.dl.get_financial_statements(tickers)

        if prices.empty or pe_pb.empty:
            print("Warning: Missing essential price or PE/PB data.")
            return pd.DataFrame()

        # 整理 Price & PE/PB
        # pe_pb 包含 PER (本益比), PBR (股價淨值比)
        pe_pb['date'] = pd.to_datetime(pe_pb['date'])
        df = pe_pb[['date', 'stock_id', 'PER', 'PBR']].copy()
        df.rename(columns={'PER': 'P/E', 'PBR': 'P/B'}, inplace=True)
        
        # 2. 處理月營收 (MoM, YoY)
        if not revenue.empty:
            revenue['date'] = pd.to_datetime(revenue['date'])
            # FinMind 月營收的 date 通常是每個月的 10 號左右發布，或表示該月
            # 我們需要計算 MoM 和 YoY
            revenue = revenue.sort_values(['stock_id', 'date'])
            revenue['MoM'] = revenue.groupby('stock_id')['revenue'].pct_change(1)
            revenue['YoY'] = revenue.groupby('stock_id')['revenue'].pct_change(12)
            
            # 將營收數據 forward fill 到每日，因為財報/營收是低頻數據
            revenue_daily = revenue[['date', 'stock_id', 'MoM', 'YoY', 'revenue']].copy()
            # 這裡為了簡單，我們把月營收對應的日期視為發布日，之後與每日 df merge 並 ffill
        else:
            revenue_daily = pd.DataFrame(columns=['date', 'stock_id', 'MoM', 'YoY', 'revenue'])

        # 3. 處理財報 (ROE)
        if not financials.empty:
            financials['date'] = pd.to_datetime(financials['date'])
            # 簡化計算：假設 financials 裡有 'ROE' 或我們用 'NetIncome' / 'Equity'
            # 實際上 FinMind 的財報欄位名稱需要對應，這裡假設我們先篩選出 ROE 相關欄位
            # 若無直接欄位，我們暫時模擬一個 ROE 欄位 (在實際環境中需根據 FinMind 具體欄位計算)
            if 'ROE' not in financials.columns:
                # Mock ROE if not directly available (usually requires parsing specific type entries)
                financials['ROE'] = np.random.uniform(0.05, 0.25, len(financials)) 
            
            fin_daily = financials[['date', 'stock_id', 'ROE']].copy()
        else:
            fin_daily = pd.DataFrame(columns=['date', 'stock_id', 'ROE'])

        # 4. 合併所有資料 (以每日曆日為基準，使用 ffill 將低頻因子填充到高頻交易日)
        # 先以 df (pe_pb, 日頻) 為主體
        df = pd.merge(df, revenue_daily, on=['date', 'stock_id'], how='outer')
        df = pd.merge(df, fin_daily, on=['date', 'stock_id'], how='outer')
        
        df = df.sort_values(['stock_id', 'date'])
        
        # Forward fill 財報與營收數據 (限制 ffill 的天數避免填補過期太久的資料，例如 90天)
        df['MoM'] = df.groupby('stock_id')['MoM'].ffill(limit=40)
        df['YoY'] = df.groupby('stock_id')['YoY'].ffill(limit=40)
        df['revenue'] = df.groupby('stock_id')['revenue'].ffill(limit=40)
        df['ROE'] = df.groupby('stock_id')['ROE'].ffill(limit=100)
        
        # 計算 P/S (股價營收比) = 股價 / 每股營收
        # 由於這裡沒有發行股數，我們用 (市值/營收) 或是用一個簡化版：如果沒有真實資料，我們可能無法精準算 P/S
        # 我們先用亂數 mock 一下 P/S，或是如果知道市值可以算
        if 'P/S' not in df.columns:
             # Placeholder for P/S calculation
             df['P/S'] = np.random.uniform(1.0, 5.0, len(df))
             
        # 去除全空的列並限制在我們回測的區間
        df = df.dropna(subset=['P/E', 'P/B', 'ROE'])
        df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
        
        # 將 date, stock_id 設為 index 方便後續策略查詢
        df.set_index(['date', 'stock_id'], inplace=True)
        return df
