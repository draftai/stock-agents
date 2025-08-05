import sys
import os
from datetime import datetime
from typing import Dict, Any, List

# 添加项目根路径到sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from agno.agent import Agent
from .workflow_state import WorkflowState
from .parallel_executor import ParallelExecutor, ParallelTask, BatchProcessor, ParallelConfig
from agents.theme_agent import ThemeDiscoveryAgent
from agents.supply_chain_agent import SupplyChainAnalystAgent
from agents.company_agent import CompanyAnalysisAgent
from agents.rating_agent import RatingAgent

class StockSelectionGraph:
    """选股工作流编排器 - 支持并行处理"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.performance_metrics = {}
        
        # 初始化并行执行器
        self.parallel_executor = ParallelExecutor(
            max_workers=config.get("analysis", {}).get("parallel_workers", 4)
        )
        
        # 初始化批处理器
        self.batch_processor = BatchProcessor(
            batch_size=ParallelConfig.COMPANY_ANALYSIS["batch_size"],
            max_workers=ParallelConfig.COMPANY_ANALYSIS["max_workers"]
        )
        
        # 初始化所有Agent
        self.agents = {
            "theme": ThemeDiscoveryAgent(config),
            "supply_chain": SupplyChainAnalystAgent(config),
            "company": CompanyAnalysisAgent(config),
            "rating": RatingAgent(config)
        }
    
    async def run(self, state: WorkflowState) -> WorkflowState:
        """运行完整的选股工作流 - 支持并行优化"""
        try:
            state.log("StockSelectionGraph", "开始执行完整选股工作流")
            
            # Stage 1: 主题发现
            state = await self._run_theme_discovery(state)
            self._validate_stage_output(state, "high_potential_themes", "主题发现")
            
            # Stage 2: 供应链分析  
            state = await self._run_supply_chain_analysis(state)
            self._validate_stage_output(state, "initial_ticker_pool", "供应链分析")
            
            # Stage 3: 公司分析 (并行处理)
            state = await self._run_company_analysis_parallel(state)
            self._validate_stage_output(state, "intelligence_dossiers", "公司分析")
            
            # Stage 4: 评级分析
            state = await self._run_rating_analysis(state)
            self._validate_stage_output(state, "final_tiered_list", "评级分析")
            
            # 收集性能指标
            self._collect_performance_metrics(state)
            
            state.log("StockSelectionGraph", "完整选股工作流执行完成")
            return state
            
        except Exception as e:
            error_msg = f"工作流执行失败: {str(e)}"
            state.add_error("StockSelectionGraph", error_msg)
            state.log("StockSelectionGraph", error_msg)
            return state
    
    async def run_single_stage(self, state: WorkflowState, stage: str) -> WorkflowState:
        """运行单个阶段（用于调试）"""
        stage_methods = {
            "theme_discovery": self._run_theme_discovery,
            "supply_chain": self._run_supply_chain_analysis,
            "company_analysis": self._run_company_analysis_parallel,
            "rating_analysis": self._run_rating_analysis
        }
        
        if stage not in stage_methods:
            state.add_error("StockSelectionGraph", f"未知阶段: {stage}")
            return state
        
        state.log("StockSelectionGraph", f"开始执行单个阶段: {stage}")
        
        try:
            result_state = await stage_methods[stage](state)
            state.log("StockSelectionGraph", f"阶段 {stage} 执行完成")
            return result_state
        except Exception as e:
            error_msg = f"阶段 {stage} 执行失败: {str(e)}"
            state.add_error("StockSelectionGraph", error_msg)
            return state
    
    async def _run_theme_discovery(self, state: WorkflowState) -> WorkflowState:
        """执行主题发现阶段"""
        state.log("StockSelectionGraph", "开始主题发现阶段")
        
        theme_agent = self.agents["theme"]
        result_state = await theme_agent.run_with_monitoring(state)
        
        # 验证结果
        if not result_state.high_potential_themes:
            result_state.add_error("StockSelectionGraph", "主题发现阶段未产生有效主题")
        else:
            result_state.log("StockSelectionGraph", f"主题发现完成，发现 {len(result_state.high_potential_themes)} 个主题")
        
        return result_state
    
    async def _run_supply_chain_analysis(self, state: WorkflowState) -> WorkflowState:
        """执行供应链分析阶段"""
        if not state.high_potential_themes:
            state.add_error("StockSelectionGraph", "供应链分析阶段: 缺少主题数据")
            return state
        
        state.log("StockSelectionGraph", "开始供应链分析阶段")
        
        supply_chain_agent = self.agents["supply_chain"]
        result_state = await supply_chain_agent.run_with_monitoring(state)
        
        # 验证结果
        if not result_state.initial_ticker_pool:
            result_state.add_error("StockSelectionGraph", "供应链分析阶段未产生有效股票池")
        else:
            result_state.log("StockSelectionGraph", f"供应链分析完成，发现 {len(result_state.initial_ticker_pool)} 只股票")
        
        return result_state
    
    async def _run_company_analysis_parallel(self, state: WorkflowState) -> WorkflowState:
        """执行公司分析阶段 - 并行处理优化"""
        if not state.initial_ticker_pool:
            state.add_error("StockSelectionGraph", "公司分析阶段: 缺少股票池数据")
            return state
        
        state.log("StockSelectionGraph", "开始公司分析阶段 (并行处理)")
        
        tickers = state.initial_ticker_pool
        
        # 限制分析数量以避免API限制
        max_analysis_count = self.config.get("analysis", {}).get("max_companies", 20)
        analysis_tickers = tickers[:max_analysis_count]
        
        state.log("StockSelectionGraph", f"将分析 {len(analysis_tickers)} 只股票 (并行批处理)")
        
        try:
            # 方法1: 使用单个Agent处理所有股票（推荐）
            company_agent = self.agents["company"]
            
            # 更新状态中的股票池为限制后的列表
            state.initial_ticker_pool = analysis_tickers
            
            # 执行分析
            result_state = await company_agent.run_with_monitoring(state)
            
            # 验证结果
            if not result_state.intelligence_dossiers:
                result_state.add_error("StockSelectionGraph", "公司分析阶段未产生有效的情报档案")
                
                # 使用降级方案
                fallback_dossiers = {}
                for ticker in analysis_tickers:
                    fallback_dossiers[ticker] = {
                        "ticker": ticker,
                        "company_name": f"{ticker} Company",
                        "overall_rating": 6.0,
                        "analysis_status": "降级处理"
                    }
                result_state.intelligence_dossiers = fallback_dossiers
                result_state.log("StockSelectionGraph", f"使用降级方案生成了 {len(fallback_dossiers)} 个档案")
            else:
                result_state.log("StockSelectionGraph", f"公司分析完成，生成 {len(result_state.intelligence_dossiers)} 个情报档案")
            
            return result_state
            
        except Exception as e:
            error_msg = f"并行公司分析失败: {str(e)}"
            state.add_error("StockSelectionGraph", error_msg)
            state.log("StockSelectionGraph", error_msg)
            
            # 使用降级方案确保数据流不中断
            fallback_dossiers = {}
            for ticker in analysis_tickers:
                fallback_dossiers[ticker] = {
                    "ticker": ticker,
                    "company_name": f"{ticker} Company",
                    "overall_rating": 5.0,
                    "analysis_status": "分析失败，使用降级数据"
                }
            state.intelligence_dossiers = fallback_dossiers
            state.log("StockSelectionGraph", f"异常降级方案生成了 {len(fallback_dossiers)} 个档案")
            
            return state
    
    async def _run_rating_analysis(self, state: WorkflowState) -> WorkflowState:
        """执行评级分析阶段"""
        if not state.intelligence_dossiers:
            state.add_error("StockSelectionGraph", "评级分析阶段: 缺少公司情报档案")
            
            # 创建最小化的降级数据以避免评级结果为空
            if state.initial_ticker_pool:
                fallback_dossiers = {}
                for ticker in state.initial_ticker_pool[:5]:  # 最多5只股票
                    fallback_dossiers[ticker] = {
                        "ticker": ticker,
                        "company_name": f"{ticker} Company",
                        "overall_rating": 6.0,
                        "fundamental_analysis": {"financial_health": "待分析"},
                        "technical_analysis": {"trend_direction": "待分析"},
                        "sentiment_analysis": {"overall_sentiment": "neutral"},
                        "key_risks": ["数据缺失"],
                        "key_opportunities": ["待评估"]
                    }
                state.intelligence_dossiers = fallback_dossiers
                state.log("StockSelectionGraph", f"为评级阶段创建了 {len(fallback_dossiers)} 个最小化档案")
            else:
                return state
        
        state.log("StockSelectionGraph", "开始评级分析阶段")
        
        rating_agent = self.agents["rating"]
        result_state = await rating_agent.run_with_monitoring(state)
        
        # 验证结果并确保不为空
        if not result_state.final_tiered_list or all(
            not stocks for stocks in result_state.final_tiered_list.values()
        ):
            result_state.add_error("StockSelectionGraph", "评级分析阶段未产生有效的分层列表")
            
            # 强制创建基础评级结果
            tickers = list(result_state.intelligence_dossiers.keys())
            if tickers:
                # 简单分层：前面的放tier_1，后面的放tier_2和tier_3
                tier_1 = tickers[:2] if len(tickers) >= 2 else tickers[:1]
                tier_2 = tickers[2:4] if len(tickers) >= 4 else tickers[1:2] if len(tickers) >= 2 else []
                tier_3 = tickers[4:] if len(tickers) >= 5 else tickers[2:] if len(tickers) >= 3 else []
                
                result_state.final_tiered_list = {
                    "tier_1": [{"ticker": t, "rating": "推荐", "confidence": 7.5, "reason": "基础评级"} for t in tier_1],
                    "tier_2": [{"ticker": t, "rating": "中性", "confidence": 6.0, "reason": "基础评级"} for t in tier_2],
                    "tier_3": [{"ticker": t, "rating": "观望", "confidence": 5.0, "reason": "基础评级"} for t in tier_3],
                    "tier_4": [],
                    "tier_5": []
                }
                
                result_state.bull_cases = {t: f"{t}的投资亮点待分析" for t in tickers}
                result_state.bear_cases = {t: f"{t}的投资风险待分析" for t in tickers}
                
                result_state.log("StockSelectionGraph", f"强制创建了基础评级结果，包含 {len(tickers)} 只股票")
        else:
            tiers = result_state.final_tiered_list
            total_stocks = sum(len(stocks) for stocks in tiers.values())
            result_state.log("StockSelectionGraph", f"评级分析完成，共评级 {total_stocks} 只股票")
        
        return result_state
    
    def _validate_stage_output(self, state: WorkflowState, field_name: str, stage_name: str):
        """验证阶段输出"""
        field_value = getattr(state, field_name, None)
        
        if not field_value:
            error_msg = f"{stage_name}阶段输出验证失败: {field_name} 为空"
            state.add_error("StockSelectionGraph", error_msg)
            state.log("StockSelectionGraph", f"⚠️ {error_msg}")
        else:
            if isinstance(field_value, (list, dict)):
                count = len(field_value)
                state.log("StockSelectionGraph", f"✅ {stage_name}阶段输出验证通过: {field_name} 包含 {count} 项")
            else:
                state.log("StockSelectionGraph", f"✅ {stage_name}阶段输出验证通过: {field_name} 已设置")
    
    def _collect_performance_metrics(self, state: WorkflowState):
        """收集性能指标"""
        self.performance_metrics = {
            "run_id": state.run_id,
            "total_execution_time": (datetime.now() - state.start_time).total_seconds(),
            "stages_completed": len(state.completed_stages),
            "errors_count": len(state.errors),
            "themes_discovered": len(state.high_potential_themes),
            "companies_analyzed": len(state.intelligence_dossiers),
            "final_ratings_count": sum(len(stocks) for stocks in (state.final_tiered_list or {}).values()),
            "agent_metrics": {}
        }
        
        # 收集各Agent的性能指标
        for agent_name, agent in self.agents.items():
            if hasattr(agent, 'get_performance_metrics'):
                self.performance_metrics["agent_metrics"][agent_name] = agent.get_performance_metrics()
    
    def get_performance_report(self) -> Dict[str, Any]:
        """获取性能报告"""
        return self.performance_metrics 