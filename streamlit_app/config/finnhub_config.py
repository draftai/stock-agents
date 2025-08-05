"""
Finnhub API配置文件
"""

import os
from typing import Optional

def get_finnhub_config() -> dict:
    """获取Finnhub API配置"""
    
    # 从环境变量获取API密钥
    api_key = os.getenv('FINNHUB_API_KEY')
    
    if not api_key:
        print("⚠️ 未找到FINNHUB_API_KEY环境变量")
        print("请按以下步骤配置Finnhub API：")
        print("1. 访问 https://finnhub.io/ 注册账号")
        print("2. 获取免费API密钥")
        print("3. 设置环境变量: export FINNHUB_API_KEY=your_api_key")
        print("4. 或在.env文件中添加: FINNHUB_API_KEY=your_api_key")
    
    return {
        'finnhub_api_key': api_key,
        'finnhub_base_url': 'https://finnhub.io/api/v1',
        'rate_limit': 60,  # 每分钟请求限制
        'timeout': 30  # 请求超时时间（秒）
    }

def validate_finnhub_config() -> bool:
    """验证Finnhub配置是否有效"""
    config = get_finnhub_config()
    return bool(config.get('finnhub_api_key'))

def get_finnhub_api_key() -> Optional[str]:
    """获取Finnhub API密钥"""
    return get_finnhub_config().get('finnhub_api_key') 