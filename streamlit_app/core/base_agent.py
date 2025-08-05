from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import sys
import os
import time
import traceback

# 添加项目根路径到sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from agno.agent import Agent
from agno.models.google import Gemini
from .workflow_state import WorkflowState
from .error_handler import ErrorHandler, async_retry, API_RETRY_CONFIG, GracefulFallback

class BaseStockSelectionAgent(ABC):
    """选股Agent基类，提供统一的接口和错误处理"""
    
    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.error_handler = ErrorHandler()
        self.performance_metrics = {}
        
        # 初始化LLM客户端
        self._llm_client = self._initialize_llm()
        
        # 创建Agno Agent
        self._agno_agent = self._create_agno_agent()
    
    def _initialize_llm(self) -> Optional[Gemini]:
        """初始化LLM客户端"""
        try:
            # 获取API密钥
            api_key = (
                os.getenv("GOOGLE_API_KEY") or 
                os.getenv("GEMINI_API_KEY")
            )
            
            if not api_key:
                raise ValueError("未找到Google API密钥，请设置GOOGLE_API_KEY或GEMINI_API_KEY环境变量")
            
            # 创建Gemini客户端 - 修复初始化方式
            return Gemini(
                id="gemini-2.0-flash-exp",  # 使用id参数而不是model
                api_key=api_key
            )
            
        except Exception as e:
            print(f"⚠️ LLM初始化失败: {e}")
            return None
    
    @abstractmethod
    def _create_agno_agent(self) -> Agent:
        """创建Agno Agent实例，子类必须实现"""
        pass
    
    @abstractmethod
    async def process(self, state: WorkflowState) -> WorkflowState:
        """处理状态并返回更新后的状态，子类必须实现"""
        pass
    
    async def run_with_monitoring(self, state: WorkflowState) -> WorkflowState:
        """带监控的运行方法，包含日志、错误处理和性能记录"""
        start_time = time.time()
        self._log(state, f"开始执行 {self.name}")
        
        try:
            # 执行处理逻辑
            result_state = await self._run_with_retry(state)
            
            # 记录性能指标
            execution_time = time.time() - start_time
            self.performance_metrics[f"{self.name}_execution_time"] = execution_time
            
            self._log(result_state, f"{self.name} 执行完成，耗时 {execution_time:.2f}秒")
            result_state.set_stage(f"{self.name}_completed")
            
            return result_state
            
        except Exception as e:
            # 处理错误
            error_info = self._handle_error(e)
            state.add_error(self.name, error_info["message"])
            self._log(state, f"{self.name} 执行失败: {error_info['message']}")
            
            # 尝试优雅降级
            fallback_state = await self._handle_fallback(state, e)
            return fallback_state
    
    @async_retry(API_RETRY_CONFIG)
    async def _run_with_retry(self, state: WorkflowState) -> WorkflowState:
        """带重试的执行方法"""
        return await self.process(state)
    
    def _handle_error(self, error: Exception) -> Dict[str, Any]:
        """处理错误并返回错误信息"""
        error_msg = str(error)
        
        # 根据错误类型分类处理
        if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            return self.error_handler.handle_network_error(error)
        elif "api" in error_msg.lower() or "unauthorized" in error_msg.lower():
            return self.error_handler.handle_api_error(error, "Gemini")
        elif "function run not found" in error_msg.lower():
            return {
                "type": "function_error",
                "message": "Agent工具函数调用失败",
                "suggestion": "可能是网络问题或工具配置错误，将使用降级方案",
                "retry_recommended": True
            }
        else:
            return {
                "type": "unknown",
                "message": f"未知错误: {error_msg}",
                "suggestion": "请检查系统配置",
                "retry_recommended": False
            }
    
    async def _handle_fallback(self, state: WorkflowState, error: Exception) -> WorkflowState:
        """处理降级逻辑"""
        self._log(state, f"{self.name} 启用降级方案")
        
        # 子类可以重写此方法实现特定的降级逻辑
        return await self._default_fallback(state)
    
    async def _default_fallback(self, state: WorkflowState) -> WorkflowState:
        """默认降级方案"""
        # 基础降级：返回空结果但不中断流程
        self._log(state, f"{self.name} 使用默认降级方案")
        return state
    
    def _log(self, state: WorkflowState, message: str):
        """记录日志"""
        log_message = f"[{self.name}] {message}"
        state.log(self.name, message)
        print(f"📝 {log_message}")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """获取性能指标"""
        return self.performance_metrics.copy()
    
    def _safe_agent_run(self, prompt: str, fallback_result: Any = None) -> Any:
        """安全的Agent运行方法"""
        try:
            if self._agno_agent is None:
                raise Exception("Agno Agent未初始化")
            
            result = self._agno_agent.run(prompt)
            return result
            
        except Exception as e:
            print(f"⚠️ Agent运行失败: {e}")
            if fallback_result is not None:
                print(f"📋 使用降级结果")
                return fallback_result
            else:
                raise e 