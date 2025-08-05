# src/data_sync.py

import datetime
import pandas as pd
import os
import sys
import futu as ft
from typing import List, Optional
import logging
import re
from collections import deque

# 将项目根目录添加到 sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from config import settings
from src.futu_connector import FutuConnector
from src.data_models import Trade, TradeDatabase

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedDataSyncer:
    """
    增强的数据同步器，支持增量同步、错误处理和数据清洗
    """
    def __init__(self, connector: FutuConnector):
        """
        使用一个 FutuConnector 实例来初始化 DataSyncer。

        Args:
            connector (FutuConnector): 一个已激活的富途 API 连接器实例。
        """
        self.trade_ctx = connector.trade_ctx
        self.db = TradeDatabase(settings.DATA_STORAGE_PATH)
        logger.info("EnhancedDataSyncer initialized.")

    def _get_instrument_type(self, code: str, stock_name: str, market: str) -> str:
        """根��代码、名称和市场推断工具类型。"""
        # 美股期权格式: US.NVDA250620C120000
        if market == 'US' and re.match(r'^[A-Z]+[0-9]{6}[CP][0-9]+$', code.split('.')[-1]):
            return 'OPTION'
        # 港股涡轮/牛熊证
        if market == 'HK' and ('购' in stock_name or '沽' in stock_name or '牛' in stock_name or '熊' in stock_name):
            return 'WARRANT'
        # 默认返回股票
        return 'STOCK'

    def _get_option_multiplier(self, code: str, stock_name: str, market: str, instrument_type: str) -> int:
        """根据工具类型获取合约乘数。"""
        if instrument_type == 'OPTION' and market == 'US':
            return 100
        # 港股涡轮/牛熊证的乘数通常是1，但可以根据需要调整
        if instrument_type == 'WARRANT' and market == 'HK':
            return 1
        return 1
    
    def _clean_and_process_deals(self, raw_deals: pd.DataFrame) -> List[Trade]:
        """
        使用FIFO原则清洗和处理原始交易数据，生成完整的交易记录
        """
        logger.info("开始使用FIFO算法处理成交记录...")
        
        if raw_deals.empty:
            logger.warning("没有交易数据需要处理")
            return []

        # 1. 预处理数据
        deals_df = raw_deals.copy()
        deals_df['create_time'] = pd.to_datetime(deals_df['create_time'])
        deals_df['qty'] = pd.to_numeric(deals_df['qty'])
        deals_df['price'] = pd.to_numeric(deals_df['price'])
        deals_df.sort_values(by=['code', 'create_time', 'deal_id'], inplace=True)

        open_positions = {}
        completed_trades = []

        # 2. 遍历所有成交记录
        for _, deal in deals_df.iterrows():
            code = deal['code']
            trd_side = deal['trd_side']
            qty = deal['qty']
            price = deal['price']
            time = deal['create_time']
            stock_name = deal['stock_name']
            market = deal.get('deal_market', '')

            instrument_type = self._get_instrument_type(code, stock_name, market)

            if code not in open_positions:
                open_positions[code] = deque()

            if trd_side == 'BUY':
                open_positions[code].append({'qty': qty, 'price': price, 'time': time})
            elif trd_side == 'SELL':
                sell_qty_rem = qty
                while sell_qty_rem > 0 and open_positions[code]:
                    buy = open_positions[code][0]
                    matched_qty = min(sell_qty_rem, buy['qty'])
                    
                    multiplier = self._get_option_multiplier(code, stock_name, market, instrument_type)
                    pnl = (price - buy['price']) * matched_qty * multiplier
                    
                    cost_basis = buy['price'] * matched_qty * multiplier
                    pnl_percent = (pnl / cost_basis) * 100 if cost_basis != 0 else 0

                    completed_trades.append(Trade(
                        code=code,
                        stock_name=stock_name,
                        instrument_type=instrument_type,
                        description=f"{stock_name} ({code})",
                        pnl=round(pnl, 2),
                        pnl_percent=f"{pnl_percent:.2f}%",
                        holding_days=(time - buy['time']).days,
                        open_date=buy['time'].strftime('%Y-%m-%d'),
                        close_date=time.strftime('%Y-%m-%d'),
                        quantity=matched_qty,
                        avg_price=buy['price']
                    ))
                    
                    buy['qty'] -= matched_qty
                    sell_qty_rem -= matched_qty
                    if buy['qty'] == 0:
                        open_positions[code].popleft()

        logger.info(f"成功匹配 {len(completed_trades)} 笔完整交易。")
        return completed_trades

    def sync_deals_history(self, years: int = 1, force_full_sync: bool = False) -> bool:
        """
        同步历史交易数据，支持增量同步
        """
        logger.info(f"开始同步最近 {years} 年的历史交易数据...")
        
        if not self.trade_ctx:
            logger.error("交易上下文不可用，无法同步交易记录")
            return False

        try:
            end_date = datetime.datetime.now()
            start_date = end_date - datetime.timedelta(days=365 * years)
            logger.info("执行全量同步")
            
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            
            logger.info(f"正在获取从 {start_str} 到 {end_str} 的数据...")

            ret, data = self.trade_ctx.history_deal_list_query(start=start_str, end=end_str)

            if ret == ft.RET_OK:
                if not data.empty:
                    trades = self._clean_and_process_deals(data)
                    
                    if trades:
                        saved_count = self.db.save_trades(trades)
                        logger.info(f"✅ 成功同步 {saved_count} 条交易记录")
                        return True
                    else:
                        logger.warning("没有有效的交易记录需要保存")
                        return False
                else:
                    logger.warning("在指定日期范围内未找到交易记录")
                    return False
            else:
                logger.error(f"获取历史交易记录时出错: {data}")
                return False
                
        except Exception as e:
            logger.error(f"同步过程中发生错误: {e}")
            return False

if __name__ == '__main__':
    """
    主执行模块，用于独立运行数据同步任务。
    """
    logger.info("--- 运行增强版数据同步任务 ---")
    
    try:
        with FutuConnector(host=settings.FUTU_HOST, port=settings.FUTU_PORT) as connector:
            if connector.trade_ctx:
                syncer = EnhancedDataSyncer(connector)
                success = syncer.sync_deals_history(years=1, force_full_sync=True)
                if not success:
                    logger.error("数据同步失败")
            else:
                logger.error("由于连接失败，无法初始化 EnhancedDataSyncer")

    except ConnectionError as e:
        logger.error(f"同步任务连接失败: {e}")
    except Exception as e:
        logger.error(f"同步过程中发生意外错误: {e}")
        
    logger.info("--- 数据同步任务完成 ---")
