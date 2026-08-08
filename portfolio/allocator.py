class EqualWeightAllocator:
    def __init__(self, top_n):
        """
        等權重資金分配器
        :param top_n: 預期持有的股票數量 (用以決定每檔股票佔比)
        """
        self.top_n = top_n

    def allocate(self, selected_stocks):
        """
        計算目標權重
        :param selected_stocks: list, 建議買入的股票清單
        :return: dict, {stock_id: target_weight}
        """
        if not selected_stocks:
            return {}
            
        # 如果選出來的股票少於 top_n，我們還是以 top_n 來分母，這樣不會因為少檔數重壓
        # 或者是均分在選出來的檔數上，這裡採用均分在選出檔數上
        weight = 1.0 / len(selected_stocks)
        
        target_weights = {stock: weight for stock in selected_stocks}
        return target_weights
