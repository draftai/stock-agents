# config/settings.py

"""
配置文件，包含了 AI 投资魔镜应用的所有设置。
"""

import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 富途 OpenD API 连接设置
FUTU_HOST = '127.0.0.1'
FUTU_PORT = 11111

# 富途 OpenD 安全认证
# 注意：为了简化MVP，我们现在使用手动认证方式
# 在生产环境中，你应该考虑使用更安全的认证方法
FUTU_SECURITY = {
    'unlock_password': None,  # 如果你设置了解锁密码，在这里配置
    'trade_password': None,   # 如果你设置了交易密码，在这里配置
}

# 数据存储配置
DATA_STORAGE_PATH = os.path.join(PROJECT_ROOT, 'data', 'trading_data.db')
DATA_BACKUP_PATH = os.path.join(PROJECT_ROOT, 'data', 'backup')

# 确保数据目录存在
os.makedirs(os.path.dirname(DATA_STORAGE_PATH), exist_ok=True)
os.makedirs(DATA_BACKUP_PATH, exist_ok=True)

# CSV 导出配置（用于兼容性）
CSV_EXPORT_PATH = os.path.join(PROJECT_ROOT, 'data', 'exports')
os.makedirs(CSV_EXPORT_PATH, exist_ok=True)

# 缓存配置
CACHE_DIR = os.path.join(PROJECT_ROOT, 'cache')
CACHE_EXPIRY_HOURS = 24  # 缓存过期时间（小时）
os.makedirs(CACHE_DIR, exist_ok=True)

# AI 和 LLM 配置
LLM_PROVIDER = 'gemini'  # 或者 'openai', 'claude' 等
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
CLAUDE_API_KEY = os.environ.get('CLAUDE_API_KEY')

# Gemini 配置
GEMINI_MODEL = 'gemini-2.5-flash'
GEMINI_TEMPERATURE = 0.7
GEMINI_MAX_TOKENS = 327680

# OpenAI 配置
OPENAI_MODEL = 'gpt-4o-mini'
OPENAI_TEMPERATURE = 0.7
OPENAI_MAX_TOKENS = 163840

# 数据同步配置
SYNC_BATCH_SIZE = 1000  # 每批处理的交易数量
SYNC_RETRY_COUNT = 3    # 重试次数
SYNC_RETRY_DELAY = 5    # 重试间隔（秒）
SYNC_TIMEOUT = 30       # 请求超时时间（秒）

# 股票代码映射配置
TICKER_MAPPING_CACHE_SIZE = 10000  # 缓存大小
TICKER_MAPPING_API_TIMEOUT = 10    # API 超时时间（秒）

# 技术分析配置
TECHNICAL_ANALYSIS_PERIOD = 252  # 技术分析的数据周期（天）
RSI_PERIOD = 14                  # RSI 计算周期
MACD_FAST = 12                   # MACD 快线周期
MACD_SLOW = 26                   # MACD 慢线周期
MACD_SIGNAL = 9                  # MACD 信号线周期

# 日志配置
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE_PATH = os.path.join(PROJECT_ROOT, 'logs', 'app.log')
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

# 确保日志目录存在
os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)

# Web 应用配置
WEB_HOST = '127.0.0.1'
WEB_PORT = 5000
WEB_DEBUG = True
WEB_SECRET_KEY = os.environ.get('WEB_SECRET_KEY', 'dev-secret-key-change-in-production')

# 数据验证配置
DATA_VALIDATION_RULES = {
    'max_pnl_threshold': 1000000,      # 最大盈亏阈值
    'max_holding_days': 365,           # 最大持仓天数
    'min_trade_amount': 0.01,          # 最小交易金额
    'valid_instruments': ['STOCK', 'OPTION', 'FUTURE', 'WARRANT']  # 有效的工具类型
}

# 性能监控配置
PERFORMANCE_MONITORING = {
    'enable_metrics': True,
    'metrics_interval': 300,  # 5分钟
    'alert_threshold': {
        'cpu_usage': 80,      # CPU使用率阈值
        'memory_usage': 85,   # 内存使用率阈值
        'api_response_time': 5  # API响应时间阈值（秒）
    }
}

# 风险控制配置
RISK_CONTROL = {
    'enable_risk_check': True,
    'max_position_size': 0.1,      # 最大仓位（占总资产比例）
    'max_daily_trades': 50,        # 每日最大交易数
    'stop_loss_threshold': 0.05,   # 止损阈值
    'take_profit_threshold': 0.15  # 止盈阈值
}

# 开发环境配置
DEVELOPMENT = {
    'debug_mode': True,
    'mock_data': False,      # 是否使用模拟数据
    'test_mode': False,      # 是否为测试模式
    'verbose_logging': True  # 详细日志
}

# 生产环境配置
PRODUCTION = {
    'debug_mode': False,
    'mock_data': False,
    'test_mode': False,
    'verbose_logging': False,
    'ssl_enabled': True,
    'backup_frequency': 'daily'  # 备份频率
}

# 根据环境变量选择配置
ENV = os.environ.get('TRADING_ENV', 'development').lower()
if ENV == 'production':
    CURRENT_CONFIG = PRODUCTION
else:
    CURRENT_CONFIG = DEVELOPMENT

# 应用当前配置
DEBUG_MODE = CURRENT_CONFIG['debug_mode']
MOCK_DATA = CURRENT_CONFIG['mock_data']
TEST_MODE = CURRENT_CONFIG['test_mode']
VERBOSE_LOGGING = CURRENT_CONFIG['verbose_logging']

