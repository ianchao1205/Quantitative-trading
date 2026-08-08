import pandas as pd
from .metrics import BacktestMetrics

class BacktestEngine:
    def __init__(self, initial_capital, rebalance_days, strategy, allocator, risk_manager, simulator, factor_df, price_df):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.rebalance_days = rebalance_days
        self.strategy = strategy
        self.allocator = allocator
        self.risk_manager = risk_manager
        self.simulator = simulator
        self.factor_df = factor_df
        
        # 準備價格資料的 lookup table，加速回測
        # price_df 需要 pivot 成 index=date, columns=stock_id
        if 'stock_id' in price_df.columns:
            price_df['date'] = pd.to_datetime(price_df['date'])
            self.price_table = price_df.pivot(index='date', columns='stock_id', values='close')
        else:
            self.price_table = price_df
            self.price_table.index = pd.to_datetime(self.price_table.index)
            
        self.trading_days = self.price_table.index.sort_values().unique()
        self.holdings = {} # {stock_id: {'shares': 1000, 'avg_cost': 100}}
        self.history = [] # 紀錄每日權益
        self.trade_logs = []
        
    def _get_current_prices(self, date):
        if date in self.price_table.index:
            return self.price_table.loc[date].dropna().to_dict()
        return {}

    def _calculate_equity(self, current_prices):
        equity = self.cash
        for stock, pos in self.holdings.items():
            if stock in current_prices:
                equity += pos['shares'] * current_prices[stock]
            else:
                # 若當日無報價，以上次均價或最後報價計算 (簡化起見用 avg_cost)
                equity += pos['shares'] * pos['avg_cost']
        return equity

    def run(self):
        print(f"Starting backtest from {self.trading_days[0].date()} to {self.trading_days[-1].date()}")
        days_since_rebalance = 0
        
        for i, current_date in enumerate(self.trading_days):
            current_prices = self._get_current_prices(current_date)
            if not current_prices:
                continue
                
            # 1. 每日風控檢查 (停損)
            stop_loss_list = self.risk_manager.check_stop_loss(self.holdings, current_prices)
            if stop_loss_list:
                self.holdings, self.cash, trades = self.simulator.execute_stop_loss(
                    stop_loss_list, self.holdings, current_prices, self.cash
                )
                for t in trades:
                    t['date'] = current_date
                    self.trade_logs.append(t)
            
            # 2. 檢查是否需要換股
            if days_since_rebalance == 0 or i == 0:
                total_equity = self._calculate_equity(current_prices)
                
                # 取得策略訊號
                selected_stocks = self.strategy.generate_signals(current_date, self.factor_df)
                
                # 計算目標權重
                target_weights = self.allocator.allocate(selected_stocks)
                
                # 執行換股
                self.holdings, self.cash, trades = self.simulator.execute_rebalance(
                    self.holdings, target_weights, current_prices, total_equity, self.cash
                )
                
                for t in trades:
                    t['date'] = current_date
                    self.trade_logs.append(t)
                    
            days_since_rebalance = (days_since_rebalance + 1) % self.rebalance_days
            
            # 3. 結算當日權益
            daily_equity = self._calculate_equity(current_prices)
            self.history.append({
                'date': current_date,
                'equity': daily_equity,
                'cash': self.cash
            })
            
        print("Backtest completed.")
        
    def get_results(self):
        history_df = pd.DataFrame(self.history)
        history_df.set_index('date', inplace=True)
        trades_df = pd.DataFrame(self.trade_logs)
        metrics = BacktestMetrics(history_df).calculate()
        return history_df, trades_df, metrics
