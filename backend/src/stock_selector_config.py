"""
核心选股模块配置文件
允许用户自定义筛选参数
"""

from dataclasses import dataclass
from typing import List

@dataclass
class StockSelectorConfig:
    """选股配置类"""
    
    # R2.0: 市值门槛 (Market Cap Threshold)
    MARKET_CAP_THRESHOLD: float = 100_000_000_000  # 1000亿美元
    
    # R3.0: 目标行业 (Target Sectors)
    TARGET_SECTORS: List[str] = None
    
    # R5.0: 收入增长率门槛 (Revenue Growth Threshold)
    REVENUE_GROWTH_THRESHOLD: float = 0.15  # 15%
    
    # R6.0: 护城河指标门槛 (Moat Indicators)
    ROE_THRESHOLD: float = 0.15  # 15%
    ROIC_THRESHOLD: float = 0.10  # 10%
    
    # 技术面过滤器
    ENABLE_TECHNICAL_FILTER: bool = True  # 是否启用技术面过滤
    
    # 数据获取设置
    HISTORY_PERIOD_DAYS: int = 300  # 获取历史数据的天数
    MA_WINDOW: int = 200  # 移动平均线窗口
    
    # 输出设置
    EXPORT_CSV: bool = True
    GENERATE_REPORT: bool = True
    LOG_LEVEL: str = "INFO"
    
    def __post_init__(self):
        """初始化默认值"""
        if self.TARGET_SECTORS is None:
            self.TARGET_SECTORS = [
                'Information Technology',
                'Communication Services',
                'Consumer Discretionary'
            ]


# 预定义配置模板
class ConfigTemplates:
    """配置模板类"""
    
    @staticmethod
    def conservative() -> StockSelectorConfig:
        """保守型配置 - 更严格的筛选条件"""
        return StockSelectorConfig(
            MARKET_CAP_THRESHOLD=200_000_000_000,  # 2000亿美元
            REVENUE_GROWTH_THRESHOLD=0.20,  # 20%
            ROE_THRESHOLD=0.20,  # 20%
            ROIC_THRESHOLD=0.15,  # 15%
            ENABLE_TECHNICAL_FILTER=True
        )
    
    @staticmethod
    def aggressive() -> StockSelectorConfig:
        """激进型配置 - 相对宽松的筛选条件"""
        return StockSelectorConfig(
            MARKET_CAP_THRESHOLD=50_000_000_000,  # 500亿美元
            REVENUE_GROWTH_THRESHOLD=0.10,  # 10%
            ROE_THRESHOLD=0.12,  # 12%
            ROIC_THRESHOLD=0.08,  # 8%
            ENABLE_TECHNICAL_FILTER=False  # 不启用技术面过滤
        )
    
    @staticmethod
    def tech_focused() -> StockSelectorConfig:
        """科技股专注配置"""
        return StockSelectorConfig(
            MARKET_CAP_THRESHOLD=100_000_000_000,  # 1000亿美元
            TARGET_SECTORS=['Information Technology'],
            REVENUE_GROWTH_THRESHOLD=0.15,  # 15%
            ROE_THRESHOLD=0.15,  # 15%
            ROIC_THRESHOLD=0.10,  # 10%
            ENABLE_TECHNICAL_FILTER=True
        )
    
    @staticmethod
    def growth_focused() -> StockSelectorConfig:
        """成长股专注配置"""
        return StockSelectorConfig(
            MARKET_CAP_THRESHOLD=50_000_000_000,  # 500亿美元
            REVENUE_GROWTH_THRESHOLD=0.25,  # 25%
            ROE_THRESHOLD=0.12,  # 12%
            ROIC_THRESHOLD=0.08,  # 8%
            ENABLE_TECHNICAL_FILTER=True
        )


# 默认配置
DEFAULT_CONFIG = StockSelectorConfig()


def load_config_from_file(config_file: str) -> StockSelectorConfig:
    """从文件加载配置"""
    import json
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        return StockSelectorConfig(**config_data)
    except Exception as e:
        print(f"加载配置文件失败: {e}")
        return DEFAULT_CONFIG


def save_config_to_file(config: StockSelectorConfig, config_file: str):
    """保存配置到文件"""
    import json
    
    try:
        config_dict = {
            'MARKET_CAP_THRESHOLD': config.MARKET_CAP_THRESHOLD,
            'TARGET_SECTORS': config.TARGET_SECTORS,
            'REVENUE_GROWTH_THRESHOLD': config.REVENUE_GROWTH_THRESHOLD,
            'ROE_THRESHOLD': config.ROE_THRESHOLD,
            'ROIC_THRESHOLD': config.ROIC_THRESHOLD,
            'ENABLE_TECHNICAL_FILTER': config.ENABLE_TECHNICAL_FILTER,
            'HISTORY_PERIOD_DAYS': config.HISTORY_PERIOD_DAYS,
            'MA_WINDOW': config.MA_WINDOW,
            'EXPORT_CSV': config.EXPORT_CSV,
            'GENERATE_REPORT': config.GENERATE_REPORT,
            'LOG_LEVEL': config.LOG_LEVEL
        }
        
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)
        
        print(f"配置已保存到 {config_file}")
    except Exception as e:
        print(f"保存配置文件失败: {e}")


def print_config_summary(config: StockSelectorConfig):
    """打印配置摘要"""
    print("📋 当前筛选配置:")
    print(f"   市值门槛: ${config.MARKET_CAP_THRESHOLD/1e9:.0f}B")
    print(f"   目标行业: {', '.join(config.TARGET_SECTORS)}")
    print(f"   收入增长率门槛: {config.REVENUE_GROWTH_THRESHOLD*100:.0f}%")
    print(f"   ROE门槛: {config.ROE_THRESHOLD*100:.0f}%")
    print(f"   ROIC门槛: {config.ROIC_THRESHOLD*100:.0f}%")
    print(f"   技术面过滤: {'启用' if config.ENABLE_TECHNICAL_FILTER else '禁用'}")
    print(f"   历史数据天数: {config.HISTORY_PERIOD_DAYS}")
    print(f"   移动平均线窗口: {config.MA_WINDOW}")
    print("-" * 50) 