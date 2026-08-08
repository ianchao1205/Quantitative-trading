import pandas as pd

class MultiFactorStrategy:
    def __init__(self, weights, top_n=10):
        """
        初始化多因子策略
        :param weights: dict, 因子權重設定，例如 {"P/E": -0.2, "ROE": 0.5}
        :param top_n: int, 選取前 N 檔股票
        """
        self.weights = weights
        self.top_n = top_n

    def generate_signals(self, current_date, factor_df):
        """
        給定當天日期與因子資料，計算各檔股票的分數並選出 Top N。
        :param current_date: datetime, 當前日期
        :param factor_df: pd.DataFrame, 包含所有因子與日期的 multi-index DataFrame
        :return: list, 建議買入/持有的股票清單
        """
        # 篩選當天的資料
        try:
            day_data = factor_df.xs(current_date, level='date').copy()
        except KeyError:
            # 當天可能沒有資料 (例如假日，或是資料缺失)
            return []

        if day_data.empty:
            return []

        # 為了公平計算分數，需要將因子標準化 (Z-Score)
        # 對於缺失值我們填補截面中位數
        score_series = pd.Series(0, index=day_data.index)
        
        for factor, weight in self.weights.items():
            if factor in day_data.columns:
                # 取得因子數值
                col_data = day_data[factor].copy()
                
                # 處理極端值 (Winsorize) - 將上下 5% 替換掉
                lower = col_data.quantile(0.05)
                upper = col_data.quantile(0.95)
                col_data = col_data.clip(lower=lower, upper=upper)
                
                # 填補缺失值為中位數
                col_data = col_data.fillna(col_data.median())
                
                # 截面標準化 (Z-score)
                mean = col_data.mean()
                std = col_data.std()
                if std > 0:
                    z_score = (col_data - mean) / std
                else:
                    z_score = col_data - mean
                    
                # 乘上權重並累加到總分
                score_series += z_score * weight
                
        # 根據總分排序 (由高到低)
        day_data['Total_Score'] = score_series
        ranked_stocks = day_data.sort_values(by='Total_Score', ascending=False)
        
        # 選出前 N 檔股票
        selected_stocks = ranked_stocks.head(self.top_n).index.tolist()
        return selected_stocks
