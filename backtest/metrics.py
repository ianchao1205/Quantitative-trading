import numpy as np

class BacktestMetrics:
    def __init__(self, history_df):
        """
        :param history_df: 包含 ['equity'] 欄位的 DataFrame，index 為 date
        """
        self.history = history_df

    def calculate(self):
        if self.history.empty:
            return {}

        equity = self.history['equity']
        
        # 總報酬率 Total Return
        total_return = (equity.iloc[-1] / equity.iloc[0]) - 1
        
        # 年化報酬率 CAGR (假設一年 252 個交易日)
        days = (self.history.index[-1] - self.history.index[0]).days
        years = days / 365.25
        if years > 0:
            cagr = (equity.iloc[-1] / equity.iloc[0]) ** (1 / years) - 1
        else:
            cagr = total_return
            
        # 每日報酬率
        daily_returns = equity.pct_change().dropna()
        
        # 年化波動率
        volatility = daily_returns.std() * np.sqrt(252)
        
        # 夏普值 Sharpe Ratio (假設無風險利率 1%)
        risk_free_rate = 0.01
        if volatility > 0:
            sharpe_ratio = (cagr - risk_free_rate) / volatility
        else:
            sharpe_ratio = 0
            
        # 最大回撤 Maximum Drawdown (MDD)
        rolling_max = equity.cummax()
        drawdowns = (equity - rolling_max) / rolling_max
        mdd = drawdowns.min()
        
        return {
            'Total Return': total_return,
            'CAGR': cagr,
            'Volatility': volatility,
            'Sharpe Ratio': sharpe_ratio,
            'Max Drawdown': mdd
        }
