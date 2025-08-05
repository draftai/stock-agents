"""
高级核心选股模块运行脚本
支持多种配置模板和自定义参数
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core_stock_selector import CoreStockSelector
from stock_selector_config import (
    StockSelectorConfig, 
    ConfigTemplates, 
    load_config_from_file, 
    save_config_to_file, 
    print_config_summary
)
import logging
import argparse
from datetime import datetime

def load_stock_symbols_from_file(filename: str) -> list:
    """从文件加载股票代码列表"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            symbols = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        return symbols
    except FileNotFoundError:
        print(f"❌ 文件 {filename} 不存在")
        return []

def save_stock_symbols_to_file(symbols: list, filename: str):
    """保存股票代码列表到文件"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            for symbol in symbols:
                f.write(f"{symbol}\n")
        print(f"✅ 股票代码列表已保存到 {filename}")
    except Exception as e:
        print(f"❌ 保存股票代码列表失败: {e}")

def get_default_symbols() -> list:
    """获取默认股票代码列表"""
    return [
        # 科技巨头
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA',
        
        # 其他科技公司
        'NFLX', 'ADBE', 'CRM', 'ORCL', 'INTC', 'AMD', 'QCOM', 'AVGO', 'TXN',
        'MU', 'ADI', 'KLAC', 'LRCX', 'ASML', 'TSM',
        
        # 通信服务
        'T', 'VZ', 'TMUS', 'CMCSA', 'CHTR', 'DISH',
        
        # 非必需消费品（科技驱动）
        'NKE', 'SBUX', 'HD', 'LOW', 'TJX', 'MAR', 'BKNG'
    ]

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='核心观察池筛选器')
    parser.add_argument('--config', '-c', type=str, help='配置文件路径')
    parser.add_argument('--template', '-t', type=str, 
                       choices=['default', 'conservative', 'aggressive', 'tech_focused', 'growth_focused'],
                       default='default', help='配置模板')
    parser.add_argument('--symbols', '-s', type=str, help='股票代码文件路径')
    parser.add_argument('--output', '-o', type=str, default='core_watchlist_results.csv', 
                       help='输出CSV文件名')
    parser.add_argument('--save-config', type=str, help='保存当前配置到文件')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    
    args = parser.parse_args()
    
    # 设置日志级别
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # 加载配置
    config = None
    if args.config:
        config = load_config_from_file(args.config)
        print(f"📋 从文件加载配置: {args.config}")
    else:
        # 使用模板配置
        if args.template == 'default':
            from stock_selector_config import DEFAULT_CONFIG
            config = DEFAULT_CONFIG
        elif args.template == 'conservative':
            config = ConfigTemplates.conservative()
        elif args.template == 'aggressive':
            config = ConfigTemplates.aggressive()
        elif args.template == 'tech_focused':
            config = ConfigTemplates.tech_focused()
        elif args.template == 'growth_focused':
            config = ConfigTemplates.growth_focused()
        
        print(f"📋 使用配置模板: {args.template}")
    
    # 打印配置摘要
    print_config_summary(config)
    
    # 保存配置（如果指定）
    if args.save_config:
        save_config_to_file(config, args.save_config)
    
    # 加载股票代码
    if args.symbols:
        symbols = load_stock_symbols_from_file(args.symbols)
        if not symbols:
            print("❌ 无法加载股票代码，使用默认列表")
            symbols = get_default_symbols()
    else:
        symbols = get_default_symbols()
    
    print(f"📊 将筛选 {len(symbols)} 只股票")
    print("=" * 60)
    
    # 创建选股器
    selector = CoreStockSelector(config)
    
    try:
        # 执行筛选
        start_time = datetime.now()
        core_watchlist = selector.filter_stocks(symbols)
        end_time = datetime.now()
        
        # 生成报告
        if config.GENERATE_REPORT:
            report = selector.generate_report(core_watchlist)
            print(report)
        
        # 导出到CSV
        if config.EXPORT_CSV:
            selector.export_to_csv(core_watchlist, args.output)
        
        # 显示统计信息
        print(f"\n⏱️  筛选耗时: {(end_time - start_time).total_seconds():.1f}秒")
        print(f"✅ 筛选完成！结果已保存到 {args.output}")
        
        if core_watchlist:
            print(f"\n📈 筛选统计:")
            print(f"   - 总筛选股票数: {len(symbols)}")
            print(f"   - 符合条件股票数: {len(core_watchlist)}")
            print(f"   - 通过率: {len(core_watchlist)/len(symbols)*100:.1f}%")
            
            # 按行业统计
            sectors = {}
            for stock in core_watchlist:
                sector = stock.sector
                sectors[sector] = sectors.get(sector, 0) + 1
            
            print(f"\n🏭 按行业分布:")
            for sector, count in sorted(sectors.items(), key=lambda x: x[1], reverse=True):
                print(f"   - {sector}: {count} 只")
            
            # 显示前5只股票
            print(f"\n🏆 前5只股票:")
            for i, stock in enumerate(core_watchlist[:5], 1):
                print(f"   {i}. {stock.symbol} - {stock.name} (${stock.market_cap/1e9:.1f}B)")
        else:
            print("❌ 未找到符合条件的股票")
        
    except Exception as e:
        print(f"❌ 筛选过程中出现错误: {e}")
        logging.error(f"筛选失败: {e}", exc_info=True)

if __name__ == "__main__":
    main() 