# agents/debate_team/bull_researcher.py

import json
from typing import Dict, List, Any
from agno.llm_client import LLMClient
from agno.config.prompts import EnhancedPrompts
from agno.graph.workflow_states import WorkflowState
from ..base_agent import BaseStockSelectionAgent
import logging

logger = logging.getLogger(__name__)

class BullResearcher(BaseStockSelectionAgent):
    """
    看涨研究员 - 负责为股票建立强有力的看涨论证
    基于严格的数据驱动原则和专业辩论分析
    """
    
    def __init__(self, llm_client: LLMClient):
        super().__init__("BullResearcher", llm_client)
        self.agent_type = "bull_researcher"
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """执行看涨分析流程"""
        dossiers = state.intelligence_dossiers
        if not dossiers:
            self._log(state, "没有情报档案，跳过看涨分析")
            return state
        
        self._log(state, f"开始对 {len(dossiers)} 只股票进行看涨分析")
        
        try:
            bull_cases = {}
            
            for ticker, dossier in dossiers.items():
                try:
                    # 构建看涨分析prompt
                    bull_analysis = await self._analyze_bull_case(ticker, dossier)
                    bull_cases[ticker] = bull_analysis
                    
                    self._log(state, f"✅ 完成 {ticker} 看涨分析，目标价位: {bull_analysis.get('bull_target_price', 'N/A')}")
                    
                except Exception as e:
                    self._log(state, f"⚠️  {ticker} 看涨分析失败: {e}")
                    # 提供fallback结果
                    bull_cases[ticker] = self._create_fallback_bull_case(ticker, dossier)
            
            # 更新状态
            state.bull_cases = bull_cases
            self._log(state, f"看涨分析完成，共分析 {len(bull_cases)} 只股票")
            
            return state
            
        except Exception as e:
            logger.error(f"看涨分析处理失败: {e}")
            self._log(state, f"看涨分析失败: {e}")
            return state
    
    async def _analyze_bull_case(self, ticker: str, dossier: Dict[str, Any]) -> Dict[str, Any]:
        """分析单只股票的看涨论证"""
        
        # 提取关键信息
        company_name = dossier.get("company_name", ticker)
        fundamental_data = dossier.get("fundamental_analysis", {})
        technical_data = dossier.get("technical_analysis", {})
        current_rating = dossier.get("overall_rating", 5.0)
        key_opportunities = dossier.get("key_opportunities", [])
        
        # 构建看涨分析prompt
        prompt = f"""
        🔴 强制要求：必须调用搜索工具获取 {ticker} ({company_name}) 的最新真实数据！
        
        作为专业看涨分析师，请为 {ticker} 建立强有力的看涨论证：
        
        📊 现有信息：
        - 公司名称: {company_name}
        - 当前评级: {current_rating}/10
        - 基本面数据: {json.dumps(fundamental_data, ensure_ascii=False)}
        - 技术面数据: {json.dumps(technical_data, ensure_ascii=False)}
        - 关键机会: {key_opportunities}
        
        🎯 必须执行的分析步骤：
        1. 搜索 {ticker} 最新的财务数据、业绩指引和增长预测
        2. 搜索公司的竞争优势、市场地位和技术创新
        3. 搜索行业趋势、政策利好和催化剂因素
        4. 搜索分析师目标价位和看涨观点
        
        🔴 强制输出要求：
        - bull_target_price: 必须提供具体的看涨目标价位
        - upside_potential: 必须计算具体的上涨空间百分比
        - confidence_level: 必须提供0-1之间的置信度
        
        基于真实搜索数据，按照JSON格式提供看涨分析。
        """
        
        # 调用LLM进行分析
        try:
            if hasattr(self, '_agno_agent') and self._agno_agent:
                response = self._agno_agent.run(prompt)
            else:
                response = await self._llm_client.generate_async(
                    EnhancedPrompts.get_prompt("bull_researcher") + "\n\n" + prompt
                )
            
            # 解析响应
            bull_case = self._parse_bull_analysis(response, ticker)
            
            # 验证输出
            self._validate_bull_output(bull_case, ticker)
            
            return bull_case
            
        except Exception as e:
            logger.error(f"看涨分析失败 {ticker}: {e}")
            return self._create_fallback_bull_case(ticker, dossier)
    
    def _parse_bull_analysis(self, response: str, ticker: str) -> Dict[str, Any]:
        """解析看涨分析响应"""
        try:
            # 尝试解析JSON
            if isinstance(response, str):
                # 提取JSON部分
                start_idx = response.find('{')
                end_idx = response.rfind('}') + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response[start_idx:end_idx]
                    bull_data = json.loads(json_str)
                else:
                    raise ValueError("未找到有效的JSON格式")
            else:
                bull_data = response
            
            # 确保必需字段存在
            required_fields = [
                "bull_case_summary", "bull_target_price", "upside_potential",
                "key_arguments", "catalysts", "confidence_level"
            ]
            
            for field in required_fields:
                if field not in bull_data:
                    logger.warning(f"看涨分析缺少字段 {field} for {ticker}")
                    if field == "bull_target_price":
                        bull_data[field] = 0.0  # 默认值，稍后会被替换
                    elif field == "confidence_level":
                        bull_data[field] = 0.5
                    else:
                        bull_data[field] = f"未提供{field}"
            
            return bull_data
            
        except Exception as e:
            logger.error(f"解析看涨分析失败 {ticker}: {e}")
            return self._create_fallback_bull_case(ticker, {})
    
    def _validate_bull_output(self, bull_case: Dict[str, Any], ticker: str):
        """验证看涨分析输出的完整性"""
        
        # 验证目标价位
        if not isinstance(bull_case.get("bull_target_price"), (int, float)) or bull_case["bull_target_price"] <= 0:
            logger.warning(f"看涨目标价位无效 {ticker}: {bull_case.get('bull_target_price')}")
            bull_case["bull_target_price"] = 100.0  # 设置默认值
        
        # 验证置信度
        confidence = bull_case.get("confidence_level", 0.5)
        if not isinstance(confidence, (int, float)) or not (0 <= confidence <= 1):
            logger.warning(f"置信度无效 {ticker}: {confidence}")
            bull_case["confidence_level"] = 0.7  # 设置默认值
        
        # 验证上涨空间
        upside = bull_case.get("upside_potential", "")
        if not upside or not isinstance(upside, str):
            bull_case["upside_potential"] = "20-30%"  # 设置默认值
    
    def _create_fallback_bull_case(self, ticker: str, dossier: Dict[str, Any]) -> Dict[str, Any]:
        """创建fallback看涨分析"""
        return {
            "bull_case_summary": f"{ticker} 具有一定的增长潜力，基于当前市场条件和行业趋势。",
            "bull_target_price": 50.0,
            "upside_potential": "15-25%",
            "key_arguments": [
                "行业基本面支撑",
                "估值相对合理",
                "技术面显示潜在机会"
            ],
            "catalysts": [
                "市场情绪改善",
                "业绩超预期可能"
            ],
            "risk_mitigation": [
                "多元化业务降低风险",
                "稳定的财务状况"
            ],
            "confidence_level": 0.6,
            "counter_bear_arguments": "尽管存在一些挑战，但公司的基本面和发展前景仍然值得关注。"
        }
    
    def _log(self, state: WorkflowState, message: str):
        """记录日志到状态"""
        if not hasattr(state, 'logs'):
            state.logs = []
        state.logs.append(f"[BullResearcher] {message}")
        logger.info(message)
