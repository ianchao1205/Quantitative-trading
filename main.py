import sys
import os
import matplotlib.pyplot as plt

# 確保可以 import 子模組
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings
from data.data_loader import StockDataLoader
from indicator.fundamental import FundamentalIndicators
from strategy.factor_strategy import MultiFactorStrategy
from portfolio.allocator import EqualWeightAllocator
from risk.risk_manager import RiskManager
from execution.simulator import ExecutionSimulator
from backtest.engine import BacktestEngine

def main():
    print("--- 0050 財報因子回測系統啟動 ---")
    
    # 1. 初始化資料載入器並獲取 0050 成分股
    dl = StockDataLoader()
    tickers = dl.get_0050_constituents()
    
    # 2. 計算財報與技術因子
    indicator = FundamentalIndicators(dl)
    factor_df = indicator.calculate_factors(tickers, settings.START_DATE, settings.END_DATE)
    
    if factor_df.empty:
        print("沒有足夠的因子資料，請檢查網路連線或 FinMind API 狀態。")
        return
        
    # 3. 準備日線價格資料給回測引擎
    price_df = dl.get_stock_prices(tickers)
    
    if price_df.empty:
        print("沒有足夠的價格資料。")
        return

    # 4. 初始化策略、資金、風控與執行模組
    strategy = MultiFactorStrategy(weights=settings.FACTOR_WEIGHTS, top_n=settings.TOP_N)
    allocator = EqualWeightAllocator(top_n=settings.TOP_N)
    risk_manager = RiskManager(stop_loss_pct=settings.STOP_LOSS_PCT)
    simulator = ExecutionSimulator()
    
    # 5. 初始化並執行回測引擎
    engine = BacktestEngine(
        initial_capital=settings.INITIAL_CAPITAL,
        rebalance_days=settings.REBALANCE_DAYS,
        strategy=strategy,
        allocator=allocator,
        risk_manager=risk_manager,
        simulator=simulator,
        factor_df=factor_df,
        price_df=price_df
    )
    
    engine.run()
    
    # 6. 取得結果與績效指標
    history_df, trades_df, metrics = engine.get_results()
    
    print("\n--- 回測績效報告 ---")
    for k, v in metrics.items():
        if 'Ratio' in k or 'Drawdown' in k or 'Volatility' in k:
            print(f"{k}: {v:.4f}")
        else:
            print(f"{k}: {v:.2%}")
            
    # 7. 繪製權益曲線
    if not history_df.empty:
        plt.figure(figsize=(12, 6))
        plt.plot(history_df.index, history_df['equity'], label='Strategy Equity')
        plt.title('0050 Fundamental Factor Strategy Backtest')
        plt.xlabel('Date')
        plt.ylabel('Equity (TWD)')
        plt.legend()
        plt.grid(True)
        
        output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'equity_curve.png')
        plt.savefig(output_file)
        print(f"\n權益曲線已儲存至: {output_file}")
        
if __name__ == "__main__":
    main()
