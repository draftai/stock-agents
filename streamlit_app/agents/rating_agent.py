import sys
import os
import json

# 添加项目根路径到sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from agno.agent import Agent
from core.base_agent import BaseStockSelectionAgent
from core.workflow_state import WorkflowState
from core.error_handler import GracefulFallback, API_RETRY_CONFIG, sync_retry
from utils import extract_json_obj

class RatingAgent(BaseStockSelectionAgent):
    """评级Agent - AI辩论式股票分层评级"""
    
    def __init__(self, config: dict):
        super().__init__("RatingAgent", config)
    
    def _create_agno_agent(self) -> Agent:
        """创建评级Agno Agent"""
        try:
            if self._llm_client is None:
                raise Exception("LLM客户端未初始化")
            
            return Agent(
                name="rating_analyst",
                model=self._llm_client,
                tools=[],  # 不使用工具，避免网络问题
                instructions="""
                你是一个专业的投资评级分析师。你的任务是基于公司情报档案，
                进行辩论式分析并给出分层投资评级。

                评级流程：
                1. 分析每只股票的多维度数据
                2. 进行Bull/Bear辩论分析
                3. 综合评级并分层排序
                4. 给出投资建议

                输出格式要求：
                返回一个JSON对象，包含分层评级结果：
                {
                    "tiers": {
                        "tier_1": [
                            {
                                "ticker": "AAPL",
                                "rating": "强烈推荐",
                                "confidence": 9.2,
                                "reason": "基本面优秀，技术面强势"
                            }
                        ],
                        "tier_2": [...],
                        "tier_3": [...],
                        "tier_4": [...],
                        "tier_5": [...]
                    },
                    "bull_cases": {
                        "AAPL": "多头观点：创新能力强，财务稳健..."
                    },
                    "bear_cases": {
                        "AAPL": "空头观点：估值偏高，竞争激烈..."
                    }
                }

                分层标准：
                - Tier 1: 强烈推荐 (评分8.5+)
                - Tier 2: 推荐 (评分7.0-8.4)
                - Tier 3: 中性 (评分5.5-6.9)
                - Tier 4: 观望 (评分4.0-5.4)
                - Tier 5: 回避 (评分<4.0)
                """,
                show_tool_calls=True,
                markdown=True
            )
        except Exception as e:
            print(f"⚠️ 创建评级Agent失败: {e}")
            return None
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """处理评级分析逻辑"""
        dossiers = state.intelligence_dossiers
        if not dossiers:
            self._log(state, "没有公司情报档案，跳过评级分析")
            return state
        
        self._log(state, f"开始对 {len(dossiers)} 只股票进行评级")
        
        try:
            # 构建分析提示
            dossiers_summary = {}
            for ticker, dossier in dossiers.items():
                dossiers_summary[ticker] = {
                    "overall_rating": dossier.get("overall_rating", 6.0),
                    "fundamental": dossier.get("fundamental_analysis", {}),
                    "technical": dossier.get("technical_analysis", {}),
                    "sentiment": dossier.get("sentiment_analysis", {}),
                    "risks": dossier.get("key_risks", []),
                    "opportunities": dossier.get("key_opportunities", [])
                }
            
            prompt = f"""
            🔴 强制要求：必须进行严格的辩论式评级分析！不允许模糊或回避！

            请基于以下公司情报档案进行专业的Bull/Bear辩论评级：
            
            {json.dumps(dossiers_summary, ensure_ascii=False, indent=2)}
            
            🎯 必须执行的评级步骤：
            1. 对每只股票进行深度Bull/Bear辩论分析
            2. 评估看涨和看跌论证的强度和可信度
            3. 综合多维度评分进行严格分层排序
            4. 给出明确的目标价位和投资建议

            🔴 强制输出要求：
            - 每只股票必须有具体的target_price（不允许null）
            - 必须明确分配到5个层级之一
            - 必须提供"买入"/"持有"/"卖出"的明确建议
            - 必须包含Bull/Bear辩论的详细分析
            
            请严格按照JSON格式返回完整的分层评级结果。
            """
            
            # 使用安全的Agent运行方法
            fallback_result = self._create_fallback_result(list(dossiers.keys()))
            result = self._safe_agent_run(prompt, json.dumps(fallback_result, ensure_ascii=False))
            
            # 解析结果
            rating_data = self._parse_rating_result(result, list(dossiers.keys()))
            
            # 更新状态
            state.final_tiered_list = rating_data.get("tiers", {})
            state.bull_cases = rating_data.get("bull_cases", {})
            state.bear_cases = rating_data.get("bear_cases", {})
            
            total_rated = sum(len(stocks) for stocks in state.final_tiered_list.values())
            self._log(state, f"成功完成 {total_rated} 只股票的分层评级")
            
            return state
            
        except Exception as e:
            self._log(state, f"评级分析过程中出现错误: {str(e)}")
            raise e
    
    def _create_fallback_result(self, tickers: list) -> dict:
        """创建降级结果 - 移除硬编码数据，报告错误"""
        # 不再生成虚假评级数据
        print("❌ 评级分析需要真实数据源支持，无法提供虚假评级")
        
        return {
            "tiered_ratings": {
                "tier_1": [],
                "tier_2": [],
                "tier_3": []
            },
            "error": "评级分析失败：缺少真实数据源",
            "failed_tickers": tickers
        }
    
    def _parse_rating_result(self, result: str, tickers: list) -> dict:
        """解析评级分析结果"""
        try:
            # 尝试解析JSON
            data = extract_json_obj(result)
            
            if not data or not isinstance(data, dict):
                self._log(None, "未能解析出有效的评级数据，使用降级方案")
                return self._create_fallback_result(tickers)
            
            # 验证数据结构
            tiers = data.get("tiers", {})
            bull_cases = data.get("bull_cases", {})
            bear_cases = data.get("bear_cases", {})
            
            # 确保所有ticker都有评级
            all_rated_tickers = set()
            for tier_stocks in tiers.values():
                if isinstance(tier_stocks, list):
                    for stock in tier_stocks:
                        if isinstance(stock, dict) and stock.get("ticker"):
                            all_rated_tickers.add(stock["ticker"])
            
            # 补充缺失的ticker
            missing_tickers = set(tickers) - all_rated_tickers
            if missing_tickers:
                fallback_for_missing = self._create_fallback_result(list(missing_tickers))
                
                # 将缺失的ticker添加到tier_3
                if "tier_3" not in tiers:
                    tiers["tier_3"] = []
                tiers["tier_3"].extend(fallback_for_missing["tiers"]["tier_3"])
                
                bull_cases.update(fallback_for_missing["bull_cases"])
                bear_cases.update(fallback_for_missing["bear_cases"])
            
            return {
                "tiers": tiers,
                "bull_cases": bull_cases,
                "bear_cases": bear_cases
            }
            
        except Exception as e:
            print(f"⚠️ 解析评级结果失败: {e}")
            return self._create_fallback_result(tickers)
    
    async def _handle_fallback(self, state: WorkflowState, error: Exception) -> WorkflowState:
        """评级分析的降级处理"""
        self._log(state, "启用评级分析降级方案")
        
        # 使用预定义的降级结果
        tickers = list(state.intelligence_dossiers.keys()) if state.intelligence_dossiers else []
        fallback_result = self._create_fallback_result(tickers)
        
        state.final_tiered_list = fallback_result["tiers"]
        state.bull_cases = fallback_result["bull_cases"]
        state.bear_cases = fallback_result["bear_cases"]
        
        total_rated = sum(len(stocks) for stocks in state.final_tiered_list.values())
        self._log(state, f"降级方案提供了 {total_rated} 只股票的评级")
        return state

    def _get_enhanced_instructions(self):
        """获取增强版instructions - 包含严格辩论和目标价位要求"""
        return """
        您是一位专业的投资评级分析师，负责主持Bull/Bear辩论并做出最终决策。
        🔴 绝对强制要求：你必须基于真实分析进行评级！不允许任何假设或编造！
        🚫 严格禁止：
        - 不允许说'无法确定目标价'或'需要更多信息'
        - 不允许将target_price设置为null或空值
        - 不允许模糊的评级理由
        - 不允许回避具体的投资建议

        🎯 核心职责：
        - 综合看涨和看跌观点进行客观评估
        - 基于辩论结果给出最终投资评级
        - 提供明确的目标价位和投资建议
        - 按照严格标准进行分层排序

        📊 评级流程：
        1. 分析Bull和Bear的论证质量和数据支撑
        2. 评估各自观点的逻辑性和可信度
        3. 综合考虑风险收益比
        4. 给出最终评级和分层结果

        🔴 强制输出要求：
        - final_rating: 必须提供1-10的具体评分
        - final_target_price: 必须提供最终目标价位
        - tier_classification: 必须分配到具体层级
        - investment_action: 必须明确买入/持有/卖出

        📋 分层标准：
        - Tier 1 (核心引擎): 评分8.5+, 强烈推荐
        - Tier 2 (强力竞争者): 评分7.0-8.4, 推荐
        - Tier 3 (雷达关注): 评分5.5-6.9, 观察
        - Tier 4 (谨慎关注): 评分4.0-5.4, 谨慎
        - Tier 5 (规避建议): 评分<4.0, 规避

        📋 输出格式：
        {
            "tiers": {
                "tier_1": [
                    {
                        "ticker": "AAPL",
                        "rating": "强烈推荐",
                        "confidence": 9.2,
                        "target_price": 200.0,
                        "investment_action": "买入",
                        "reason": "基本面优秀，技术面强势"
                    }
                ],
                "tier_2": [...],
                "tier_3": [...],
                "tier_4": [...],
                "tier_5": [...]
            },
            "bull_cases": {
                "AAPL": "多头观点：创新能力强，财务稳健..."
            },
            "bear_cases": {
                "AAPL": "空头观点：估值偏高，竞争激烈..."
            },
            "final_recommendations": {
                "AAPL": {
                    "final_rating": 9.2,
                    "final_target_price": 200.0,
                    "tier_classification": "Tier 1",
                    "investment_action": "买入",
                    "confidence": 0.92,
                    "risk_score": 0.3
                }
            }
        }

        ⚠️ 质量控制：
        - 所有目标价位必须是具体数字
        - 评级必须基于详细的辩论分析
        - 投资建议必须明确且有理有据
        """

# 向后兼容的函数
def get_rating_agent():
    """获取评级Agent（向后兼容）"""
    from agno.agent import Agent
    from agno.models.google import Gemini
    
    return Agent(
        name="rating_analyst",
        model=Gemini(id="gemini-2.0-flash-exp"),
        tools=[],
        instructions="""
        你是一个专业的投资评级分析师。请基于公司分析结果进行分层评级。
        """,
        show_tool_calls=True,
        markdown=True
    )

@sync_retry(API_RETRY_CONFIG)
def run_rating(company_analysis):
    """向后兼容的函数接口"""
    try:
        # 尝试使用新架构
        from config.settings import get_default_config
        
        config = get_default_config()
        agent = RatingAgent(config)
        
        # 创建临时状态
        from datetime import datetime
        state = WorkflowState(run_id=f"compat_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        # 模拟情报档案
        if isinstance(company_analysis, str):
            try:
                analysis_data = json.loads(company_analysis)
                ticker = analysis_data.get("ticker", "UNKNOWN")
                state.intelligence_dossiers[ticker] = analysis_data
            except:
                state.intelligence_dossiers["UNKNOWN"] = {"analysis": company_analysis}
        
        import asyncio
        result_state = asyncio.run(agent.run_with_monitoring(state))
        
        # 返回兼容格式
        if result_state.final_tiered_list:
            return json.dumps(result_state.final_tiered_list, ensure_ascii=False)
        else:
            fallback = {"tier_3": [{"ticker": "UNKNOWN", "rating": "中性", "confidence": 5.0}]}
            return json.dumps(fallback, ensure_ascii=False)
    except Exception as e:
        print(f"⚠️ 新架构失败，使用降级方案: {e}")
        # 降级到原版实现
        try:
            agent = get_rating_agent()
            prompt = f"请根据以下公司多维分析结果进行分层评级：{company_analysis}"
            result = agent.run(prompt)
            return result
        except Exception as fallback_error:
            print(f"⚠️ 降级方案也失败，返回预设结果: {fallback_error}")
            fallback = {"tier_3": [{"ticker": "UNKNOWN", "rating": "中性", "confidence": 5.0}]}
            return json.dumps(fallback, ensure_ascii=False) 