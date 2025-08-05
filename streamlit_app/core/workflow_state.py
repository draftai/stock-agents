from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

@dataclass
class WorkflowState:
    """选股工作流状态管理"""
    run_id: str
    start_time: datetime = field(default_factory=datetime.now)
    
    # FR-1 输出: 高潜力主题
    high_potential_themes: List[Dict] = field(default_factory=list)
    
    # FR-2 输出: 产业链和股票池
    theme_supply_chains: List[Dict] = field(default_factory=list)
    initial_ticker_pool: List[str] = field(default_factory=list)
    
    # FR-3 输出: 情报档案
    intelligence_dossiers: Dict[str, Dict] = field(default_factory=dict)
    
    # FR-4 中间产物: 辩论观点
    bull_cases: Dict[str, str] = field(default_factory=dict)
    bear_cases: Dict[str, str] = field(default_factory=dict)
    
    # FR-4 最终输出: 分级列表
    final_tiered_list: Optional[Dict] = None
    
    # 错误和日志
    errors: List[Dict] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)
    
    # 执行状态
    current_stage: str = "initialized"
    completed_stages: List[str] = field(default_factory=list)
    
    def log(self, agent_name: str, message: str):
        """记录日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] [{agent_name}] {message}"
        self.logs.append(log_entry)
    
    def add_error(self, agent_name: str, error: str, stage: str = None):
        """添加错误记录"""
        self.errors.append({
            "agent": agent_name,
            "error": error,
            "stage": stage or self.current_stage,
            "timestamp": datetime.now().isoformat()
        })
    
    def set_stage(self, stage: str):
        """设置当前执行阶段"""
        if self.current_stage != "initialized":
            self.completed_stages.append(self.current_stage)
        self.current_stage = stage
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式，便于序列化"""
        return {
            "run_id": self.run_id,
            "start_time": self.start_time.isoformat(),
            "current_stage": self.current_stage,
            "completed_stages": self.completed_stages,
            "high_potential_themes": self.high_potential_themes,
            "theme_supply_chains": self.theme_supply_chains,
            "initial_ticker_pool": self.initial_ticker_pool,
            "intelligence_dossiers": self.intelligence_dossiers,
            "bull_cases": self.bull_cases,
            "bear_cases": self.bear_cases,
            "final_tiered_list": self.final_tiered_list,
            "errors": self.errors,
            "logs": self.logs[-50:]  # 只保留最近50条日志
        }
    
    def save_to_file(self, filepath: str):
        """保存状态到文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'WorkflowState':
        """从文件加载状态"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        state = cls(run_id=data["run_id"])
        state.start_time = datetime.fromisoformat(data["start_time"])
        state.current_stage = data.get("current_stage", "initialized")
        state.completed_stages = data.get("completed_stages", [])
        state.high_potential_themes = data.get("high_potential_themes", [])
        state.theme_supply_chains = data.get("theme_supply_chains", [])
        state.initial_ticker_pool = data.get("initial_ticker_pool", [])
        state.intelligence_dossiers = data.get("intelligence_dossiers", {})
        state.bull_cases = data.get("bull_cases", {})
        state.bear_cases = data.get("bear_cases", {})
        state.final_tiered_list = data.get("final_tiered_list")
        state.errors = data.get("errors", [])
        state.logs = data.get("logs", [])
        
        return state 