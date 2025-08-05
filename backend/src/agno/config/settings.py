from typing import Dict, Any
import os
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class Config:
    """配置管理类 - 支持完整市场数据架构"""
    
    def __init__(self):
        self.config = self._load_config()
        self._validate_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        return {
            "llm": {
                "provider": os.getenv("LLM_PROVIDER", "google"),
                "model": os.getenv("LLM_MODEL", "gemini-2.0-flash-exp"),
                "api_key": os.getenv("GOOGLE_API_KEY"),
                "temperature": float(os.getenv("LLM_TEMPERATURE", "0.1")),
                "max_tokens": int(os.getenv("LLM_MAX_TOKENS", "100000"))
            },
            
            "theme_discovery": {
                "min_confidence_score": float(os.getenv("THEME_MIN_CONFIDENCE", "7.0")),
                "max_themes": int(os.getenv("THEME_MAX_COUNT", "10")),
                "news_lookback_days": int(os.getenv("NEWS_LOOKBACK_DAYS", "30"))
            },
            
            "analysis": {
                "parallel_workers": int(os.getenv("ANALYSIS_WORKERS", "4")),
                "timeout_seconds": int(os.getenv("ANALYSIS_TIMEOUT", "300")),
                "retry_attempts": int(os.getenv("ANALYSIS_RETRIES", "3")),
                "max_companies": int(os.getenv("MAX_COMPANIES", "20"))
            },
            
            "rating": {
                "tier_thresholds": {
                    "core_engine": float(os.getenv("TIER_CORE_THRESHOLD", "0.8")),
                    "strong_contenders": float(os.getenv("TIER_STRONG_THRESHOLD", "0.6"))
                }
            },
            
            "api_keys": {
                # 全球数据源
                "finnhub": os.getenv("FINNHUB_API_KEY"),
                "google": os.getenv("GOOGLE_API_KEY"),
                "alpha_vantage": os.getenv("ALPHA_VANTAGE_API_KEY"),
                "yahoo_finance": True,  # Yahoo Finance不需要API Key
                
                # 中国数据源
                "tushare": os.getenv("TUSHARE_API_KEY"),
                "akshare": True,  # AKShare不需要API Key
                "baostock": True,  # BaoStock不需要API Key
                
                # 新闻数据源
                "news_api": os.getenv("NEWS_API_KEY"),
                "reddit_client_id": os.getenv("REDDIT_CLIENT_ID"),
                "reddit_client_secret": os.getenv("REDDIT_CLIENT_SECRET"),
                
                # 搜索工具
                "duckduckgo": True  # DuckDuckGo不需要API Key
            },
            
            "cache": {
                "enabled": os.getenv("CACHE_ENABLED", "true").lower() == "true",
                "ttl_hours": int(os.getenv("CACHE_TTL_HOURS", "24")),
                "cache_dir": os.getenv("CACHE_DIR", "./cache"),
                "memory_cache_size": int(os.getenv("MEMORY_CACHE_SIZE", "1000"))
            },
            
            "data_sources": {
                # A股数据源优先级
                "a_stock_priority": [
                    "tushare",
                    "akshare", 
                    "baostock"
                ],
                
                # 港股数据源优先级
                "hk_stock_priority": [
                    "akshare",
                    "yahoo_finance"
                ],
                
                # 美股数据源优先级
                "us_stock_priority": [
                    "finnhub",
                    "yahoo_finance",
                    "alpha_vantage"
                ],
                
                # 新闻数据源优先级
                "news_priority": [
                    "finnhub_news",
                    "google_news",
                    "reddit",
                    "chinese_finance"
                ]
            },
            
            "market_detection": {
                # 市场识别规则
                "a_stock_patterns": [
                    r"^\d{6}$",  # 6位数字
                    r"^\d{6}\.(SZ|SH)$"  # 带交易所后缀
                ],
                "hk_stock_patterns": [
                    r"^\d{4}\.HK$",  # 港股格式
                    r"^0\d{3}$"  # 4位数字以0开头
                ],
                "us_stock_patterns": [
                    r"^[A-Z]{1,5}$"  # 1-5个大写字母
                ]
            },
            
            "performance": {
                "enable_parallel": os.getenv("ENABLE_PARALLEL", "true").lower() == "true",
                "enable_caching": os.getenv("ENABLE_CACHING", "true").lower() == "true",
                "batch_size": int(os.getenv("BATCH_SIZE", "5")),
                "request_delay": float(os.getenv("REQUEST_DELAY", "0.1"))
            },
            
            "logging": {
                "level": os.getenv("LOG_LEVEL", "INFO"),
                "file": os.getenv("LOG_FILE", "logs/agno_system.log"),
                "max_size": int(os.getenv("LOG_MAX_SIZE", "10485760")),  # 10MB
                "backup_count": int(os.getenv("LOG_BACKUP_COUNT", "3"))
            }
        }
    
    def _validate_config(self):
        """验证配置"""
        required_keys = [
            ("llm", "api_key"),
            ("api_keys", "google")
        ]
        
        missing_keys = []
        for section, key in required_keys:
            if not self.config.get(section, {}).get(key):
                missing_keys.append(f"{section}.{key}")
        
        if missing_keys:
            logger.warning(f"⚠️ 缺少必需的配置项: {', '.join(missing_keys)}")
    
    def get_data_source_config(self, market_type: str) -> Dict[str, Any]:
        """获取特定市场的数据源配置"""
        priority_key = f"{market_type}_priority"
        return {
            "priority": self.config["data_sources"].get(priority_key, []),
            "api_keys": self.config["api_keys"],
            "performance": self.config["performance"]
        }
    
    def is_api_available(self, api_name: str) -> bool:
        """检查API是否可用"""
        api_key = self.config["api_keys"].get(api_name)
        
        # 对于不需要API Key的服务，返回True
        if api_key is True:
            return True
        
        # 对于需要API Key的服务，检查是否已设置
        return bool(api_key and api_key.strip())
    
    def get_available_data_sources(self, market_type: str) -> list:
        """获取可用的数据源列表"""
        priority_key = f"{market_type}_priority"
        all_sources = self.config["data_sources"].get(priority_key, [])
        
        available_sources = []
        for source in all_sources:
            if self.is_api_available(source):
                available_sources.append(source)
        
        return available_sources
    
    def validate(self):
        """验证配置完整性"""
        validation_results = {
            "valid": True,
            "warnings": [],
            "errors": []
        }
        
        # 检查LLM配置
        if not self.config["llm"]["api_key"]:
            validation_results["errors"].append("LLM API密钥未设置")
            validation_results["valid"] = False
        
        # 检查数据源可用性
        for market in ["a_stock", "hk_stock", "us_stock"]:
            available = self.get_available_data_sources(market)
            if not available:
                validation_results["warnings"].append(f"{market}市场无可用数据源")
        
        # 检查缓存目录
        cache_dir = Path(self.config["cache"]["cache_dir"])
        try:
            cache_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            validation_results["warnings"].append(f"缓存目录创建失败: {e}")
        
        return validation_results

def get_default_config() -> Dict[str, Any]:
    """获取默认配置"""
    return Config().config

def load_config_from_file(config_path: str) -> Dict[str, Any]:
    """从文件加载配置"""
    import yaml
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            file_config = yaml.safe_load(f)
        
        # 合并默认配置和文件配置
        default_config = get_default_config()
        
        def deep_merge(default: dict, override: dict) -> dict:
            result = default.copy()
            for key, value in override.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = deep_merge(result[key], value)
                else:
                    result[key] = value
            return result
        
        return deep_merge(default_config, file_config)
        
    except Exception as e:
        logger.error(f"配置文件加载失败: {e}")
        return get_default_config()
