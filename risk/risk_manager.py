class RiskManager:
    def __init__(self, stop_loss_pct):
        """
        風控模組
        :param stop_loss_pct: 停損百分比，例如 0.1 代表跌 10% 停損
        """
        self.stop_loss_pct = stop_loss_pct

    def check_stop_loss(self, current_holdings, current_prices):
        """
        檢查持股是否觸發停損
        :param current_holdings: dict, 目前持有部位 {stock_id: {'shares': 1000, 'avg_cost': 100.0}}
        :param current_prices: dict, 當天最新價格 {stock_id: price}
        :return: list, 需要清倉停損的股票清單
        """
        stop_loss_list = []
        for stock_id, pos in current_holdings.items():
            if stock_id in current_prices:
                current_price = current_prices[stock_id]
                avg_cost = pos['avg_cost']
                
                # 計算未實現損益率
                pnl_pct = (current_price - avg_cost) / avg_cost
                
                if pnl_pct <= -self.stop_loss_pct:
                    stop_loss_list.append(stock_id)
                    
        return stop_loss_list
