from enum import Enum
from typing import Dict, List, Optional, Any
import logging
import asyncio
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class ChinaDataSource(Enum):
    """中国股票数据源枚举"""
    TUSHARE = "tushare"      # ✅ 主力数据源
    AKSHARE = "akshare"      # 🔄 备用数据源  
    BAOSTOCK = "baostock"    # 🔄 备用数据源
    TDX = "tdx"              # ⚠️ 已弃用

class GlobalDataSource(Enum):
    """全球数据源枚举"""
    FINNHUB = "finnhub"      # 🌐 专业数据源
    YAHOO_FINANCE = "yfinance"  # 🔄 备用数据源
    ALPHA_VANTAGE = "alpha_vantage"  # 🔄 备用数据源

class NewsDataSource(Enum):
    """新闻数据源枚举"""
    FINNHUB_NEWS = "finnhub_news"
    GOOGLE_NEWS = "google_news"
    REDDIT = "reddit"
    CHINESE_FINANCE = "chinese_finance"

class MarketType(Enum):
    """市场类型"""
    A_STOCK = "a_stock"      # A股
    HK_STOCK = "hk_stock"    # 港股
    US_STOCK = "us_stock"    # 美股
    OTHER = "other"          # 其他

class UnifiedDataSourceManager:
    """统一数据源管理器 - 智能市场识别和数据源切换"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_keys = config.get("api_keys", {})
        self.cache_enabled = config.get("cache", {}).get("enabled", True)
        self.fallback_attempts = {}
        
        # 初始化各类数据源客户端
        self._init_data_clients()
    
    def _init_data_clients(self):
        """初始化数据源客户端"""
        self.clients = {}
        
        # 初始化FinnHub客户端
        if self.api_keys.get("finnhub"):
            try:
                import finnhub
                self.clients["finnhub"] = finnhub.Client(api_key=self.api_keys["finnhub"])
                logger.info("✅ FinnHub客户端初始化成功")
            except Exception as e:
                logger.warning(f"⚠️ FinnHub客户端初始化失败: {e}")
        
        # 初始化Yahoo Finance客户端
        try:
            import yfinance as yf
            self.clients["yfinance"] = yf
            logger.info("✅ Yahoo Finance客户端初始化成功")
        except Exception as e:
            logger.warning(f"⚠️ Yahoo Finance客户端初始化失败: {e}")
        
        # 初始化中国数据源
        self._init_china_data_sources()
    
    def _init_china_data_sources(self):
        """初始化中国数据源"""
        # 初始化Tushare
        tushare_token = self.api_keys.get("tushare")
        if tushare_token:
            try:
                import tushare as ts
                ts.set_token(tushare_token)
                self.clients["tushare"] = ts
                logger.info("✅ Tushare客户端初始化成功")
            except Exception as e:
                logger.warning(f"⚠️ Tushare客户端初始化失败: {e}")
        
        # 初始化AKShare
        try:
            import akshare as ak
            self.clients["akshare"] = ak
            logger.info("✅ AKShare客户端初始化成功")
        except Exception as e:
            logger.warning(f"⚠️ AKShare客户端初始化失败: {e}")
    
    def detect_market_type(self, symbol: str) -> MarketType:
        """智能市场检测"""
        symbol = symbol.upper().strip()
        
        # A股检测
        if (symbol.isdigit() and len(symbol) == 6) or \
           symbol.endswith('.SZ') or symbol.endswith('.SH'):
            return MarketType.A_STOCK
        
        # 港股检测
        if symbol.endswith('.HK') or \
           (symbol.isdigit() and len(symbol) == 4 and symbol.startswith('0')):
            return MarketType.HK_STOCK
        
        # 美股检测（默认）
        return MarketType.US_STOCK
    
    async def get_stock_data_unified(self, symbol: str, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
        """统一股票数据获取接口 - 自动市场识别和数据源切换"""
        market_type = self.detect_market_type(symbol)
        
        logger.info(f"📊 获取股票数据: {symbol} (市场类型: {market_type.value})")
        
        try:
            if market_type == MarketType.A_STOCK:
                return await self._get_a_stock_data(symbol, start_date, end_date)
            elif market_type == MarketType.HK_STOCK:
                return await self._get_hk_stock_data(symbol, start_date, end_date)
            else:
                return await self._get_us_stock_data(symbol, start_date, end_date)
        
        except Exception as e:
            logger.error(f"❌ 获取股票数据失败: {symbol}, 错误: {e}")
            return self._create_fallback_data(symbol, str(e))
    
    async def _get_a_stock_data(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """获取A股数据 - 智能降级机制"""
        fallback_order = [ChinaDataSource.TUSHARE, ChinaDataSource.AKSHARE, ChinaDataSource.BAOSTOCK]
        
        for data_source in fallback_order:
            try:
                logger.info(f"🔄 尝试使用 {data_source.value} 获取A股数据: {symbol}")
                
                if data_source == ChinaDataSource.TUSHARE and "tushare" in self.clients:
                    return await self._get_tushare_data(symbol, start_date, end_date)
                elif data_source == ChinaDataSource.AKSHARE and "akshare" in self.clients:
                    return await self._get_akshare_data(symbol, start_date, end_date)
                
            except Exception as e:
                logger.warning(f"⚠️ {data_source.value} 获取失败: {e}")
                continue
        
        raise Exception("所有A股数据源都不可用")
    
    async def _get_hk_stock_data(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """获取港股数据 - 优先使用AKShare"""
        try:
            # 优先使用AKShare港股数据
            if "akshare" in self.clients:
                logger.info(f"🔄 使用AKShare获取港股数据: {symbol}")
                return await self._get_akshare_hk_data(symbol, start_date, end_date)
        except Exception as e:
            logger.warning(f"⚠️ AKShare港股数据获取失败: {e}")
        
        try:
            # 备用方案：使用Yahoo Finance
            if "yfinance" in self.clients:
                logger.info(f"🔄 使用Yahoo Finance获取港股数据: {symbol}")
                return await self._get_yfinance_data(symbol, start_date, end_date)
        except Exception as e:
            logger.warning(f"⚠️ Yahoo Finance港股数据获取失败: {e}")
        
        raise Exception("所有港股数据源都不可用")
    
    async def _get_us_stock_data(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """获取美股数据 - 优先使用FinnHub"""
        try:
            # 优先使用FinnHub专业数据
            if "finnhub" in self.clients:
                logger.info(f"🌐 使用FinnHub获取美股数据: {symbol}")
                return await self._get_finnhub_data(symbol, start_date, end_date)
        except Exception as e:
            logger.warning(f"⚠️ FinnHub数据获取失败: {e}")
        
        try:
            # 备用方案：使用Yahoo Finance
            if "yfinance" in self.clients:
                logger.info(f"🔄 使用Yahoo Finance获取美股数据: {symbol}")
                return await self._get_yfinance_data(symbol, start_date, end_date)
        except Exception as e:
            logger.warning(f"⚠️ Yahoo Finance数据获取失败: {e}")
        
        raise Exception("所有美股数据源都不可用")
    
    async def get_news_data_unified(self, query: str, symbol: str = None, hours_back: int = 24) -> List[Dict[str, Any]]:
        """统一新闻数据获取 - 多源聚合"""
        all_news = []
        
        try:
            # 1. FinnHub实时新闻 (最高优先级)
            if symbol and "finnhub" in self.clients:
                finnhub_news = await self._get_finnhub_news(symbol, hours_back)
                all_news.extend(finnhub_news)
            
            # 2. Google新闻搜索
            google_news = await self._get_google_news(query, hours_back)
            all_news.extend(google_news)
            
            # 3. 中文财经新闻源（如果是中文查询）
            if self._is_chinese_query(query):
                chinese_news = await self._get_chinese_finance_news(query, hours_back)
                all_news.extend(chinese_news)
            
            # 去重和排序
            return self._deduplicate_and_sort_news(all_news)
        
        except Exception as e:
            logger.error(f"❌ 新闻数据获取失败: {e}")
            return []
    
    def _create_fallback_data(self, symbol: str, error: str) -> Dict[str, Any]:
        """创建降级数据"""
        return {
            "symbol": symbol,
            "error": error,
            "data_source": "fallback",
            "timestamp": datetime.now().isoformat(),
            "market_data": {
                "price": "N/A",
                "change": "N/A",
                "volume": "N/A"
            },
            "message": "数据源暂时不可用，请稍后重试"
        }
    
    async def _get_tushare_data(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Tushare数据获取实现"""
        # 实现Tushare数据获取逻辑
        ts = self.clients["tushare"]
        # 这里添加具体的Tushare API调用
        return {"data_source": "tushare", "symbol": symbol}
    
    async def _get_akshare_data(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """AKShare数据获取实现"""
        # 实现AKShare数据获取逻辑
        ak = self.clients["akshare"]
        # 这里添加具体的AKShare API调用
        return {"data_source": "akshare", "symbol": symbol}
    
    async def _get_finnhub_data(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """FinnHub数据获取实现"""
        client = self.clients["finnhub"]
        
        # 获取基本报价
        quote = client.quote(symbol)
        
        # 获取公司基本信息
        profile = client.company_profile2(symbol=symbol)
        
        # 获取新闻
        news = client.company_news(symbol, _from=start_date, to=end_date)
        
        return {
            "data_source": "finnhub",
            "symbol": symbol,
            "quote": quote,
            "profile": profile,
            "news": news[:5],  # 限制新闻数量
            "timestamp": datetime.now().isoformat()
        }
    
    async def _get_yfinance_data(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Yahoo Finance数据获取实现"""
        yf = self.clients["yfinance"]
        ticker = yf.Ticker(symbol)
        
        # 获取历史数据
        hist = ticker.history(start=start_date, end=end_date)
        
        # 获取信息
        info = ticker.info
        
        return {
            "data_source": "yfinance",
            "symbol": symbol,
            "history": hist.to_dict() if not hist.empty else {},
            "info": info,
            "timestamp": datetime.now().isoformat()
        }
    
    def _is_chinese_query(self, query: str) -> bool:
        """检测是否为中文查询"""
        import re
        return bool(re.search(r'[\u4e00-\u9fff]', query))
    
    def _deduplicate_and_sort_news(self, news_list: List[Dict]) -> List[Dict]:
        """新闻去重和排序"""
        seen_titles = set()
        unique_news = []
        
        for news in news_list:
            title = news.get("title", "")
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_news.append(news)
        
        # 按时间排序
        return sorted(unique_news, key=lambda x: x.get("timestamp", ""), reverse=True) 