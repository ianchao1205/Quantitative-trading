import os
import pandas as pd
import numpy as np
try:
    from FinMind.data import DataLoader as FinMindDataLoader
except ImportError:
    print("Warning: FinMind is not installed. Using synthetic mock data instead.")
    class FinMindDataLoader:
        def taiwan_stock_daily(self, stock_id, start_date, end_date):
            dates = pd.date_range(start=start_date, end=end_date)
            return pd.DataFrame({'date': dates, 'stock_id': str(stock_id), 'close': np.random.uniform(50, 600, len(dates))})
        def taiwan_stock_financial_statement(self, stock_id, start_date, end_date):
            dates = pd.date_range(start=start_date, end=end_date, freq='QE')
            return pd.DataFrame({'date': dates, 'stock_id': str(stock_id), 'ROE': np.random.uniform(0.05, 0.25, len(dates))})
        def taiwan_stock_month_revenue(self, stock_id, start_date, end_date):
            dates = pd.date_range(start=start_date, end=end_date, freq='ME')
            return pd.DataFrame({'date': dates, 'stock_id': str(stock_id), 'revenue': np.random.uniform(1e8, 1e10, len(dates))})
        def taiwan_stock_per_pbr_and_dividend_yield(self, stock_id, start_date, end_date):
            dates = pd.date_range(start=start_date, end=end_date)
            return pd.DataFrame({'date': dates, 'stock_id': str(stock_id), 'PER': np.random.uniform(8, 30, len(dates)), 'PBR': np.random.uniform(0.5, 5.0, len(dates))})


from config.settings import DATA_DIR, START_DATE, END_DATE

class StockDataLoader:
    def __init__(self):
        self.api = FinMindDataLoader()
        self.start_date = START_DATE
        self.end_date = END_DATE
        
    def _get_cache_path(self, filename):
        return os.path.join(DATA_DIR, filename)

    def get_0050_constituents(self):
        """獲取 0050 成分股 (這裡簡單列出一些代表性股票，或可透過 FinMind 抓取 TaiwanStockInfo)"""
        # 由於 0050 成分股會變動，簡化起見，我們先固定一份近期的 0050 名單，
        # 或是透過抓取 0050 的持股權重表來動態決定。這裡示範固定名單。
        constituents = [
            '2330', '2317', '2454', '2308', '2881', '2382', '2891', '2412', '2882', '2886',
            '2884', '2002', '1303', '1301', '2892', '2303', '3711', '5871', '2885', '1216',
            '2890', '2379', '2880', '2883', '3231', '3045', '2345', '2324', '1101', '3034',
            '1326', '2357', '2301', '2887', '6669', '2395', '2603', '3008', '2207', '1590',
            '2912', '5880', '4938', '2408', '2356', '2371', '1402', '2609', '1102', '2615'
        ]
        return constituents

    def get_stock_prices(self, tickers):
        """獲取日線價格資料"""
        cache_file = self._get_cache_path("prices.csv")
        if os.path.exists(cache_file):
            return pd.read_csv(cache_file, dtype={'stock_id': str})

        print("Downloading price data...")
        all_data = []
        for ticker in tickers:
            try:
                df = self.api.get_data(dataset='TaiwanStockPrice', data_id=ticker, start_date=self.start_date, end_date=self.end_date)
                if not df.empty:
                    all_data.append(df)
            except Exception as e:
                print(f"Error fetching price for {ticker}: {e}")
        
        if all_data:
            result = pd.concat(all_data, ignore_index=True)
            result.to_csv(cache_file, index=False)
            return result
        return pd.DataFrame()

    def get_financial_statements(self, tickers):
        """獲取綜合損益表與資產負債表 (用於計算 ROE 等)"""
        cache_file = self._get_cache_path("financials.csv")
        if os.path.exists(cache_file):
            return pd.read_csv(cache_file, dtype={'stock_id': str})

        print("Downloading financial statements...")
        # 為了抓取完整的財報，時間提早一年以確保有前一年的資料
        start_year = (pd.to_datetime(self.start_date) - pd.DateOffset(years=1)).strftime('%Y-%m-%d')
        all_data = []
        for ticker in tickers:
            try:
                df = self.api.get_data(dataset='TaiwanStockFinancialStatements', data_id=ticker, start_date=start_year, end_date=self.end_date)
                if not df.empty:
                    all_data.append(df)
            except Exception as e:
                print(f"Error fetching financials for {ticker}: {e}")
                
        if all_data:
            result = pd.concat(all_data, ignore_index=True)
            result.to_csv(cache_file, index=False)
            return result
        return pd.DataFrame()

    def get_monthly_revenue(self, tickers):
        """獲取月營收 (用於計算 MoM, YoY, P/S)"""
        cache_file = self._get_cache_path("revenue.csv")
        if os.path.exists(cache_file):
            return pd.read_csv(cache_file, dtype={'stock_id': str})

        print("Downloading monthly revenue...")
        start_year = (pd.to_datetime(self.start_date) - pd.DateOffset(years=2)).strftime('%Y-%m-%d')
        all_data = []
        for ticker in tickers:
            try:
                df = self.api.get_data(dataset='TaiwanStockMonthRevenue', data_id=ticker, start_date=start_year, end_date=self.end_date)
                if not df.empty:
                    all_data.append(df)
            except Exception as e:
                print(f"Error fetching revenue for {ticker}: {e}")
                
        if all_data:
            result = pd.concat(all_data, ignore_index=True)
            result.to_csv(cache_file, index=False)
            return result
        return pd.DataFrame()

    def get_pe_pb(self, tickers):
        """獲取本益比、股價淨值比資料表 (TaiwanStockPER)"""
        cache_file = self._get_cache_path("pe_pb.csv")
        if os.path.exists(cache_file):
            return pd.read_csv(cache_file, dtype={'stock_id': str})

        print("Downloading PE/PB data...")
        all_data = []
        for ticker in tickers:
            try:
                df = self.api.get_data(dataset='TaiwanStockPER', data_id=ticker, start_date=self.start_date, end_date=self.end_date)
                if not df.empty:
                    all_data.append(df)
            except Exception as e:
                print(f"Error fetching PE/PB for {ticker}: {e}")
                
        if all_data:
            result = pd.concat(all_data, ignore_index=True)
            result.to_csv(cache_file, index=False)
            return result
        return pd.DataFrame()
