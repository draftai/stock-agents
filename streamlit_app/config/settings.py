from typing import Dict, Any
import os
from pathlib import Path

class Config:
    """配置管理类"""
    
    def __init__(self):
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        return {
            "llm": {
                "provider": os.getenv("LLM_PROVIDER", "google"),
                "model": os.getenv("LLM_MODEL", "gemini-2.5-pro"),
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
                "retry_attempts": int(os.getenv("ANALYSIS_RETRIES", "3"))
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
                "cache_dir": os.getenv("CACHE_DIR", "./cache")
            },
            "logging": {
                "level": os.getenv("LOG_LEVEL", "INFO"),
                "file_enabled": os.getenv("LOG_FILE_ENABLED", "true").lower() == "true",
                "log_dir": os.getenv("LOG_DIR", "./logs")
            },
            "data": {
                "output_dir": os.getenv("OUTPUT_DIR", "./outputs"),
                "backup_enabled": os.getenv("BACKUP_ENABLED", "true").lower() == "true"
            }
        }
    
    def validate(self) -> bool:
        """验证配置完整性"""
        errors = []
        
        # 检查必需的API Keys
        if not self.config["api_keys"]["google"]:
            errors.append("缺少 GOOGLE_API_KEY 环境变量")
        
        if not self.config["api_keys"]["finnhub"]:
            errors.append("缺少 FINNHUB_API_KEY 环境变量")
        
        # 检查目录权限
        for dir_key in ["cache_dir", "log_dir", "output_dir"]:
            if dir_key in ["cache_dir"]:
                dir_path = self.config["cache"][dir_key.replace("_dir", "")+"_dir"]
            elif dir_key in ["log_dir"]:
                dir_path = self.config["logging"][dir_key]
            else:
                dir_path = self.config["data"][dir_key]
            
            try:
                Path(dir_path).mkdir(parents=True, exist_ok=True)
            except Exception as e:
                errors.append(f"无法创建目录 {dir_path}: {str(e)}")
        
        if errors:
            raise ValueError("配置验证失败:\n" + "\n".join(f"- {error}" for error in errors))
        
        return True
    
    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """获取特定Agent的配置"""
        base_config = {
            "llm": self.config["llm"],
            "api_keys": self.config["api_keys"],
            "cache": self.config["cache"]
        }
        
        # 根据Agent类型添加特定配置
        if agent_name == "ThemeDiscoveryAgent":
            base_config["theme_discovery"] = self.config["theme_discovery"]
        elif agent_name == "AnalysisTeam":
            base_config["analysis"] = self.config["analysis"]
        elif agent_name == "RatingAgent":
            base_config["rating"] = self.config["rating"]
        
        return base_config

def get_default_config() -> Dict[str, Any]:
    """获取默认配置（向后兼容）"""
    config = Config()
    config.validate()
    return config.config

def load_config_from_file(config_path: str) -> Dict[str, Any]:
    """从文件加载配置"""
    import json
    import yaml
    
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    if config_path.suffix.lower() == '.json':
        with open(config_path, 'r', encoding='utf-8') as f:
            file_config = json.load(f)
    elif config_path.suffix.lower() in ['.yml', '.yaml']:
        with open(config_path, 'r', encoding='utf-8') as f:
            file_config = yaml.safe_load(f)
    else:
        raise ValueError(f"不支持的配置文件格式: {config_path.suffix}")
    
    # 合并环境变量配置和文件配置
    env_config = Config()._load_config()
    
    def merge_configs(env_cfg, file_cfg):
        """递归合并配置"""
        for key, value in file_cfg.items():
            if key in env_cfg and isinstance(env_cfg[key], dict) and isinstance(value, dict):
                merge_configs(env_cfg[key], value)
            else:
                env_cfg[key] = value
        return env_cfg
    
    return merge_configs(env_config, file_config) 