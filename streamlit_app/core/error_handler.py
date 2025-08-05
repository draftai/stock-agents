"""
错误处理和重试机制模块
"""

import time
import asyncio
from typing import Any, Callable, Optional, Dict
import logging
from functools import wraps

class RetryConfig:
    """重试配置"""
    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        timeout: Optional[float] = None
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.timeout = timeout

class ErrorHandler:
    """统一错误处理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def handle_network_error(self, error: Exception) -> Dict[str, Any]:
        """处理网络相关错误"""
        error_msg = str(error)
        
        if "timeout" in error_msg.lower():
            return {
                "type": "timeout",
                "message": "网络请求超时，请检查网络连接",
                "suggestion": "请稍后重试或检查网络设置",
                "retry_recommended": True
            }
        elif "connection" in error_msg.lower():
            return {
                "type": "connection",
                "message": "网络连接失败",
                "suggestion": "请检查网络连接状态",
                "retry_recommended": True
            }
        else:
            return {
                "type": "network_unknown",
                "message": f"网络错误: {error_msg}",
                "suggestion": "请检查网络设置后重试",
                "retry_recommended": True
            }
    
    def handle_api_error(self, error: Exception, api_name: str) -> Dict[str, Any]:
        """处理API相关错误"""
        error_msg = str(error)
        
        if "api key" in error_msg.lower() or "unauthorized" in error_msg.lower():
            return {
                "type": "api_auth",
                "message": f"{api_name} API认证失败",
                "suggestion": f"请检查{api_name}_API_KEY环境变量设置",
                "retry_recommended": False
            }
        elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
            return {
                "type": "api_quota",
                "message": f"{api_name} API配额不足",
                "suggestion": "请检查API配额或稍后重试",
                "retry_recommended": True
            }
        elif "server" in error_msg.lower() or "disconnected" in error_msg.lower():
            return {
                "type": "api_server",
                "message": f"{api_name} API服务器错误",
                "suggestion": "API服务器暂时不可用，请稍后重试",
                "retry_recommended": True
            }
        else:
            return {
                "type": "api_unknown",
                "message": f"{api_name} API错误: {error_msg}",
                "suggestion": "请检查API配置后重试",
                "retry_recommended": True
            }

def async_retry(config: RetryConfig = None):
    """异步重试装饰器"""
    if config is None:
        config = RetryConfig()
    
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(config.max_attempts):
                try:
                    if config.timeout:
                        return await asyncio.wait_for(
                            func(*args, **kwargs), 
                            timeout=config.timeout
                        )
                    else:
                        return await func(*args, **kwargs)
                        
                except Exception as e:
                    last_exception = e
                    
                    # 最后一次尝试，不再重试
                    if attempt == config.max_attempts - 1:
                        break
                    
                    # 计算延迟时间
                    delay = min(
                        config.base_delay * (config.exponential_base ** attempt),
                        config.max_delay
                    )
                    
                    logging.warning(
                        f"Attempt {attempt + 1}/{config.max_attempts} failed: {str(e)}. "
                        f"Retrying in {delay:.2f}s..."
                    )
                    
                    await asyncio.sleep(delay)
            
            # 所有重试都失败了
            raise last_exception
        
        return wrapper
    return decorator

def sync_retry(config: RetryConfig = None):
    """同步重试装饰器"""
    if config is None:
        config = RetryConfig()
    
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(config.max_attempts):
                try:
                    return func(*args, **kwargs)
                        
                except Exception as e:
                    last_exception = e
                    
                    # 最后一次尝试，不再重试
                    if attempt == config.max_attempts - 1:
                        break
                    
                    # 计算延迟时间
                    delay = min(
                        config.base_delay * (config.exponential_base ** attempt),
                        config.max_delay
                    )
                    
                    logging.warning(
                        f"Attempt {attempt + 1}/{config.max_attempts} failed: {str(e)}. "
                        f"Retrying in {delay:.2f}s..."
                    )
                    
                    time.sleep(delay)
            
            # 所有重试都失败了
            raise last_exception
        
        return wrapper
    return decorator

class GracefulFallback:
    """优雅降级处理"""
    
    @staticmethod
    def fallback_search_results(query: str) -> list:
        """搜索失败时的降级结果"""
        return [
            {
                "title": f"关于 {query} 的相关信息",
                "body": f"由于网络问题，无法获取 {query} 的实时搜索结果。建议手动搜索相关信息。",
                "href": f"https://www.google.com/search?q={query}"
            }
        ]
    
    @staticmethod
    def fallback_themes(direction: str) -> list:
        """主题发现失败时的降级结果 - 移除硬编码"""
        # 不再提供虚假主题，而是返回错误提示
        return [{
            "theme_name": f"无法分析{direction}主题",
            "theme_description": "主题发现失败，请检查数据源配置或网络连接",
            "confidence_score": 0.0,
            "key_catalysts": "数据源不可用",
            "error": "主题发现需要有效的数据源支持"
        }]
    
    @staticmethod
    def fallback_companies(theme: str) -> list:
        """公司发现失败时的降级结果 - 移除硬编码"""
        # 不再提供虚假公司数据
        return [{
            "ticker": "ERROR",
            "company_name": f"无法获取{theme}相关公司",
            "description": "公司数据获取失败，请检查数据源配置",
            "error": "需要有效的数据源支持"
        }]

# 预定义的重试配置
NETWORK_RETRY_CONFIG = RetryConfig(
    max_attempts=3,
    base_delay=2.0,
    max_delay=10.0,
    timeout=30.0
)

API_RETRY_CONFIG = RetryConfig(
    max_attempts=2,
    base_delay=1.0,
    max_delay=5.0,
    timeout=60.0
)

SEARCH_RETRY_CONFIG = RetryConfig(
    max_attempts=2,
    base_delay=3.0,
    max_delay=15.0,
    timeout=20.0
) 