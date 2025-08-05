# test_refactored_system.py
"""
测试重构后的系统
"""

import os
import sys
import traceback
from datetime import datetime, timedelta
from dataclasses import dataclass
from typing import List

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath('.'))

def test_imports():
    """测试所有模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        # 测试配置模块
        from config import settings
        print("✅ 配置模块导入成功")
        
        # 测试数据模型
        from src.data_models import Trade, TradeDatabase
        print("✅ 数据模型导入成功")
        
        # 测试股票代码映射
        from src.ticker_mapper import TickerMapper
        print("✅ 股票代码映射导入成功")
        
        # 测试增强的数据同步器
        from src.data_sync import EnhancedDataSyncer
        print("✅ 增强数据同步器导入成功")
        
        # 测试增强的交易分析器
        from src.trade_analyzer import EnhancedTradeAnalyzer
        print("✅ 增强交易分析器导入成功")
        
        # 测试增强的AI分析器
        from src.enhanced_ai_analyzer import EnhancedAIAnalyzer
        print("✅ 增强AI分析器导入成功")
        
        # 测试主程序
        from src.main import AITradingMirror
        print("✅ 主程序导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        traceback.print_exc()
        return False

def test_data_models():
    """测试数据模型"""
    print("\n🔍 测试数据模型...")
    
    try:
        from src.data_models import Trade, TradeDatabase
        
        # 创建测试交易
        test_trade = Trade(
            code="HK.00700",
            stock_name="腾讯控股",
            instrument_type="STOCK",
            description="买入腾讯控股",
            pnl=1000.0,
            pnl_percent=5.0,
            holding_days=30,
            open_date="2024-01-01",
            close_date="2024-01-31",
            quantity=100,
            avg_price=400.0
        )
        
        print(f"✅ 创建测试交易: {test_trade.description}")
        
        # 测试转换为字典
        trade_dict = test_trade.to_dict()
        print(f"✅ 转换为字典: {len(trade_dict)} 个字段")
        
        # 测试数据库操作
        db = TradeDatabase(":memory:")  # 使用内存数据库
        db.ensure_database_exists()
        print("✅ 数据库创建成功")
        
        # 保存交易
        db.save_trade(test_trade)
        print("✅ 保存交易成功")
        
        # 获取所有交易
        trades = db.get_all_trades()
        print(f"✅ 获取交易: {len(trades)} 笔")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据模型测试失败: {e}")
        traceback.print_exc()
        return False

def test_ticker_mapper():
    """测试股票代码映射"""
    print("\n🔍 测试股票代码映射...")
    
    try:
        from src.ticker_mapper import TickerMapper
        
        mapper = TickerMapper()
        
        # 测试香港股票映射
        hk_codes = ["HK.00700", "HK.00005", "HK.00941"]
        for code in hk_codes:
            yahoo_code = mapper.get_yahoo_code(code)
            print(f"✅ {code} -> {yahoo_code}")
        
        # 测试美国股票映射
        us_codes = ["US.AAPL", "US.GOOGL", "US.TSLA"]
        for code in us_codes:
            yahoo_code = mapper.get_yahoo_code(code)
            print(f"✅ {code} -> {yahoo_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ 股票代码映射测试失败: {e}")
        traceback.print_exc()
        return False

def test_trade_analyzer():
    """测试交易分析器"""
    print("\n🔍 测试交易分析器...")
    
    try:
        from src.trade_analyzer import EnhancedTradeAnalyzer
        from src.data_models import Trade
        
        # 创建测试数据
        test_trades = [
            Trade(
                code="HK.00700",
                stock_name="腾讯控股",
                instrument_type="STOCK",
                description="买入腾讯控股",
                pnl=1000.0,
                pnl_percent=5.0,
                holding_days=30,
                open_date="2024-01-01",
                close_date="2024-01-31",
                quantity=100,
                avg_price=400.0
            ),
            Trade(
                code="HK.00005",
                stock_name="汇丰控股",
                instrument_type="STOCK",
                description="买入汇丰控股",
                pnl=-500.0,
                pnl_percent=-2.5,
                holding_days=15,
                open_date="2024-02-01",
                close_date="2024-02-16",
                quantity=200,
                avg_price=60.0
            )
        ]
        
        analyzer = EnhancedTradeAnalyzer()
        
        # 测试表现摘要
        summary = analyzer.calculate_performance_summary(test_trades)
        print(f"✅ 表现摘要: {summary['total_trades']} 笔交易")
        
        # 测试交易模式
        patterns = analyzer.get_trading_patterns(test_trades)
        print(f"✅ 交易模式分析完成")
        
        # 测试风险指标
        risk_metrics = analyzer.get_risk_metrics(test_trades)
        print(f"✅ 风险指标计算完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 交易分析器测试失败: {e}")
        traceback.print_exc()
        return False

def test_configuration():
    """测试配置"""
    print("\n🔍 测试配置...")
    
    try:
        from config import settings
        
        # 测试基本配置
        print(f"✅ 富途主机: {settings.FUTU_HOST}")
        print(f"✅ 富途端口: {settings.FUTU_PORT}")
        print(f"✅ 数据存储路径: {settings.DATA_STORAGE_PATH}")
        print(f"✅ 缓存目录: {settings.CACHE_DIR}")
        print(f"✅ LLM 提供商: {settings.LLM_PROVIDER}")
        
        # 检查目录是否存在
        import os
        if os.path.exists(settings.CACHE_DIR):
            print(f"✅ 缓存目录已创建")
        
        if os.path.exists(os.path.dirname(settings.DATA_STORAGE_PATH)):
            print(f"✅ 数据目录已创建")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 开始测试重构后的系统\n")
    
    tests = [
        test_imports,
        test_configuration,
        test_data_models,
        test_ticker_mapper,
        test_trade_analyzer,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ 测试异常: {e}")
            failed += 1
    
    print(f"\n📊 测试结果:")
    print(f"✅ 通过: {passed}")
    print(f"❌ 失败: {failed}")
    print(f"📈 成功率: {passed / (passed + failed) * 100:.1f}%")
    
    if failed == 0:
        print("\n🎉 所有测试都通过了！系统重构成功！")
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查问题。")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 