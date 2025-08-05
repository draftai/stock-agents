"""
股票代码映射服务
支持富途代码到Yahoo Finance代码的转换
"""
import re
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
import json
import os

logger = logging.getLogger(__name__)

@dataclass
class TickerInfo:
    """股票代码信息"""
    futu_code: str
    yahoo_code: str
    market: str
    instrument_type: str
    name: str

class TickerMapper:
    """智能股票代码映射器"""
    
    def __init__(self, cache_file: str = 'data/ticker_cache.json'):
        self.cache_file = cache_file
        self.cache = self._load_cache()
        self.static_mappings = {
            'HK.00700': {'yahoo': '0700.HK', 'market': 'HK', 'name': '腾讯控股'},
            'HK.09988': {'yahoo': '9988.HK', 'market': 'HK', 'name': '阿里巴巴-SW'},
            'US.AAPL': {'yahoo': 'AAPL', 'market': 'US', 'name': 'Apple Inc.'},
            'US.NVDA': {'yahoo': 'NVDA', 'market': 'US', 'name': 'NVIDIA Corporation'},
        }
    
    def _load_cache(self) -> Dict[str, Any]:
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"加载缓存文件失败: {e}")
        return {}
    
    def _save_cache(self):
        try:
            os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存缓存文件失败: {e}")
    
    def get_yahoo_ticker(self, futu_code: str, stock_name: str = '', instrument_type: str = 'STOCK') -> Optional[str]:
        logger.info(f"获取Yahoo代码: {futu_code}, 名称: {stock_name}, 类型: {instrument_type}")
        cache_key = f"{futu_code}_{stock_name}_{instrument_type}"
        if cache_key in self.cache:
            logger.info(f"从缓存获取: {self.cache[cache_key]}")
            return self.cache[cache_key]
        
        yahoo_code = None
        if instrument_type == 'OPTION':
            yahoo_code = self._handle_option_code(futu_code)
        else:
            yahoo_code = self._handle_stock_code(futu_code)
        
        if yahoo_code:
            if self._validate_yahoo_ticker(yahoo_code):
                self.cache[cache_key] = yahoo_code
                self._save_cache()
                logger.info(f"成功映射: {futu_code} -> {yahoo_code}")
                return yahoo_code
            else:
                logger.warning(f"Yahoo代码验证失败: {yahoo_code}")
        
        logger.warning(f"无法映射代码: {futu_code}")
        return None
    
    def _handle_stock_code(self, futu_code: str) -> Optional[str]:
        if futu_code in self.static_mappings:
            return self.static_mappings[futu_code]['yahoo']
        
        market, code = futu_code.split('.', 1)
        if market == 'HK':
            return f"{code.zfill(4)}.HK"
        elif market == 'US':
            return code
        elif market == 'SH':
            return f"{code}.SS"
        elif market == 'SZ':
            return f"{code}.SZ"
        return code
    
    def _handle_option_code(self, futu_code: str) -> Optional[str]:
        """
        将富途期权代码转换为Yahoo Finance格式
        Futu: US.NVDA260320C100000 (Strike 100)
        Yahoo: NVDA260320C00100000
        """
        parts = futu_code.split('.')
        if len(parts) != 2:
            return None
        
        market, code_part = parts
        if market != 'US':
            return None # 目前只支持美股期权

        match = re.match(r'^([A-Z]+)(\d{6})([CP])(\d+)$', code_part)
        if not match:
            return None
            
        underlying, date_part, option_type, strike_part = match.groups()
        
        # strike_part 已经是行权价 * 1000
        strike_val = int(strike_part)
        
        yahoo_code = f"{underlying}{date_part}{option_type}{strike_val:08d}"
        return yahoo_code
    
    def _validate_yahoo_ticker(self, yahoo_code: str) -> bool:
        try:
            import yfinance as yf
            ticker = yf.Ticker(yahoo_code)
            hist = ticker.history(period="5d")
            if not hist.empty:
                return True
            info = ticker.info
            if info and info.get('regularMarketPrice') is not None:
                return True
            return False
        except Exception:
            return False

# 全局实例
ticker_mapper = TickerMapper()