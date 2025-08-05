"""
核心选股模块测试脚本
用于验证模块功能和配置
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
import logging

def test_config_templates():
    """测试配置模板"""
    print("🧪 测试配置模板...")
    
    templates = {
        'default': StockSelectorConfig(),
        'conservative': ConfigTemplates.conservative(),
        'aggressive': ConfigTemplates.aggressive(),
        'tech_focused': ConfigTemplates.tech_focused(),
        'growth_focused': ConfigTemplates.growth_focused()
    }
    
    for name, config in templates.items():
        print(f"\n📋 {name.upper()} 配置:")
        print_config_summary(config)
    
    print("\n✅ 配置模板测试完成")

def test_single_stock():
    """测试单只股票筛选"""
    print("\n🧪 测试单只股票筛选...")
    
    # 使用默认配置
    selector = CoreStockSelector()
    
    # 测试苹果股票
    symbol = 'AAPL'
    print(f"📊 测试股票: {symbol}")
    
    try:
        stock_data = selector.get_stock_data(symbol)
        if stock_data:
            print(f"✅ 成功获取 {symbol} 数据")
            print(f"   公司名称: {stock_data['name']}")
            print(f"   市值: ${stock_data['market_cap']/1e9:.1f}B")
            print(f"   行业: {stock_data['sector']}")
            print(f"   当前价格: ${stock_data['current_price']:.2f}")
            
            # 应用筛选规则
            passed, satisfied_rules, rule_details = selector.apply_filters(stock_data)
            print(f"   筛选结果: {'通过' if passed else '未通过'}")
            print(f"   满足规则: {satisfied_rules}")
            
            # 显示规则详情
            print("   规则详情:")
            for rule_id, passed_rule in rule_details.items():
                status = "✅" if passed_rule else "❌"
                print(f"     {status} {rule_id}: {selector.RULE_DESCRIPTIONS[rule_id]}")
        else:
            print(f"❌ 无法获取 {symbol} 数据")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_multiple_stocks():
    """测试多只股票筛选"""
    print("\n🧪 测试多只股票筛选...")
    
    # 使用保守型配置
    config = ConfigTemplates.conservative()
    selector = CoreStockSelector(config)
    
    # 测试股票列表
    test_symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA']
    print(f"📊 测试股票列表: {test_symbols}")
    print_config_summary(config)
    
    try:
        # 执行筛选
        results = selector.filter_stocks(test_symbols)
        
        print(f"\n📈 筛选结果:")
        print(f"   测试股票数: {len(test_symbols)}")
        print(f"   符合条件数: {len(results)}")
        print(f"   通过率: {len(results)/len(test_symbols)*100:.1f}%")
        
        if results:
            print(f"\n🏆 符合条件的股票:")
            for i, stock in enumerate(results, 1):
                print(f"   {i}. {stock.symbol} - {stock.name}")
                print(f"      市值: ${stock.market_cap/1e9:.1f}B")
                print(f"      行业: {stock.sector}")
                print(f"      满足规则: {', '.join(stock.satisfied_rules)}")
        else:
            print("   ❌ 没有股票符合条件")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_report_generation():
    """测试报告生成"""
    print("\n🧪 测试报告生成...")
    
    # 创建模拟数据
    mock_stocks = [
        StockInfo(
            symbol='AAPL',
            name='Apple Inc.',
            market_cap=3000_000_000_000,
            sector='Information Technology',
            industry='Consumer Electronics',
            current_price=185.50,
            ma_200=175.20,
            ttm_net_income=95_000_000_000,
            ttm_free_cash_flow=85_000_000_000,
            revenue_growth_3y=0.185,
            avg_roe_3y=0.162,
            avg_roic_3y=0.128,
            satisfied_rules=['R1.0', 'R2.0', 'R3.0', 'R4.0', 'R5.0', 'R6.0', 'R7.0'],
            rule_details={'R1.0': True, 'R2.0': True, 'R3.0': True, 'R4.0': True, 
                         'R5.0': True, 'R6.0': True, 'R7.0': True}
        ),
        StockInfo(
            symbol='MSFT',
            name='Microsoft Corporation',
            market_cap=2800_000_000_000,
            sector='Information Technology',
            industry='Software',
            current_price=375.80,
            ma_200=350.40,
            ttm_net_income=85_000_000_000,
            ttm_free_cash_flow=75_000_000_000,
            revenue_growth_3y=0.165,
            avg_roe_3y=0.175,
            avg_roic_3y=0.135,
            satisfied_rules=['R1.0', 'R2.0', 'R3.0', 'R4.0', 'R5.0', 'R6.0', 'R7.0'],
            rule_details={'R1.0': True, 'R2.0': True, 'R3.0': True, 'R4.0': True, 
                         'R5.0': True, 'R6.0': True, 'R7.0': True}
        )
    ]
    
    selector = CoreStockSelector()
    
    try:
        # 生成报告
        report = selector.generate_report(mock_stocks)
        print("✅ 报告生成成功")
        print("\n📄 生成的报告预览:")
        print(report[:500] + "..." if len(report) > 500 else report)
        
        # 测试CSV导出
        csv_filename = "test_results.csv"
        selector.export_to_csv(mock_stocks, csv_filename)
        print(f"✅ CSV导出成功: {csv_filename}")
        
    except Exception as e:
        print(f"❌ 报告生成失败: {e}")

def main():
    """主测试函数"""
    print("🚀 开始核心选股模块测试")
    print("=" * 60)
    
    # 设置日志级别
    logging.basicConfig(level=logging.WARNING)  # 减少日志输出
    
    try:
        # 运行各项测试
        test_config_templates()
        test_single_stock()
        test_multiple_stocks()
        test_report_generation()
        
        print("\n🎉 所有测试完成！")
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        logging.error(f"测试失败: {e}", exc_info=True)

if __name__ == "__main__":
    main() 