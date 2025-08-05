"""
核心选股模块 - Core Watchlist Filter
根据PRD 1.0版本实现的核心观察池筛选器
"""

import yfinance as yf
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class StockInfo:
    """股票信息数据模型"""
    symbol: str
    name: str
    market_cap: float
    sector: str
    industry: str
    current_price: float
    ma_200: float
    ttm_net_income: float
    ttm_free_cash_flow: float
    revenue_growth_3y: float
    avg_roe_3y: float
    avg_roic_3y: float
    satisfied_rules: List[str]
    rule_details: Dict[str, bool]

class CoreStockSelector:
    """核心观察池筛选器"""
    
    def __init__(self, config=None):
        # 导入配置
        if config is None:
            from stock_selector_config import DEFAULT_CONFIG
            config = DEFAULT_CONFIG
        
        self.config = config
        
        # 从配置中获取筛选规则常量
        self.MARKET_CAP_THRESHOLD = config.MARKET_CAP_THRESHOLD
        self.TARGET_SECTORS = config.TARGET_SECTORS
        self.REVENUE_GROWTH_THRESHOLD = config.REVENUE_GROWTH_THRESHOLD
        self.ROE_THRESHOLD = config.ROE_THRESHOLD
        self.ROIC_THRESHOLD = config.ROIC_THRESHOLD
        self.ENABLE_TECHNICAL_FILTER = config.ENABLE_TECHNICAL_FILTER
        self.HISTORY_PERIOD_DAYS = config.HISTORY_PERIOD_DAYS
        self.MA_WINDOW = config.MA_WINDOW
        
        # 规则描述
        self.RULE_DESCRIPTIONS = {
            'R1.0': 'Market Scope: US listed stocks (NYSE, NASDAQ)',
            'R2.0': f'Market Cap Threshold: > ${self.MARKET_CAP_THRESHOLD/1e9:.0f}B',
            'R3.0': f'Target Sectors: {", ".join(self.TARGET_SECTORS)}',
            'R4.0': 'Profitability: TTM Net Income > 0 AND TTM Free Cash Flow > 0',
            'R5.0': f'Growth Stability: 3-year Revenue Growth > {self.REVENUE_GROWTH_THRESHOLD*100}%',
            'R6.0': f'Moat Indicator: 3-year Avg ROE > {self.ROE_THRESHOLD*100}% OR 3-year Avg ROIC > {self.ROIC_THRESHOLD*100}%',
            'R7.0': f'Technical Filter: Current Price > {self.MA_WINDOW}-day Moving Average' if self.ENABLE_TECHNICAL_FILTER else 'Technical Filter: Disabled'
        }
    
    def get_stock_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """获取股票数据"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # 获取历史价格数据
            hist = ticker.history(period=f"{self.HISTORY_PERIOD_DAYS}d")
            if hist.empty:
                return None
            
            # 计算移动平均线
            ma_200 = hist['Close'].rolling(window=self.MA_WINDOW).mean().iloc[-1]
            current_price = hist['Close'].iloc[-1]
            
            # 获取财务报表数据
            financials = ticker.financials
            cashflow = ticker.cashflow
            
            # 计算TTM数据
            ttm_net_income = self._calculate_ttm(financials, 'Net Income')
            ttm_free_cash_flow = self._calculate_ttm(cashflow, 'Free Cash Flow')
            
            # 计算3年收入增长率
            revenue_growth_3y = self._calculate_revenue_growth_3y(financials)
            
            # 计算3年平均ROE和ROIC
            avg_roe_3y = self._calculate_avg_roe_3y(financials, info)
            avg_roic_3y = self._calculate_avg_roic_3y(financials, cashflow, info)
            
            return {
                'symbol': symbol,
                'name': info.get('longName', symbol),
                'market_cap': info.get('marketCap', 0),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'current_price': current_price,
                'ma_200': ma_200,
                'ttm_net_income': ttm_net_income,
                'ttm_free_cash_flow': ttm_free_cash_flow,
                'revenue_growth_3y': revenue_growth_3y,
                'avg_roe_3y': avg_roe_3y,
                'avg_roic_3y': avg_roic_3y
            }
            
        except Exception as e:
            logger.warning(f"获取股票 {symbol} 数据失败: {e}")
            return None
    
    def _calculate_ttm(self, financials: pd.DataFrame, metric: str) -> float:
        """计算TTM（过去12个月）数据"""
        try:
            if financials.empty or metric not in financials.index:
                return 0
            
            # 获取最近4个季度的数据
            recent_data = financials.loc[metric].head(4)
            if len(recent_data) < 4:
                return recent_data.sum()
            
            return recent_data.sum()
        except:
            return 0
    
    def _calculate_revenue_growth_3y(self, financials: pd.DataFrame) -> float:
        """计算3年收入增长率"""
        try:
            if financials.empty or 'Total Revenue' not in financials.index:
                return 0
            
            revenue_data = financials.loc['Total Revenue']
            if len(revenue_data) < 4:
                return 0
            
            # 获取最近3年的年度收入
            recent_revenue = revenue_data.head(4)  # 假设每年4个季度
            if len(recent_revenue) < 4:
                return 0
            
            # 计算年化增长率
            current_year = recent_revenue.head(4).sum()
            previous_year = recent_revenue.iloc[4:8].sum() if len(recent_revenue) >= 8 else current_year
            
            if previous_year <= 0:
                return 0
            
            return (current_year - previous_year) / previous_year
        except:
            return 0
    
    def _calculate_avg_roe_3y(self, financials: pd.DataFrame, info: Dict) -> float:
        """计算3年平均ROE"""
        try:
            if financials.empty:
                return 0
            
            # 获取股东权益数据
            if 'Total Stockholder Equity' in financials.index:
                equity_data = financials.loc['Total Stockholder Equity'].head(12)
                net_income_data = financials.loc['Net Income'].head(12)
                
                if len(equity_data) >= 4 and len(net_income_data) >= 4:
                    # 计算年度ROE
                    annual_roe = []
                    for i in range(0, min(len(equity_data), len(net_income_data)), 4):
                        if i + 4 <= len(equity_data) and i + 4 <= len(net_income_data):
                            avg_equity = equity_data.iloc[i:i+4].mean()
                            annual_income = net_income_data.iloc[i:i+4].sum()
                            if avg_equity > 0:
                                annual_roe.append(annual_income / avg_equity)
                    
                    if annual_roe:
                        return np.mean(annual_roe)
            
            return 0
        except:
            return 0
    
    def _calculate_avg_roic_3y(self, financials: pd.DataFrame, cashflow: pd.DataFrame, info: Dict) -> float:
        """计算3年平均ROIC"""
        try:
            if financials.empty or cashflow.empty:
                return 0
            
            # 获取投入资本数据
            if 'Total Assets' in financials.index and 'Total Current Liabilities' in financials.index:
                assets_data = financials.loc['Total Assets'].head(12)
                liabilities_data = financials.loc['Total Current Liabilities'].head(12)
                net_income_data = financials.loc['Net Income'].head(12)
                
                if len(assets_data) >= 4 and len(liabilities_data) >= 4 and len(net_income_data) >= 4:
                    # 计算年度ROIC
                    annual_roic = []
                    for i in range(0, min(len(assets_data), len(liabilities_data), len(net_income_data)), 4):
                        if i + 4 <= len(assets_data) and i + 4 <= len(liabilities_data) and i + 4 <= len(net_income_data):
                            avg_assets = assets_data.iloc[i:i+4].mean()
                            avg_liabilities = liabilities_data.iloc[i:i+4].mean()
                            annual_income = net_income_data.iloc[i:i+4].sum()
                            
                            invested_capital = avg_assets - avg_liabilities
                            if invested_capital > 0:
                                annual_roic.append(annual_income / invested_capital)
                    
                    if annual_roic:
                        return np.mean(annual_roic)
            
            return 0
        except:
            return 0
    
    def apply_filters(self, stock_data: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, bool]]:
        """应用所有筛选规则"""
        satisfied_rules = []
        rule_details = {}
        
        # R1.0: Market Scope - 检查是否为美国上市股票
        is_us_stock = stock_data['symbol'].endswith('.O') or not '.' in stock_data['symbol']
        rule_details['R1.0'] = is_us_stock
        if is_us_stock:
            satisfied_rules.append('R1.0')
        
        # R2.0: Market Cap Threshold
        market_cap_ok = stock_data['market_cap'] > self.MARKET_CAP_THRESHOLD
        rule_details['R2.0'] = market_cap_ok
        if market_cap_ok:
            satisfied_rules.append('R2.0')
        
        # R3.0: Sector Focus
        sector_ok = stock_data['sector'] in self.TARGET_SECTORS
        rule_details['R3.0'] = sector_ok
        if sector_ok:
            satisfied_rules.append('R3.0')
        
        # R4.0: Profitability
        profitability_ok = (stock_data['ttm_net_income'] > 0 and 
                          stock_data['ttm_free_cash_flow'] > 0)
        rule_details['R4.0'] = profitability_ok
        if profitability_ok:
            satisfied_rules.append('R4.0')
        
        # R5.0: Growth Stability
        growth_ok = stock_data['revenue_growth_3y'] > self.REVENUE_GROWTH_THRESHOLD
        rule_details['R5.0'] = growth_ok
        if growth_ok:
            satisfied_rules.append('R5.0')
        
        # R6.0: Moat Indicator
        moat_ok = (stock_data['avg_roe_3y'] > self.ROE_THRESHOLD or 
                  stock_data['avg_roic_3y'] > self.ROIC_THRESHOLD)
        rule_details['R6.0'] = moat_ok
        if moat_ok:
            satisfied_rules.append('R6.0')
        
        # R7.0: Technical Filter
        if self.ENABLE_TECHNICAL_FILTER:
            technical_ok = stock_data['current_price'] > stock_data['ma_200']
            rule_details['R7.0'] = technical_ok
            if technical_ok:
                satisfied_rules.append('R7.0')
        else:
            # 如果禁用技术面过滤，则自动满足
            rule_details['R7.0'] = True
            satisfied_rules.append('R7.0')
        
        # 所有规则都必须满足
        required_rules = 7 if self.ENABLE_TECHNICAL_FILTER else 6
        all_rules_satisfied = len(satisfied_rules) == required_rules
        
        return all_rules_satisfied, satisfied_rules, rule_details
    
    def filter_stocks(self, symbols: List[str]) -> List[StockInfo]:
        """筛选股票列表"""
        core_watchlist = []
        
        logger.info(f"开始筛选 {len(symbols)} 只股票...")
        
        for i, symbol in enumerate(symbols, 1):
            logger.info(f"处理第 {i}/{len(symbols)} 只股票: {symbol}")
            
            stock_data = self.get_stock_data(symbol)
            if not stock_data:
                continue
            
            # 应用筛选规则
            passed, satisfied_rules, rule_details = self.apply_filters(stock_data)
            
            if passed:
                stock_info = StockInfo(
                    symbol=stock_data['symbol'],
                    name=stock_data['name'],
                    market_cap=stock_data['market_cap'],
                    sector=stock_data['sector'],
                    industry=stock_data['industry'],
                    current_price=stock_data['current_price'],
                    ma_200=stock_data['ma_200'],
                    ttm_net_income=stock_data['ttm_net_income'],
                    ttm_free_cash_flow=stock_data['ttm_free_cash_flow'],
                    revenue_growth_3y=stock_data['revenue_growth_3y'],
                    avg_roe_3y=stock_data['avg_roe_3y'],
                    avg_roic_3y=stock_data['avg_roic_3y'],
                    satisfied_rules=satisfied_rules,
                    rule_details=rule_details
                )
                core_watchlist.append(stock_info)
                logger.info(f"✅ {symbol} 通过所有筛选规则")
            else:
                logger.info(f"❌ {symbol} 未通过筛选，满足规则: {satisfied_rules}")
        
        # 按市值降序排列
        core_watchlist.sort(key=lambda x: x.market_cap, reverse=True)
        
        logger.info(f"筛选完成！共找到 {len(core_watchlist)} 只符合条件的股票")
        return core_watchlist
    
    def generate_report(self, core_watchlist: List[StockInfo]) -> str:
        """生成筛选报告"""
        report = []
        report.append("=" * 80)
        report.append("核心观察池筛选报告")
        report.append("=" * 80)
        report.append(f"筛选时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"符合条件股票数量: {len(core_watchlist)}")
        report.append("")
        
        # 显示筛选规则
        report.append("筛选规则:")
        for rule_id, description in self.RULE_DESCRIPTIONS.items():
            report.append(f"  {rule_id}: {description}")
        report.append("")
        
        # 显示筛选结果
        if core_watchlist:
            report.append("核心观察池股票列表 (按市值降序排列):")
            report.append("-" * 80)
            
            for i, stock in enumerate(core_watchlist, 1):
                report.append(f"{i}. {stock.symbol} - {stock.name}")
                report.append(f"   市值: ${stock.market_cap/1e9:.1f}B")
                report.append(f"   行业: {stock.sector}")
                report.append(f"   当前价格: ${stock.current_price:.2f}")
                report.append(f"   200日均线: ${stock.ma_200:.2f}")
                report.append(f"   TTM净利润: ${stock.ttm_net_income/1e6:.1f}M")
                report.append(f"   TTM自由现金流: ${stock.ttm_free_cash_flow/1e6:.1f}M")
                report.append(f"   3年收入增长率: {stock.revenue_growth_3y*100:.1f}%")
                report.append(f"   3年平均ROE: {stock.avg_roe_3y*100:.1f}%")
                report.append(f"   3年平均ROIC: {stock.avg_roic_3y*100:.1f}%")
                report.append(f"   满足规则: {', '.join(stock.satisfied_rules)}")
                report.append("")
        else:
            report.append("未找到符合条件的股票")
        
        return "\n".join(report)
    
    def export_to_csv(self, core_watchlist: List[StockInfo], filename: str = "core_watchlist.csv"):
        """导出结果到CSV文件"""
        if not core_watchlist:
            logger.warning("没有数据可导出")
            return
        
        data = []
        for stock in core_watchlist:
            data.append({
                'Symbol': stock.symbol,
                'Name': stock.name,
                'Market_Cap_B': stock.market_cap / 1e9,
                'Sector': stock.sector,
                'Industry': stock.industry,
                'Current_Price': stock.current_price,
                'MA_200': stock.ma_200,
                'TTM_Net_Income_M': stock.ttm_net_income / 1e6,
                'TTM_Free_Cash_Flow_M': stock.ttm_free_cash_flow / 1e6,
                'Revenue_Growth_3Y_Pct': stock.revenue_growth_3y * 100,
                'Avg_ROE_3Y_Pct': stock.avg_roe_3y * 100,
                'Avg_ROIC_3Y_Pct': stock.avg_roic_3y * 100,
                'Satisfied_Rules': ', '.join(stock.satisfied_rules)
            })
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        logger.info(f"结果已导出到 {filename}")


def main():
    """主函数 - 示例用法"""
    # 示例股票列表（可以扩展为从文件读取或API获取）
    sample_symbols = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX',
        'ADBE', 'CRM', 'ORCL', 'INTC', 'AMD', 'QCOM', 'AVGO', 'TXN'
    ]
    
    selector = CoreStockSelector()
    
    # 执行筛选
    core_watchlist = selector.filter_stocks(sample_symbols)
    
    # 生成报告
    report = selector.generate_report(core_watchlist)
    print(report)
    
    # 导出到CSV
    selector.export_to_csv(core_watchlist)


if __name__ == "__main__":
    main() 