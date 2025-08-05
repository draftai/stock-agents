"""
运行核心选股模块的示例脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core_stock_selector import CoreStockSelector
import logging

def main():
    """主函数"""
    # 设置日志级别
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # 创建选股器实例
    selector = CoreStockSelector()
    
    # 定义要筛选的股票列表
    # 这里包含了一些大型科技股作为示例
    symbols = [
        # 科技巨头
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA',
        
        # 其他科技公司
        'NFLX', 'ADBE', 'CRM', 'ORCL', 'INTC', 'AMD', 'QCOM', 'AVGO', 'TXN',
        'MU', 'ADI', 'KLAC', 'LRCX', 'ASML', 'TSM', 'NVDA', 'AMD',
        
        # 通信服务
        'T', 'VZ', 'TMUS', 'CMCSA', 'CHTR', 'DISH',
        
        # 非必需消费品（科技驱动）
        'TSLA', 'NKE', 'SBUX', 'HD', 'LOW', 'TJX', 'MAR', 'BKNG'
    ]
    
    print("🚀 开始执行核心观察池筛选...")
    print(f"📊 将筛选 {len(symbols)} 只股票")
    print("=" * 60)
    
    try:
        # 执行筛选
        core_watchlist = selector.filter_stocks(symbols)
        
        # 生成报告
        report = selector.generate_report(core_watchlist)
        print(report)
        
        # 导出到CSV
        csv_filename = "core_watchlist_results.csv"
        selector.export_to_csv(core_watchlist, csv_filename)
        
        print(f"\n✅ 筛选完成！结果已保存到 {csv_filename}")
        
        # 显示统计信息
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
        
    except Exception as e:
        print(f"❌ 筛选过程中出现错误: {e}")
        logging.error(f"筛选失败: {e}", exc_info=True)


if __name__ == "__main__":
    main() 