import os

# 基本設定
START_DATE = "2000-01-01"
END_DATE = "2023-12-31"
INITIAL_CAPITAL = 1000000.0  # 初始資金一百萬

# 資料相關
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "cache")
os.makedirs(DATA_DIR, exist_ok=True)

# 策略與因子權重設定 (可自由調整比例)
# 數值代表該因子的權重，正數表示該數值越大越好(如 ROE, MoM, YoY)，負數表示越小越好(如 PE, PB, PS)
# 例如：看重 ROE 和低本益比，則給予它們較高的絕對值權重
FACTOR_WEIGHTS = {
    "P/B": -0.15,   # 股價淨值比 (越低越好，所以為負)
    "P/E": -0.20,   # 本益比 (越低越好)
    "P/S": -0.10,   # 股價營收比 (越低越好)
    "MoM": 0.15,    # 月營收月增率 (越高越好)
    "YoY": 0.20,    # 月營收年增率 (越高越好)
    "ROE": 0.20     # 股東權益報酬率 (越高越好)
}

# 換股設定 (可自由調整天數)
REBALANCE_DAYS = 20  # 每 20 個交易日換股一次

# 投資組合設定
TOP_N = 10  # 每次選取得分最高的 10 檔股票等權重買入

# 風控設定
STOP_LOSS_PCT = 0.10  # 單檔停損 10%
