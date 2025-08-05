# src/main.py

import logging
import sys
from datetime import datetime
from typing import List, Dict, Any

# 导入新的增强模块
from src.futu_connector import FutuConnector
from src.data_sync import EnhancedDataSyncer
from src.trade_analyzer import EnhancedTradeAnalyzer
from src.enhanced_ai_analyzer import EnhancedAIAnalyzer
from src.ticker_mapper import TickerMapper

from config import settings

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class AITradingMirror:
    """AI投资魔镜主程序"""
    
    def __init__(self):
        """初始化主程序"""
        self.futu_connector = FutuConnector()
        self.data_syncer = EnhancedDataSyncer(self.futu_connector)
        self.trade_analyzer = EnhancedTradeAnalyzer()
        self.ai_analyzer = EnhancedAIAnalyzer()
        self.ticker_mapper = TickerMapper()
        
        logger.info("AI投资魔镜初始化完成")
    
    def sync_data(self, years: int = 1, incremental: bool = True) -> Dict[str, Any]:
        """
        同步交易数据
        
        Args:
            years (int): 同步数据的年数
            incremental (bool): 是否增量同步
            
        Returns:
            Dict[str, Any]: 同步结果
        """
        logger.info(f"开始同步数据：{years} 年，增量同步：{incremental}")
        
        try:
            # 同步数据
            result = self.data_syncer.sync_deals_history(years=years, incremental=incremental)
            
            # 验证数据完整性
            validation_result = self.data_syncer.validate_data_integrity()
            
            # 获取同步状态
            sync_status = self.data_syncer.get_sync_status()
            
            return {
                'sync_result': result,
                'validation': validation_result,
                'status': sync_status,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"数据同步失败: {e}")
            return {'error': str(e)}
    
    def analyze_performance(self) -> Dict[str, Any]:
        """
        分析交易表现
        
        Returns:
            Dict[str, Any]: 分析结果
        """
        logger.info("开始分析交易表现")
        
        try:
            # 获取所有交易记录
            trades = self.trade_analyzer.load_all_trades()
            
            if not trades:
                return {'error': '没有交易数据'}
            
            # 计算表现摘要
            performance_summary = self.trade_analyzer.calculate_performance_summary(trades)
            
            # 分析交易模式
            trading_patterns = self.trade_analyzer.get_trading_patterns(trades)
            
            # 计算风险指标
            risk_metrics = self.trade_analyzer.get_risk_metrics(trades)
            
            return {
                'performance_summary': performance_summary,
                'trading_patterns': trading_patterns,
                'risk_metrics': risk_metrics,
                'trades_count': len(trades),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"交易表现分析失败: {e}")
            return {'error': str(e)}
    
    def analyze_trades_with_ai(self, limit: int = 10) -> Dict[str, Any]:
        """
        使用AI分析交易
        
        Args:
            limit (int): 分析的交易数量限制
            
        Returns:
            Dict[str, Any]: AI分析结果
        """
        logger.info(f"开始AI分析交易（限制：{limit}笔）")
        
        try:
            # 获取交易记录
            trades = self.trade_analyzer.load_all_trades()
            
            if not trades:
                return {'error': '没有交易数据'}
            
            # 限制分析数量
            if len(trades) > limit:
                trades = trades[-limit:]  # 取最近的交易
            
            # 批量分析
            analysis_results = []
            for trade in trades:
                try:
                    # 分析单笔交易
                    analysis = self.ai_analyzer.analyze_trade(trade)
                    analysis_results.append({
                        'trade_id': trade.id if hasattr(trade, 'id') else None,
                        'description': trade.description,
                        'analysis': analysis
                    })
                except Exception as e:
                    logger.warning(f"交易分析失败: {trade.description}, 错误: {e}")
                    continue
            
            # 生成综合报告
            if analysis_results:
                comprehensive_report = self.ai_analyzer.generate_comprehensive_report(trades)
                
                return {
                    'individual_analyses': analysis_results,
                    'comprehensive_report': comprehensive_report,
                    'analyzed_trades': len(analysis_results),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                return {'error': '没有成功分析的交易'}
            
        except Exception as e:
            logger.error(f"AI分析失败: {e}")
            return {'error': str(e)}
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """
        获取仪表板数据
        
        Returns:
            Dict[str, Any]: 仪表板数据
        """
        logger.info("获取仪表板数据")
        
        try:
            # 获取基本信息
            trades = self.trade_analyzer.load_all_trades()
            
            if not trades:
                return {
                    'status': 'no_data',
                    'message': '没有交易数据',
                    'timestamp': datetime.now().isoformat()
                }
            
            # 基本统计
            performance = self.trade_analyzer.calculate_performance_summary(trades)
            patterns = self.trade_analyzer.get_trading_patterns(trades)
            risk_metrics = self.trade_analyzer.get_risk_metrics(trades)
            
            # 同步状态
            sync_status = self.data_syncer.get_sync_status()
            
            return {
                'status': 'success',
                'overview': {
                    'total_trades': len(trades),
                    'total_pnl': performance.get('total_pnl', 0),
                    'win_rate': performance.get('win_rate', 'N/A'),
                    'cumulative_return': performance.get('cumulative_return', 'N/A')
                },
                'performance': performance,
                'patterns': patterns,
                'risk_metrics': risk_metrics,
                'sync_status': sync_status,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"获取仪表板数据失败: {e}")
            return {'error': str(e)}
    
    def run_full_analysis(self) -> Dict[str, Any]:
        """
        运行完整分析流程
        
        Returns:
            Dict[str, Any]: 完整分析结果
        """
        logger.info("开始完整分析流程")
        
        # 同步数据
        sync_result = self.sync_data(years=1, incremental=True)
        
        # 分析表现
        performance_result = self.analyze_performance()
        
        # AI分析
        ai_result = self.analyze_trades_with_ai(limit=5)
        
        # 获取仪表板数据
        dashboard_data = self.get_dashboard_data()
        
        return {
            'sync_result': sync_result,
            'performance_analysis': performance_result,
            'ai_analysis': ai_result,
            'dashboard_data': dashboard_data,
            'timestamp': datetime.now().isoformat()
        }

def main():
    """主函数"""
    logger.info("启动AI投资魔镜")
    
    # 创建应用实例
    app = AITradingMirror()
    
    # 运行完整分析
    result = app.run_full_analysis()
    
    # 输出结果
    print("\n=== AI投资魔镜分析结果 ===")
    
    if 'error' in result:
        print(f"错误: {result['error']}")
        return
    
    # 显示同步结果
    if 'sync_result' in result:
        sync_result = result['sync_result']
        if 'error' not in sync_result:
            print(f"数据同步成功")
            if 'status' in sync_result:
                status = sync_result['status']
                print(f"最后同步: {status.get('last_sync', 'N/A')}")
                print(f"总交易数: {status.get('total_trades', 0)}")
        else:
            print(f"数据同步失败: {sync_result['error']}")
    
    # 显示表现分析
    if 'performance_analysis' in result:
        perf = result['performance_analysis']
        if 'error' not in perf and 'performance_summary' in perf:
            summary = perf['performance_summary']
            print(f"\n=== 表现摘要 ===")
            print(f"总交易笔数: {summary.get('total_trades', 0)}")
            print(f"总盈亏: {summary.get('cumulative_return', 'N/A')}")
            print(f"胜率: {summary.get('win_rate', 'N/A')}")
            print(f"盈亏比: {summary.get('profit_loss_ratio', 'N/A')}")
            print(f"平均持仓天数: {summary.get('avg_holding_days', 'N/A')}")
        else:
            print(f"表现分析失败: {perf.get('error', '未知错误')}")
    
    # 显示AI分析
    if 'ai_analysis' in result:
        ai_result = result['ai_analysis']
        if 'error' not in ai_result and 'comprehensive_report' in ai_result:
            print(f"\n=== AI分析 ===")
            print(f"已分析交易数: {ai_result.get('analyzed_trades', 0)}")
            print("AI综合报告已生成")
        else:
            print(f"AI分析失败: {ai_result.get('error', '未知错误')}")
    
    logger.info("AI投资魔镜分析完成")

if __name__ == '__main__':
    main()