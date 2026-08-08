class ExecutionSimulator:
    def __init__(self, commission_rate=0.001425, tax_rate=0.003):
        """
        模擬下單執行
        :param commission_rate: 手續費率 (預設台股 0.1425%)
        :param tax_rate: 交易稅率 (預設台股 0.3%)
        """
        self.commission_rate = commission_rate
        self.tax_rate = tax_rate

    def execute_rebalance(self, current_holdings, target_weights, current_prices, total_equity, cash):
        """
        執行換股操作，計算買賣股數並更新持股與現金
        :param current_holdings: dict, 目前持有部位 {stock_id: {'shares': 1000, 'avg_cost': 100.0}}
        :param target_weights: dict, 目標權重 {stock_id: target_weight}
        :param current_prices: dict, 當天最新價格 {stock_id: price}
        :param total_equity: float, 總權益 (用來計算目標分配金額)
        :param cash: float, 目前現金
        :return: (new_holdings, new_cash, trades)
        """
        new_holdings = dict(current_holdings)
        new_cash = cash
        trades = []
        
        # 1. 賣出不再存在於目標權重中的股票，或減碼
        for stock_id, pos in list(new_holdings.items()):
            current_shares = pos['shares']
            if stock_id not in current_prices:
                continue # 沒報價無法交易
                
            price = current_prices[stock_id]
            
            target_weight = target_weights.get(stock_id, 0.0)
            target_value = total_equity * target_weight
            target_shares = int(target_value / price)
            
            if target_shares < current_shares:
                # 賣出
                sell_shares = current_shares - target_shares
                trade_value = sell_shares * price
                fee = trade_value * self.commission_rate
                tax = trade_value * self.tax_rate
                
                new_cash += (trade_value - fee - tax)
                trades.append({'stock_id': stock_id, 'action': 'SELL', 'shares': sell_shares, 'price': price, 'fee': fee, 'tax': tax})
                
                if target_shares == 0:
                    del new_holdings[stock_id]
                else:
                    new_holdings[stock_id]['shares'] = target_shares
                    # 賣出不改變平均成本

        # 2. 買入新增的股票或加碼
        for stock_id, target_weight in target_weights.items():
            if stock_id not in current_prices:
                continue
                
            price = current_prices[stock_id]
            target_value = total_equity * target_weight
            target_shares = int(target_value / price)
            
            current_shares = new_holdings.get(stock_id, {}).get('shares', 0)
            
            if target_shares > current_shares:
                # 買入
                buy_shares = target_shares - current_shares
                trade_value = buy_shares * price
                fee = trade_value * self.commission_rate
                
                # 檢查現金是否足夠 (留點容錯空間)
                if new_cash >= (trade_value + fee):
                    new_cash -= (trade_value + fee)
                    
                    if stock_id not in new_holdings:
                        new_holdings[stock_id] = {'shares': buy_shares, 'avg_cost': price}
                    else:
                        old_shares = new_holdings[stock_id]['shares']
                        old_cost = new_holdings[stock_id]['avg_cost']
                        new_holdings[stock_id]['shares'] += buy_shares
                        new_holdings[stock_id]['avg_cost'] = (old_shares * old_cost + buy_shares * price) / new_holdings[stock_id]['shares']
                        
                    trades.append({'stock_id': stock_id, 'action': 'BUY', 'shares': buy_shares, 'price': price, 'fee': fee, 'tax': 0})
        
        return new_holdings, new_cash, trades

    def execute_stop_loss(self, stop_loss_list, current_holdings, current_prices, cash):
        """
        執行停損操作
        """
        new_holdings = dict(current_holdings)
        new_cash = cash
        trades = []
        
        for stock_id in stop_loss_list:
            if stock_id in new_holdings and stock_id in current_prices:
                shares = new_holdings[stock_id]['shares']
                price = current_prices[stock_id]
                
                trade_value = shares * price
                fee = trade_value * self.commission_rate
                tax = trade_value * self.tax_rate
                
                new_cash += (trade_value - fee - tax)
                trades.append({'stock_id': stock_id, 'action': 'STOP_LOSS_SELL', 'shares': shares, 'price': price, 'fee': fee, 'tax': tax})
                
                del new_holdings[stock_id]
                
        return new_holdings, new_cash, trades
