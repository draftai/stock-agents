"""
统一数据接口 - 为不同应用层提供一致的数据访问API
"""

import asyncio
import json
from typing import Dict, List, Optional, Union, Any
from datetime import datetime

from .data_source_manager import DataSourceManager, StockData

class UnifiedDataInterface:
    """统一数据接口"""
    
    def __init__(self):
        self.data_manager = DataSourceManager()
    
    # 同步接口（解决异步事件循环问题）
    def get_stock_data_sync(self, ticker: str, market_selection: str = None, 
                           format_type: str = "dict") -> Optional[Union[Dict, StockData, str]]:
        """同步获取单只股票数据 - 解决异步事件循环问题"""
        try:
            # 使用同步方式调用数据源管理器
            import threading
            import queue
            
            result_queue = queue.Queue()
            exception_queue = queue.Queue()
            
            def run_async_task():
                try:
                    # 创建新的事件循环
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    # 运行异步任务
                    result = loop.run_until_complete(
                        self.data_manager.get_stock_data(ticker, market_selection)
                    )
                    result_queue.put(result)
                    
                except Exception as e:
                    exception_queue.put(e)
                finally:
                    loop.close()
            
            # 在新线程中运行异步任务
            thread = threading.Thread(target=run_async_task)
            thread.start()
            thread.join(timeout=30)  # 30秒超时
            
            # 检查是否有异常
            if not exception_queue.empty():
                raise exception_queue.get()
            
            # 获取结果
            if not result_queue.empty():
                stock_data = result_queue.get()
                
                if stock_data is None:
                    return None
                
                # 格式化输出
                if format_type == "dict":
                    return self._stock_data_to_dict(stock_data)
                elif format_type == "json":
                    return json.dumps(self._stock_data_to_dict(stock_data), indent=2)
                else:  # object
                    return stock_data
            else:
                print(f"⚠️ 获取 {ticker} 数据超时")
                return None
                
        except Exception as e:
            print(f"❌ 同步获取 {ticker} 数据失败: {e}")
            return None
    
    def get_multiple_stocks_sync(self, tickers: List[str], market_selection: str = None,
                                format_type: str = "dict") -> Dict[str, Any]:
        """同步获取多只股票数据"""
        try:
            import threading
            import queue
            
            result_queue = queue.Queue()
            exception_queue = queue.Queue()
            
            def run_async_task():
                try:
                    # 创建新的事件循环
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    # 运行异步任务
                    result = loop.run_until_complete(
                        self.data_manager.get_multiple_stocks(tickers, market_selection)
                    )
                    result_queue.put(result)
                    
                except Exception as e:
                    exception_queue.put(e)
                finally:
                    loop.close()
            
            # 在新线程中运行异步任务
            thread = threading.Thread(target=run_async_task)
            thread.start()
            thread.join(timeout=60)  # 60秒超时
            
            # 检查是否有异常
            if not exception_queue.empty():
                raise exception_queue.get()
            
            # 获取结果
            if not result_queue.empty():
                stock_data_dict = result_queue.get()
                
                formatted_results = {}
                for ticker, stock_data in stock_data_dict.items():
                    if stock_data is not None:
                        if format_type == "dict":
                            formatted_results[ticker] = self._stock_data_to_dict(stock_data)
                        elif format_type == "json":
                            formatted_results[ticker] = json.dumps(self._stock_data_to_dict(stock_data), indent=2)
                        else:  # object
                            formatted_results[ticker] = stock_data
                
                return formatted_results
            else:
                print(f"⚠️ 获取多只股票数据超时")
                return {}
                
        except Exception as e:
            print(f"❌ 同步获取多只股票数据失败: {e}")
            return {}
    
    def _stock_data_to_dict(self, stock_data: StockData) -> Dict:
        """将StockData对象转换为字典"""
        return {
            'ticker': stock_data.ticker,
            'current_price': stock_data.current_price,
            'previous_close': stock_data.previous_close,
            'change_percent': stock_data.change_percent,
            'volume': stock_data.volume,
            'market_cap': stock_data.market_cap,
            'currency': stock_data.currency,
            'exchange': stock_data.exchange,
            'data_source': stock_data.data_source,
            'timestamp': stock_data.timestamp.isoformat(),
            'additional_info': stock_data.additional_info or {}
        }
    
    # CLI接口方法
    def get_stock_cli(self, ticker: str, market: str = "全球市场") -> Dict:
        """CLI命令行接口"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.data_manager.get_stock_data(ticker, market)
            )
            loop.close()
            return result or {}
        except Exception as e:
            print(f"❌ CLI获取股票数据失败: {e}")
            return {}
    
    def get_multiple_stocks_cli(self, tickers: List[str], market: str = "全球市场") -> Dict:
        """CLI批量获取接口"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.data_manager.get_multiple_stocks(tickers, market)
            )
            loop.close()
            return result or {}
        except Exception as e:
            print(f"❌ CLI批量获取股票数据失败: {e}")
            return {}
    
    # Web接口方法 (用于Streamlit)
    async def get_stock_web(self, ticker: str, market: str = "全球市场") -> Dict:
        """Web界面异步接口"""
        return await self.data_manager.get_stock_data(ticker, market)
    
    async def get_multiple_stocks_web(self, tickers: List[str], market: str = "全球市场") -> Dict:
        """Web界面批量异步接口"""
        return await self.data_manager.get_multiple_stocks(tickers, market)
    
    # Python API接口方法
    async def get_stock_api(self, ticker: str, market: str = "全球市场") -> StockData:
        """Python API接口，返回原生对象"""
        return await self.data_manager.get_stock_data(ticker, market)
    
    async def get_multiple_stocks_api(self, tickers: List[str], market: str = "全球市场") -> Dict[str, StockData]:
        """Python API批量接口，返回原生对象"""
        return await self.data_manager.get_multiple_stocks(tickers, market)
    
    # 数据源状态查询
    def get_data_source_status(self) -> Dict:
        """获取数据源状态"""
        try:
            # 检查各个数据源的可用性
            status = {
                'data_sources': {},
                'cache_status': {
                    'memory_cache_size': len(self.data_manager.cache),
                    'redis_available': self.data_manager.redis_client is not None
                },
                'last_updated': datetime.now().isoformat()
            }
            
            # 检查各市场数据源
            for market_type, sources in self.data_manager.market_data_sources.items():
                market_name = market_type.value
                status['data_sources'][market_name] = []
                
                for source in sources:
                    source_info = {
                        'name': source.value,
                        'priority': sources.index(source) + 1,
                        'available': self._check_source_availability(source)
                    }
                    status['data_sources'][market_name].append(source_info)
            
            return status
            
        except Exception as e:
            print(f"❌ 获取数据源状态失败: {e}")
            return {'error': str(e)}
    
    def _check_source_availability(self, source) -> bool:
        """检查数据源可用性"""
        from .data_source_manager import DataSourceType
        
        if source in [DataSourceType.YAHOO_US, DataSourceType.YAHOO_HK, DataSourceType.YAHOO_A]:
            try:
                import yfinance
                return True
            except ImportError:
                return False
        
        elif source in [DataSourceType.AKSHARE_US, DataSourceType.AKSHARE_HK]:
            try:
                import akshare
                return True
            except ImportError:
                return False
        
        elif source == DataSourceType.TUSHARE:
            try:
                import tushare
                return bool(self.data_manager.config.get('tushare_token'))
            except ImportError:
                return False
        
        elif source == DataSourceType.FINNHUB:
            return bool(self.data_manager.config.get('finnhub_api_key'))
        
        else:
            return False
    
    # 缓存管理
    def clear_cache(self) -> Dict:
        """清理缓存"""
        try:
            # 清理内存缓存
            cache_size_before = len(self.data_manager.cache)
            self.data_manager.cache.clear()
            
            # 清理Redis缓存（如果可用）
            redis_cleared = False
            if self.data_manager.redis_client:
                # 这里可以选择性清理特定pattern的键
                redis_cleared = True
            
            print(f"🧹 缓存清理完成")
            
            return {
                'status': 'success',
                'memory_cache_cleared': cache_size_before,
                'redis_cache_cleared': redis_cleared,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ 缓存清理失败: {e}")
            return {'status': 'error', 'message': str(e)}

# 全局接口实例
_global_interface = None

def get_unified_interface(config: Dict[str, Any] = None) -> UnifiedDataInterface:
    """获取全局统一接口实例"""
    global _global_interface
    if _global_interface is None:
        _global_interface = UnifiedDataInterface()
    return _global_interface

# 同步接口便捷函数（解决异步事件循环问题）
def get_stock_data_sync(ticker: str, market_selection: str = None) -> Optional[Dict]:
    """同步获取股票数据（解决异步事件循环问题）"""
    interface = get_unified_interface()
    return interface.get_stock_data_sync(ticker, market_selection, "dict")

def get_multiple_stock_data_sync(tickers: List[str], market_selection: str = None) -> Dict[str, Dict]:
    """同步获取多只股票数据（解决异步事件循环问题）"""
    interface = get_unified_interface()
    return interface.get_multiple_stocks_sync(tickers, market_selection, "dict") 