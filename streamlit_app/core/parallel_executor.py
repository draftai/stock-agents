"""
并行执行器 - 优化多Agent并行处理性能
"""

import asyncio
import time
from typing import List, Dict, Any, Callable, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from dataclasses import dataclass

@dataclass
class ParallelTask:
    """并行任务定义"""
    name: str
    func: Callable
    args: tuple = ()
    kwargs: dict = None
    timeout: Optional[float] = None
    priority: int = 0  # 优先级，数字越小优先级越高

    def __post_init__(self):
        if self.kwargs is None:
            self.kwargs = {}

class ParallelExecutor:
    """并行执行器"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.logger = logging.getLogger(__name__)
    
    async def execute_parallel_async(
        self, 
        tasks: List[ParallelTask],
        return_exceptions: bool = True
    ) -> Dict[str, Any]:
        """异步并行执行任务"""
        results = {}
        
        # 按优先级排序
        tasks.sort(key=lambda x: x.priority)
        
        # 创建异步任务
        async_tasks = []
        for task in tasks:
            if asyncio.iscoroutinefunction(task.func):
                # 异步函数
                coro = task.func(*task.args, **task.kwargs)
                if task.timeout:
                    coro = asyncio.wait_for(coro, timeout=task.timeout)
                async_tasks.append((task.name, coro))
            else:
                # 同步函数，转为异步
                async_tasks.append((
                    task.name, 
                    self._run_sync_in_executor(task)
                ))
        
        # 并行执行
        start_time = time.time()
        
        try:
            # 使用gather并行执行所有任务
            task_results = await asyncio.gather(
                *[task[1] for task in async_tasks],
                return_exceptions=return_exceptions
            )
            
            # 组装结果
            for i, (task_name, _) in enumerate(async_tasks):
                results[task_name] = task_results[i]
            
            execution_time = time.time() - start_time
            self.logger.info(f"并行执行完成: {len(tasks)} 个任务，耗时 {execution_time:.2f}秒")
            
        except Exception as e:
            self.logger.error(f"并行执行失败: {e}")
            raise
        
        return results
    
    def execute_parallel_sync(
        self, 
        tasks: List[ParallelTask],
        return_exceptions: bool = True
    ) -> Dict[str, Any]:
        """同步并行执行任务（使用线程池）"""
        results = {}
        
        # 按优先级排序
        tasks.sort(key=lambda x: x.priority)
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            future_to_task = {}
            for task in tasks:
                future = executor.submit(self._execute_single_task, task)
                future_to_task[future] = task.name
            
            # 收集结果
            for future in as_completed(future_to_task):
                task_name = future_to_task[future]
                try:
                    results[task_name] = future.result()
                except Exception as e:
                    if return_exceptions:
                        results[task_name] = e
                    else:
                        raise e
        
        execution_time = time.time() - start_time
        self.logger.info(f"并行执行完成: {len(tasks)} 个任务，耗时 {execution_time:.2f}秒")
        
        return results
    
    async def _run_sync_in_executor(self, task: ParallelTask) -> Any:
        """在执行器中运行同步函数"""
        loop = asyncio.get_event_loop()
        
        if task.timeout:
            try:
                return await asyncio.wait_for(
                    loop.run_in_executor(
                        None, 
                        lambda: task.func(*task.args, **task.kwargs)
                    ),
                    timeout=task.timeout
                )
            except asyncio.TimeoutError:
                raise TimeoutError(f"任务 {task.name} 执行超时 ({task.timeout}秒)")
        else:
            return await loop.run_in_executor(
                None, 
                lambda: task.func(*task.args, **task.kwargs)
            )
    
    def _execute_single_task(self, task: ParallelTask) -> Any:
        """执行单个任务"""
        try:
            start_time = time.time()
            
            if task.timeout:
                # 使用信号处理超时（仅Unix系统）
                import signal
                
                def timeout_handler(signum, frame):
                    raise TimeoutError(f"任务 {task.name} 执行超时 ({task.timeout}秒)")
                
                old_handler = signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(int(task.timeout))
                
                try:
                    result = task.func(*task.args, **task.kwargs)
                finally:
                    signal.alarm(0)
                    signal.signal(signal.SIGALRM, old_handler)
            else:
                result = task.func(*task.args, **task.kwargs)
            
            execution_time = time.time() - start_time
            self.logger.debug(f"任务 {task.name} 完成，耗时 {execution_time:.2f}秒")
            
            return result
            
        except Exception as e:
            self.logger.error(f"任务 {task.name} 执行失败: {e}")
            raise

class BatchProcessor:
    """批处理器 - 优化大量相似任务的处理"""
    
    def __init__(self, batch_size: int = 10, max_workers: int = 4):
        self.batch_size = batch_size
        self.executor = ParallelExecutor(max_workers)
    
    async def process_in_batches_async(
        self,
        items: List[Any],
        process_func: Callable,
        batch_process_func: Optional[Callable] = None
    ) -> List[Any]:
        """异步批处理"""
        if not items:
            return []
        
        # 如果有批处理函数，优先使用
        if batch_process_func:
            batches = self._create_batches(items)
            tasks = [
                ParallelTask(
                    name=f"batch_{i}",
                    func=batch_process_func,
                    args=(batch,)
                )
                for i, batch in enumerate(batches)
            ]
            
            results = await self.executor.execute_parallel_async(tasks)
            
            # 展平结果
            flattened_results = []
            for batch_result in results.values():
                if isinstance(batch_result, list):
                    flattened_results.extend(batch_result)
                else:
                    flattened_results.append(batch_result)
            
            return flattened_results
        
        else:
            # 单项处理
            tasks = [
                ParallelTask(
                    name=f"item_{i}",
                    func=process_func,
                    args=(item,)
                )
                for i, item in enumerate(items)
            ]
            
            results = await self.executor.execute_parallel_async(tasks)
            return list(results.values())
    
    def _create_batches(self, items: List[Any]) -> List[List[Any]]:
        """创建批次"""
        batches = []
        for i in range(0, len(items), self.batch_size):
            batches.append(items[i:i + self.batch_size])
        return batches

# 预定义的并行化配置
class ParallelConfig:
    """并行化配置"""
    
    # 主题发现并行配置
    THEME_DISCOVERY = {
        "max_workers": 2,
        "timeout": 60,
        "priority": 1
    }
    
    # 供应链分析并行配置  
    SUPPLY_CHAIN = {
        "max_workers": 3,
        "timeout": 90,
        "priority": 2
    }
    
    # 公司分析并行配置
    COMPANY_ANALYSIS = {
        "max_workers": 4,
        "batch_size": 5,
        "timeout": 120,
        "priority": 3
    }
    
    # 评级分析并行配置
    RATING_ANALYSIS = {
        "max_workers": 2,
        "timeout": 180,
        "priority": 4
    }

# 工具函数
def create_parallel_tasks_from_items(
    items: List[Any],
    func: Callable,
    name_prefix: str = "task",
    timeout: Optional[float] = None,
    priority: int = 0
) -> List[ParallelTask]:
    """从项目列表创建并行任务"""
    return [
        ParallelTask(
            name=f"{name_prefix}_{i}",
            func=func,
            args=(item,),
            timeout=timeout,
            priority=priority
        )
        for i, item in enumerate(items)
    ]

def create_parallel_task(
    name: str,
    func: Callable,
    *args,
    timeout: Optional[float] = None,
    priority: int = 0,
    **kwargs
) -> ParallelTask:
    """创建单个并行任务"""
    return ParallelTask(
        name=name,
        func=func,
        args=args,
        kwargs=kwargs,
        timeout=timeout,
        priority=priority
    ) 