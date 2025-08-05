import json
import pickle
import hashlib
import os
from typing import Any, Dict, Optional, Union
from datetime import datetime, timedelta
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class MultiLayerCacheManager:
    """多层缓存管理器 - 支持内存、文件、数据库缓存的降级机制"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.cache_enabled = config.get("cache", {}).get("enabled", True)
        self.ttl_hours = config.get("cache", {}).get("ttl_hours", 24)
        self.cache_dir = Path(config.get("cache", {}).get("cache_dir", "./cache"))
        
        # 初始化缓存层
        self.memory_cache = {}  # L1: 内存缓存
        self.file_cache_enabled = True  # L2: 文件缓存
        self.db_cache_enabled = False   # L3: 数据库缓存 (可选)
        
        # 创建缓存目录
        self._init_cache_directories()
    
    def _init_cache_directories(self):
        """初始化缓存目录"""
        if not self.cache_enabled:
            return
            
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            
            # 创建分类子目录
            subdirs = ["stock_data", "news_data", "analysis_results", "llm_responses"]
            for subdir in subdirs:
                (self.cache_dir / subdir).mkdir(exist_ok=True)
            
            logger.info(f"✅ 缓存目录初始化完成: {self.cache_dir}")
            
        except Exception as e:
            logger.warning(f"⚠️ 缓存目录创建失败: {e}")
            self.file_cache_enabled = False
    
    def _generate_cache_key(self, key_data: Union[str, Dict]) -> str:
        """生成缓存键"""
        if isinstance(key_data, str):
            raw_key = key_data
        else:
            raw_key = json.dumps(key_data, sort_keys=True, ensure_ascii=False)
        
        return hashlib.md5(raw_key.encode('utf-8')).hexdigest()
    
    def _is_cache_valid(self, cache_entry: Dict) -> bool:
        """检查缓存是否有效"""
        if not cache_entry or "timestamp" not in cache_entry:
            return False
        
        cache_time = datetime.fromisoformat(cache_entry["timestamp"])
        expiry_time = cache_time + timedelta(hours=self.ttl_hours)
        
        return datetime.now() < expiry_time
    
    async def get(self, key: Union[str, Dict], category: str = "default") -> Optional[Any]:
        """获取缓存数据 - 多层查找"""
        if not self.cache_enabled:
            return None
        
        cache_key = self._generate_cache_key(key)
        
        try:
            # L1: 内存缓存查找
            if cache_key in self.memory_cache:
                cache_entry = self.memory_cache[cache_key]
                if self._is_cache_valid(cache_entry):
                    logger.debug(f"💾 内存缓存命中: {cache_key[:8]}...")
                    return cache_entry["data"]
                else:
                    # 清理过期的内存缓存
                    del self.memory_cache[cache_key]
            
            # L2: 文件缓存查找
            if self.file_cache_enabled:
                file_data = await self._get_from_file_cache(cache_key, category)
                if file_data:
                    # 回填到内存缓存
                    self.memory_cache[cache_key] = file_data
                    logger.debug(f"📁 文件缓存命中: {cache_key[:8]}...")
                    return file_data["data"]
            
            # L3: 数据库缓存查找 (可选)
            if self.db_cache_enabled:
                db_data = await self._get_from_db_cache(cache_key, category)
                if db_data:
                    # 回填到上层缓存
                    self.memory_cache[cache_key] = db_data
                    await self._save_to_file_cache(cache_key, category, db_data)
                    logger.debug(f"🗄️ 数据库缓存命中: {cache_key[:8]}...")
                    return db_data["data"]
            
            logger.debug(f"❌ 缓存未命中: {cache_key[:8]}...")
            return None
            
        except Exception as e:
            logger.warning(f"⚠️ 缓存获取失败: {e}")
            return None
    
    async def set(self, key: Union[str, Dict], data: Any, category: str = "default") -> bool:
        """设置缓存数据 - 多层写入"""
        if not self.cache_enabled:
            return False
        
        cache_key = self._generate_cache_key(key)
        cache_entry = {
            "data": data,
            "timestamp": datetime.now().isoformat(),
            "category": category,
            "key": cache_key
        }
        
        try:
            # L1: 写入内存缓存
            self.memory_cache[cache_key] = cache_entry
            
            # L2: 写入文件缓存
            if self.file_cache_enabled:
                await self._save_to_file_cache(cache_key, category, cache_entry)
            
            # L3: 写入数据库缓存 (可选)
            if self.db_cache_enabled:
                await self._save_to_db_cache(cache_key, category, cache_entry)
            
            logger.debug(f"💾 缓存保存成功: {cache_key[:8]}...")
            return True
            
        except Exception as e:
            logger.warning(f"⚠️ 缓存保存失败: {e}")
            return False
    
    async def _get_from_file_cache(self, cache_key: str, category: str) -> Optional[Dict]:
        """从文件缓存获取数据"""
        try:
            cache_file = self.cache_dir / category / f"{cache_key}.json"
            
            if not cache_file.exists():
                return None
            
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_entry = json.load(f)
            
            if self._is_cache_valid(cache_entry):
                return cache_entry
            else:
                # 删除过期文件
                cache_file.unlink(missing_ok=True)
                return None
                
        except Exception as e:
            logger.debug(f"文件缓存读取失败: {e}")
            return None
    
    async def _save_to_file_cache(self, cache_key: str, category: str, cache_entry: Dict) -> bool:
        """保存数据到文件缓存"""
        try:
            cache_file = self.cache_dir / category / f"{cache_key}.json"
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_entry, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            logger.debug(f"文件缓存保存失败: {e}")
            return False
    
    async def _get_from_db_cache(self, cache_key: str, category: str) -> Optional[Dict]:
        """从数据库缓存获取数据 (可选实现)"""
        # 这里可以实现MongoDB、Redis等数据库缓存
        return None
    
    async def _save_to_db_cache(self, cache_key: str, category: str, cache_entry: Dict) -> bool:
        """保存数据到数据库缓存 (可选实现)"""
        # 这里可以实现MongoDB、Redis等数据库缓存
        return True
    
    def clear_cache(self, category: str = None):
        """清空缓存"""
        try:
            # 清空内存缓存
            if category:
                # 清空特定分类的缓存
                keys_to_remove = [
                    key for key, entry in self.memory_cache.items()
                    if entry.get("category") == category
                ]
                for key in keys_to_remove:
                    del self.memory_cache[key]
            else:
                # 清空所有内存缓存
                self.memory_cache.clear()
            
            # 清空文件缓存
            if self.file_cache_enabled and category:
                category_dir = self.cache_dir / category
                if category_dir.exists():
                    for cache_file in category_dir.glob("*.json"):
                        cache_file.unlink(missing_ok=True)
            
            logger.info(f"🗑️ 缓存清理完成: {category or '全部'}")
            
        except Exception as e:
            logger.warning(f"⚠️ 缓存清理失败: {e}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        stats = {
            "memory_cache_size": len(self.memory_cache),
            "cache_enabled": self.cache_enabled,
            "file_cache_enabled": self.file_cache_enabled,
            "db_cache_enabled": self.db_cache_enabled,
            "ttl_hours": self.ttl_hours,
            "cache_dir": str(self.cache_dir)
        }
        
        # 统计文件缓存
        if self.file_cache_enabled and self.cache_dir.exists():
            file_count = 0
            for subdir in self.cache_dir.iterdir():
                if subdir.is_dir():
                    file_count += len(list(subdir.glob("*.json")))
            stats["file_cache_size"] = file_count
        
        return stats
