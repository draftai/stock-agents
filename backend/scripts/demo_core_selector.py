"""
核心选股模块演示脚本
使用模拟数据展示功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core_stock_selector import CoreStockSelector, StockInfo
from stock_selector_config import (
    StockSelectorConfig, 
    ConfigTemplates, 
    print_config_summary
)
from datetime import datetime

def create_mock_stocks():
    """创建模拟股票数据"""
    return [
        StockInfo(
            symbol='AAPL',
            name='Apple Inc.',
            market_cap=3000_000_000_000,  # 3000亿美元
            sector='Information Technology',
            industry='Consumer Electronics',
            current_price=185.50,
            ma_200=175.20,
            ttm_net_income=95_000_000_000,
            ttm_free_cash_flow=85_000_000_000,
            revenue_growth_3y=0.185,  # 18.5%
            avg_roe_3y=0.162,  # 16.2%
            avg_roic_3y=0.128,  # 12.8%
            satisfied_rules=['R1.0', 'R2.0', 'R3.0', 'R4.0', 'R5.0', 'R6.0', 'R7.0'],
            rule_details={'R1.0': True, 'R2.0': True, 'R3.0': True, 'R4.0': True, 
                         'R5.0': True, 'R6.0': True, 'R7.0': True}
        ),
        StockInfo(
            symbol='MSFT',
            name='Microsoft Corporation',
            market_cap=2800_000_000_000,  # 2800亿美元
            sector='Information Technology',
            industry='Software',
            current_price=375.80,
            ma_200=350.40,
            ttm_net_income=85_000_000_000,
            ttm_free_cash_flow=75_000_000_000,
            revenue_growth_3y=0.165,  # 16.5%
            avg_roe_3y=0.175,  # 17.5%
            avg_roic_3y=0.135,  # 13.5%
            satisfied_rules=['R1.0', 'R2.0', 'R3.0', 'R4.0', 'R5.0', 'R6.0', 'R7.0'],
            rule_details={'R1.0': True, 'R2.0': True, 'R3.0': True, 'R4.0': True, 
                         'R5.0': True, 'R6.0': True, 'R7.0': True}
        ),
        StockInfo(
            symbol='GOOGL',
            name='Alphabet Inc.',
            market_cap=1800_000_000_000,  # 1800亿美元
            sector='Communication Services',
            industry='Internet Content & Information',
            current_price=145.20,
            ma_200=140.80,
            ttm_net_income=75_000_000_000,
            ttm_free_cash_flow=65_000_000_000,
            revenue_growth_3y=0.155,  # 15.5%
            avg_roe_3y=0.168,  # 16.8%
            avg_roic_3y=0.142,  # 14.2%
            satisfied_rules=['R1.0', 'R2.0', 'R3.0', 'R4.0', 'R5.0', 'R6.0', 'R7.0'],
            rule_details={'R1.0': True, 'R2.0': True, 'R3.0': True, 'R4.0': True, 
                         'R5.0': True, 'R6.0': True, 'R7.0': True}
        ),
        StockInfo(
            symbol='AMZN',
            name='Amazon.com Inc.',
            market_cap=1600_000_000_000,  # 1600亿美元
            sector='Consumer Discretionary',
            industry='Internet Retail',
            current_price=155.30,
            ma_200=150.10,
            ttm_net_income=25_000_000_000,
            ttm_free_cash_flow=35_000_000_000,
            revenue_growth_3y=0.175,  # 17.5%
            avg_roe_3y=0.145,  # 14.5%
            avg_roic_3y=0.118,  # 11.8%
            satisfied_rules=['R1.0', 'R2.0', 'R3.0', 'R4.0', 'R5.0', 'R6.0', 'R7.0'],
            rule_details={'R1.0': True, 'R2.0': True, 'R3.0': True, 'R4.0': True, 
                         'R5.0': True, 'R6.0': True, 'R7.0': True}
        ),
        StockInfo(
            symbol='NVDA',
            name='NVIDIA Corporation',
            market_cap=1200_000_000_000,  # 1200亿美元
            sector='Information Technology',
            industry='Semiconductors',
            current_price=485.20,
            ma_200=420.50,
            ttm_net_income=35_000_000_000,
            ttm_free_cash_flow=30_000_000_000,
            revenue_growth_3y=0.225,  # 22.5%
            avg_roe_3y=0.185,  # 18.5%
            avg_roic_3y=0.165,  # 16.5%
            satisfied_rules=['R1.0', 'R2.0', 'R3.0', 'R4.0', 'R5.0', 'R6.0', 'R7.0'],
            rule_details={'R1.0': True, 'R2.0': True, 'R3.0': True, 'R4.0': True, 
                         'R5.0': True, 'R6.0': True, 'R7.0': True}
        )
    ]

def demo_default_config():
    """演示默认配置"""
    print("🎯 演示1: 默认配置筛选")
    print("=" * 50)
    
    config = StockSelectorConfig()
    selector = CoreStockSelector(config)
    mock_stocks = create_mock_stocks()
    
    print_config_summary(config)
    
    # 生成报告
    report = selector.generate_report(mock_stocks)
    print(report)
    
    # 导出CSV
    selector.export_to_csv(mock_stocks, "demo_default_results.csv")
    print("✅ 结果已导出到 demo_default_results.csv")

def demo_conservative_config():
    """演示保守型配置"""
    print("\n🎯 演示2: 保守型配置筛选")
    print("=" * 50)
    
    config = ConfigTemplates.conservative()
    selector = CoreStockSelector(config)
    mock_stocks = create_mock_stocks()
    
    print_config_summary(config)
    
    # 生成报告
    report = selector.generate_report(mock_stocks)
    print(report)
    
    # 导出CSV
    selector.export_to_csv(mock_stocks, "demo_conservative_results.csv")
    print("✅ 结果已导出到 demo_conservative_results.csv")

def demo_tech_focused_config():
    """演示科技股专注配置"""
    print("\n🎯 演示3: 科技股专注配置筛选")
    print("=" * 50)
    
    config = ConfigTemplates.tech_focused()
    selector = CoreStockSelector(config)
    mock_stocks = create_mock_stocks()
    
    print_config_summary(config)
    
    # 生成报告
    report = selector.generate_report(mock_stocks)
    print(report)
    
    # 导出CSV
    selector.export_to_csv(mock_stocks, "demo_tech_focused_results.csv")
    print("✅ 结果已导出到 demo_tech_focused_results.csv")

def demo_custom_config():
    """演示自定义配置"""
    print("\n🎯 演示4: 自定义配置筛选")
    print("=" * 50)
    
    # 创建自定义配置
    custom_config = StockSelectorConfig(
        MARKET_CAP_THRESHOLD=1500_000_000_000,  # 1500亿美元
        REVENUE_GROWTH_THRESHOLD=0.20,  # 20%
        ROE_THRESHOLD=0.18,  # 18%
        ROIC_THRESHOLD=0.12,  # 12%
        ENABLE_TECHNICAL_FILTER=True
    )
    
    selector = CoreStockSelector(custom_config)
    mock_stocks = create_mock_stocks()
    
    print_config_summary(custom_config)
    
    # 生成报告
    report = selector.generate_report(mock_stocks)
    print(report)
    
    # 导出CSV
    selector.export_to_csv(mock_stocks, "demo_custom_results.csv")
    print("✅ 结果已导出到 demo_custom_results.csv")

def main():
    """主演示函数"""
    print("🚀 核心选股模块功能演示")
    print("=" * 60)
    print("本演示使用模拟数据展示模块功能")
    print("在实际使用中，模块会从yfinance获取实时数据")
    print("=" * 60)
    
    try:
        # 运行各种演示
        demo_default_config()
        demo_conservative_config()
        demo_tech_focused_config()
        demo_custom_config()
        
        print("\n🎉 所有演示完成！")
        print("\n📁 生成的文件:")
        print("   - demo_default_results.csv")
        print("   - demo_conservative_results.csv")
        print("   - demo_tech_focused_results.csv")
        print("   - demo_custom_results.csv")
        
    except Exception as e:
        print(f"❌ 演示过程中出现错误: {e}")

if __name__ == "__main__":
    main() 