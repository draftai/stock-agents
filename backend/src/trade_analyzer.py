# src/trade_analyzer.py

import pandas as pd
from typing import List, Dict, Any, Optional
import logging

from src.data_models import Trade, TradeDatabase
from config import settings

logger = logging.getLogger(__name__)

class EnhancedTradeAnalyzer:
    """增强的交易分析器"""
    
    def __init__(self):
        """初始化分析器"""
        self.db = TradeDatabase(settings.DATA_STORAGE_PATH)
        logger.info("EnhancedTradeAnalyzer initialized.")
    
    def load_all_trades(self) -> List[Trade]:
        """
        从数据库加载所有交易记录
        
        Returns:
            List[Trade]: 交易记录列表
        """
        try:
            return self.db.get_all_trades()
        except Exception as e:
            logger.error(f"加载交易记录失败: {e}")
            return []
    
    def get_trade_by_id(self, trade_id: int) -> Optional[Trade]:
        """
        根据ID获取交易记录
        
        Args:
            trade_id (int): 交易ID
            
        Returns:
            Optional[Trade]: 交易记录，如果不存在则返回None
        """
        try:
            return self.db.get_trade_by_id(trade_id)
        except Exception as e:
            logger.error(f"获取交易记录失败: {e}")
            return None
    
    def calculate_performance_summary(self, trades: Optional[List[Trade]] = None) -> Dict[str, Any]:
        """
        计算交易表现摘要
        
        Args:
            trades (Optional[List[Trade]]): 交易记录列表，如果为None则使用所有交易
            
        Returns:
            Dict[str, Any]: 表现摘要
        """
        if trades is None:
            trades = self.load_all_trades()
        
        if not trades:
            return {
                'total_trades': 0,
                'total_pnl': 0,
                'cumulative_return': 'N/A',
                'win_rate': 'N/A',
                'profit_loss_ratio': 'N/A',
                'avg_holding_days': 'N/A',
                'best_trade': None,
                'worst_trade': None,
                'recent_performance': 'N/A'
            }
        
        try:
            # 转换为DataFrame便于计算
            df = pd.DataFrame([trade.to_dict() for trade in trades])
            
            # 基本统计
            total_trades = len(df)
            total_pnl = df['pnl'].sum()
            
            # 分离盈利和亏损交易
            winning_trades = df[df['pnl'] > 0]
            losing_trades = df[df['pnl'] <= 0]
            
            # 计算胜率
            win_rate = (len(winning_trades) / total_trades) * 100 if total_trades > 0 else 0
            
            # 计算盈亏比
            avg_profit = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
            avg_loss = abs(losing_trades['pnl'].mean()) if len(losing_trades) > 0 else 0
            profit_loss_ratio = avg_profit / avg_loss if avg_loss != 0 else float('inf')
            
            # 平均持仓天数
            avg_holding_days = df['holding_days'].mean()
            
            # 最佳和最差交易
            best_trade_idx = df['pnl'].idxmax()
            worst_trade_idx = df['pnl'].idxmin()
            
            best_trade = {
                'description': df.loc[best_trade_idx, 'description'],
                'pnl': df.loc[best_trade_idx, 'pnl'],
                'pnl_percent': df.loc[best_trade_idx, 'pnl_percent'],
                'date': df.loc[best_trade_idx, 'close_date']
            }
            
            worst_trade = {
                'description': df.loc[worst_trade_idx, 'description'],
                'pnl': df.loc[worst_trade_idx, 'pnl'],
                'pnl_percent': df.loc[worst_trade_idx, 'pnl_percent'],
                'date': df.loc[worst_trade_idx, 'close_date']
            }
            
            # 近期表现（最近10笔交易）
            recent_trades = df.tail(10)
            recent_pnl = recent_trades['pnl'].sum()
            recent_win_rate = (len(recent_trades[recent_trades['pnl'] > 0]) / len(recent_trades)) * 100
            
            return {
                'total_trades': total_trades,
                'total_pnl': total_pnl,
                'cumulative_return': f"${total_pnl:,.2f}",
                'win_rate': f"{win_rate:.1f}%",
                'profit_loss_ratio': f"{profit_loss_ratio:.2f}",
                'avg_holding_days': f"{avg_holding_days:.1f}",
                'avg_profit': f"${avg_profit:.2f}",
                'avg_loss': f"${avg_loss:.2f}",
                'best_trade': best_trade,
                'worst_trade': worst_trade,
                'recent_performance': {
                    'pnl': f"${recent_pnl:.2f}",
                    'win_rate': f"{recent_win_rate:.1f}%",
                    'trades_count': len(recent_trades)
                }
            }
            
        except Exception as e:
            logger.error(f"计算表现摘要失败: {e}")
            return {'error': str(e)}
    
    def get_trading_patterns(self, trades: Optional[List[Trade]] = None) -> Dict[str, Any]:
        """
        分析交易模式
        
        Args:
            trades (Optional[List[Trade]]): 交易记录列表
            
        Returns:
            Dict[str, Any]: 交易模式分析
        """
        if trades is None:
            trades = self.load_all_trades()
        
        if not trades:
            return {'error': '没有交易数据'}
        
        try:
            df = pd.DataFrame([trade.to_dict() for trade in trades])
            
            # 按月份分组
            df['close_date'] = pd.to_datetime(df['close_date'])
            df['month'] = df['close_date'].dt.to_period('M')
            monthly_pnl = df.groupby('month')['pnl'].sum()
            
            # 按股票类型分组
            instrument_performance = df.groupby('instrument_type').agg({
                'pnl': ['sum', 'mean', 'count']
            }).round(2)
            
            # 按持仓天数分组
            df['holding_period'] = pd.cut(df['holding_days'], 
                                        bins=[0, 1, 7, 30, 90, float('inf')],
                                        labels=['当日', '1-7天', '1-4周', '1-3月', '3月以上'])
            holding_performance = df.groupby('holding_period')['pnl'].agg(['sum', 'mean', 'count'])
            
            # 处置效应分析
            winning_trades = df[df['pnl'] > 0]
            losing_trades = df[df['pnl'] <= 0]
            
            disposition_effect = {
                'avg_win_holding_days': winning_trades['holding_days'].mean() if len(winning_trades) > 0 else 0,
                'avg_loss_holding_days': losing_trades['holding_days'].mean() if len(losing_trades) > 0 else 0,
            }
            
            if disposition_effect['avg_win_holding_days'] > 0:
                disposition_effect['ratio'] = disposition_effect['avg_loss_holding_days'] / disposition_effect['avg_win_holding_days']
                disposition_effect['has_disposition_effect'] = disposition_effect['ratio'] > 1.2
            else:
                disposition_effect['ratio'] = 0
                disposition_effect['has_disposition_effect'] = False
            
            return {
                'monthly_performance': monthly_pnl.to_dict(),
                'instrument_performance': instrument_performance.to_dict(),
                'holding_period_analysis': holding_performance.to_dict(),
                'disposition_effect': disposition_effect
            }
            
        except Exception as e:
            logger.error(f"分析交易模式失败: {e}")
            return {'error': str(e)}
    
    def get_risk_metrics(self, trades: Optional[List[Trade]] = None) -> Dict[str, Any]:
        """
        计算风险指标
        
        Args:
            trades (Optional[List[Trade]]): 交易记录列表
            
        Returns:
            Dict[str, Any]: 风险指标
        """
        if trades is None:
            trades = self.load_all_trades()
        
        if not trades:
            return {'error': '没有交易数据'}
        
        try:
            df = pd.DataFrame([trade.to_dict() for trade in trades])
            
            # 基本风险指标
            pnl_std = df['pnl'].std()
            pnl_mean = df['pnl'].mean()
            
            # 夏普比率（简化版本）
            sharpe_ratio = pnl_mean / pnl_std if pnl_std > 0 else 0
            
            # 最大回撤
            cumulative_pnl = df['pnl'].cumsum()
            rolling_max = cumulative_pnl.expanding().max()
            drawdown = (cumulative_pnl - rolling_max) / rolling_max
            max_drawdown = drawdown.min()
            
            # 最大连续亏损
            df['is_loss'] = df['pnl'] < 0
            consecutive_losses = []
            current_streak = 0
            
            for is_loss in df['is_loss']:
                if is_loss:
                    current_streak += 1
                else:
                    if current_streak > 0:
                        consecutive_losses.append(current_streak)
                    current_streak = 0
            
            if current_streak > 0:
                consecutive_losses.append(current_streak)
            
            max_consecutive_losses = max(consecutive_losses) if consecutive_losses else 0
            
            # 风险调整后收益
            total_pnl = df['pnl'].sum()
            risk_adjusted_return = total_pnl / pnl_std if pnl_std > 0 else 0
            
            return {
                'volatility': f"${pnl_std:.2f}",
                'sharpe_ratio': f"{sharpe_ratio:.2f}",
                'max_drawdown': f"{max_drawdown:.2%}",
                'max_consecutive_losses': max_consecutive_losses,
                'risk_adjusted_return': f"{risk_adjusted_return:.2f}",
                'var_95': f"${df['pnl'].quantile(0.05):.2f}",  # 95% VaR
                'downside_deviation': f"${df[df['pnl'] < 0]['pnl'].std():.2f}"
            }
            
        except Exception as e:
            logger.error(f"计算风险指标失败: {e}")
            return {'error': str(e)}

def load_completed_trades(filepath: str = None) -> List[Trade]:
    """
    兼容性函数：加载完成的交易记录
    
    Args:
        filepath (str): 文件路径（兼容旧版本，现在从数据库加载）
        
    Returns:
        List[Trade]: 交易记录列表
    """
    analyzer = EnhancedTradeAnalyzer()
    return analyzer.load_all_trades()

def calculate_performance_summary(completed_trades: List[Trade]) -> Dict[str, Any]:
    """
    兼容性函数：计算表现摘要
    
    Args:
        completed_trades (List[Trade]): 交易记录列表
        
    Returns:
        Dict[str, Any]: 表现摘要
    """
    analyzer = EnhancedTradeAnalyzer()
    return analyzer.calculate_performance_summary(completed_trades)

if __name__ == '__main__':
    # 测试代码
    analyzer = EnhancedTradeAnalyzer()
    
    # 加载交易数据
    trades = analyzer.load_all_trades()
    print(f"加载了 {len(trades)} 笔交易")
    
    if trades:
        # 计算表现摘要
        summary = analyzer.calculate_performance_summary(trades)
        print("\n=== 表现摘要 ===")
        print(f"总交易笔数: {summary['total_trades']}")
        print(f"总盈亏: {summary['cumulative_return']}")
        print(f"胜率: {summary['win_rate']}")
        print(f"盈亏比: {summary['profit_loss_ratio']}")
        
        # 交易模式分析
        patterns = analyzer.get_trading_patterns(trades)
        print("\n=== 交易模式 ===")
        if 'disposition_effect' in patterns:
            disposition = patterns['disposition_effect']
            print(f"处置效应: {'存在' if disposition['has_disposition_effect'] else '不明显'}")
            print(f"平均盈利持仓天数: {disposition['avg_win_holding_days']:.1f}")
            print(f"平均亏损持仓天数: {disposition['avg_loss_holding_days']:.1f}")
        
        # 风险指标
        risk_metrics = analyzer.get_risk_metrics(trades)
        print("\n=== 风险指标 ===")
        print(f"波动率: {risk_metrics['volatility']}")
        print(f"夏普比率: {risk_metrics['sharpe_ratio']}")
        print(f"最大回撤: {risk_metrics['max_drawdown']}")
        print(f"最大连续亏损: {risk_metrics['max_consecutive_losses']} 笔")
    else:
        print("没有找到交易数据")
