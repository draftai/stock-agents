"""
性能优化器 - 提升工作流执行速度
"""

import asyncio
import time
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from dataclasses import dataclass

@dataclass
class OptimizationConfig:
    """优化配置"""
    enable_caching: bool = True
    enable_parallel: bool = True
    max_parallel_tasks: int = 4
    timeout_seconds: int = 300
    batch_size: int = 5

class PerformanceOptimizer:
    """性能优化器"""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.cache = {}
        self.logger = logging.getLogger(__name__)
    
    def cache_result(self, key: str, result: Any, ttl: int = 3600):
        """缓存结果"""
        if not self.config.enable_caching:
            return
        
        self.cache[key] = {
            'result': result,
            'timestamp': time.time(),
            'ttl': ttl
        }
    
    def get_cached_result(self, key: str) -> Optional[Any]:
        """获取缓存结果"""
        if not self.config.enable_caching or key not in self.cache:
            return None
        
        cached = self.cache[key]
        if time.time() - cached['timestamp'] > cached['ttl']:
            del self.cache[key]
            return None
        
        return cached['result']
    
    async def parallel_execute(self, tasks: List[Dict], task_func) -> List[Any]:
        """并行执行任务"""
        if not self.config.enable_parallel or len(tasks) <= 1:
            # 串行执行
            results = []
            for task in tasks:
                result = await task_func(task)
                results.append(result)
            return results
        
        # 并行执行
        semaphore = asyncio.Semaphore(self.config.max_parallel_tasks)
        
        async def bounded_task(task):
            async with semaphore:
                return await task_func(task)
        
        try:
            results = await asyncio.gather(
                *[bounded_task(task) for task in tasks],
                return_exceptions=True
            )
            
            # 处理异常
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    self.logger.warning(f"任务 {i} 执行失败: {result}")
                    processed_results.append(None)
                else:
                    processed_results.append(result)
            
            return processed_results
            
        except Exception as e:
            self.logger.error(f"并行执行失败: {e}")
            # 降级到串行执行
            return await self.parallel_execute(tasks, task_func)
    
    def batch_process(self, items: List[Any], batch_size: Optional[int] = None) -> List[List[Any]]:
        """批处理分组"""
        if batch_size is None:
            batch_size = self.config.batch_size
        
        batches = []
        for i in range(0, len(items), batch_size):
            batches.append(items[i:i + batch_size])
        
        return batches
    
    def optimize_llm_calls(self, prompts: List[str]) -> List[str]:
        """优化LLM调用"""
        # 合并相似的prompt以减少API调用
        optimized_prompts = []
        
        # 简单的去重和合并逻辑
        seen_prompts = set()
        for prompt in prompts:
            if prompt not in seen_prompts:
                optimized_prompts.append(prompt)
                seen_prompts.add(prompt)
        
        return optimized_prompts
    
    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()

class WorkflowAccelerator:
    """工作流加速器"""
    
    def __init__(self, optimization_config: OptimizationConfig):
        self.optimizer = PerformanceOptimizer(optimization_config)
        self.performance_metrics = {}
    
    async def accelerate_theme_discovery(self, agent, state):
        """加速主题发现"""
        cache_key = f"theme_discovery_{state.input_direction}"
        cached_result = self.optimizer.get_cached_result(cache_key)
        
        if cached_result:
            state.high_potential_themes = cached_result
            state.log("WorkflowAccelerator", "使用缓存的主题发现结果")
            return state
        
        # 执行主题发现
        start_time = time.time()
        result_state = await agent.run_with_monitoring(state)
        execution_time = time.time() - start_time
        
        # 缓存结果
        self.optimizer.cache_result(cache_key, result_state.high_potential_themes, ttl=1800)
        
        # 记录性能
        self.performance_metrics['theme_discovery'] = execution_time
        
        return result_state
    
    async def accelerate_company_analysis(self, agent, state):
        """加速公司分析"""
        tickers = state.initial_ticker_pool
        if not tickers:
            return state
        
        # 批处理股票分析
        batches = self.optimizer.batch_process(tickers, batch_size=5)
        
        start_time = time.time()
        
        # 并行处理批次
        async def process_batch(batch):
            batch_state = state.__class__(run_id=f"{state.run_id}_batch")
            batch_state.initial_ticker_pool = batch
            batch_state.input_direction = state.input_direction
            
            result = await agent.run_with_monitoring(batch_state)
            return result.intelligence_dossiers
        
        batch_results = await self.optimizer.parallel_execute(
            [{'batch': batch} for batch in batches],
            lambda task: process_batch(task['batch'])
        )
        
        # 合并结果
        combined_dossiers = {}
        for batch_result in batch_results:
            if batch_result:
                combined_dossiers.update(batch_result)
        
        state.intelligence_dossiers = combined_dossiers
        
        execution_time = time.time() - start_time
        self.performance_metrics['company_analysis'] = execution_time
        
        state.log("WorkflowAccelerator", f"并行处理完成，分析了 {len(combined_dossiers)} 只股票，耗时 {execution_time:.2f}秒")
        
        return state
    
    def get_performance_report(self) -> Dict[str, Any]:
        """获取性能报告"""
        total_time = sum(self.performance_metrics.values())
        
        return {
            'total_execution_time': total_time,
            'stage_metrics': self.performance_metrics,
            'cache_hits': len(self.optimizer.cache),
            'optimization_enabled': self.optimizer.config.enable_parallel
        }

# 预设的优化配置
class OptimizationPresets:
    """优化预设"""
    
    FAST = OptimizationConfig(
        enable_caching=True,
        enable_parallel=True,
        max_parallel_tasks=6,
        timeout_seconds=180,
        batch_size=3
    )
    
    BALANCED = OptimizationConfig(
        enable_caching=True,
        enable_parallel=True,
        max_parallel_tasks=4,
        timeout_seconds=300,
        batch_size=5
    )
    
    THOROUGH = OptimizationConfig(
        enable_caching=False,
        enable_parallel=True,
        max_parallel_tasks=2,
        timeout_seconds=600,
        batch_size=8
    ) 