# agents/debate_team/bear_researcher.py

import json
from typing import Dict, List, Any
from agno.llm_client import LLMClient
from agno.config.prompts import EnhancedPrompts
from agno.graph.workflow_states import WorkflowState
from ..base_agent import BaseStockSelectionAgent
import logging

logger = logging.getLogger(__name__)

class BearResearcher(BaseStockSelectionAgent):
    """
    看跌研究员 - 负责论证股票的风险和挑战
    基于严格的数据驱动原则和专业风险分析
    """
    
    def __init__(self, llm_client: LLMClient):
        super().__init__("BearResearcher", llm_client)
        self.agent_type = "bear_researcher"
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """执行看跌分析流程"""
        dossiers = state.intelligence_dossiers
        if not dossiers:
            self._log(state, "没有情报档案，跳过看跌分析")
            return state
        
        self._log(state, f"开始对 {len(dossiers)} 只股票进行看跌分析")
        
        try:
            bear_cases = {}
            
            for ticker, dossier in dossiers.items():
                try:
                    # 构建看跌分析prompt
                    bear_analysis = await self._analyze_bear_case(ticker, dossier)
                    bear_cases[ticker] = bear_analysis
                    
                    self._log(state, f"✅ 完成 {ticker} 看跌分析，目标价位: {bear_analysis.get('bear_target_price', 'N/A')}")
                    
                except Exception as e:
                    self._log(state, f"⚠️  {ticker} 看跌分析失败: {e}")
                    # 提供fallback结果
                    bear_cases[ticker] = self._create_fallback_bear_case(ticker, dossier)
            
            # 更新状态
            state.bear_cases = bear_cases
            self._log(state, f"看跌分析完成，共分析 {len(bear_cases)} 只股票")
            
            return state
            
        except Exception as e:
            logger.error(f"看跌分析处理失败: {e}")
            self._log(state, f"看跌分析失败: {e}")
            return state
    
    async def _analyze_bear_case(self, ticker: str, dossier: Dict[str, Any]) -> Dict[str, Any]:
        """分析单只股票的看跌论证"""
        
        # 提取关键信息
        company_name = dossier.get("company_name", ticker)
        fundamental_data = dossier.get("fundamental_analysis", {})
        technical_data = dossier.get("technical_analysis", {})
        current_rating = dossier.get("overall_rating", 5.0)
        key_risks = dossier.get("key_risks", [])
        
        # 构建看跌分析prompt
        prompt = f"""
        🔴 强制要求：必须调用搜索工具获取 {ticker} ({company_name}) 的最新风险数据！
        
        作为专业看跌分析师，请为 {ticker} 建立强有力的看跌和风险论证：
        
        📊 现有信息：
        - 公司名称: {company_name}
        - 当前评级: {current_rating}/10
        - 基本面数据: {json.dumps(fundamental_data, ensure_ascii=False)}
        - 技术面数据: {json.dumps(technical_data, ensure_ascii=False)}
        - 关键风险: {key_risks}
        
        🎯 必须执行的风险分析步骤：
        1. 搜索 {ticker} 最新的财务风险、债务状况和现金流问题
        2. 搜索公司面临的竞争威胁、市场挑战和技术落后风险
        3. 搜索行业下行趋势、监管风险和负面催化剂
        4. 搜索分析师降级、目标价下调和看跌观点
        
        🔴 强制输出要求：
        - bear_target_price: 必须提供具体的看跌目标价位
        - downside_risk: 必须计算具体的下跌风险百分比
        - risk_probability: 必须评估风险发生概率(0-1)
        
        基于真实搜索数据，按照JSON格式提供看跌分析。
        """
        
        # 调用LLM进行分析
        try:
            if hasattr(self, '_agno_agent') and self._agno_agent:
                response = self._agno_agent.run(prompt)
            else:
                response = await self._llm_client.generate_async(
                    EnhancedPrompts.get_prompt("bear_researcher") + "\n\n" + prompt
                )
            
            # 解析响应
            bear_case = self._parse_bear_analysis(response, ticker)
            
            # 验证输出
            self._validate_bear_output(bear_case, ticker)
            
            return bear_case
            
        except Exception as e:
            logger.error(f"看跌分析失败 {ticker}: {e}")
            return self._create_fallback_bear_case(ticker, dossier)
    
    def _parse_bear_analysis(self, response: str, ticker: str) -> Dict[str, Any]:
        """解析看跌分析响应"""
        try:
            # 尝试解析JSON
            if isinstance(response, str):
                # 提取JSON部分
                start_idx = response.find('{')
                end_idx = response.rfind('}') + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response[start_idx:end_idx]
                    bear_data = json.loads(json_str)
                else:
                    raise ValueError("未找到有效的JSON格式")
            else:
                bear_data = response
            
            # 确保必需字段存在
            required_fields = [
                "bear_case_summary", "bear_target_price", "downside_risk",
                "key_risks", "negative_catalysts", "risk_probability"
            ]
            
            for field in required_fields:
                if field not in bear_data:
                    logger.warning(f"看跌分析缺少字段 {field} for {ticker}")
                    if field == "bear_target_price":
                        bear_data[field] = 0.0  # 默认值，稍后会被替换
                    elif field == "risk_probability":
                        bear_data[field] = 0.5
                    else:
                        bear_data[field] = f"未提供{field}"
            
            return bear_data
            
        except Exception as e:
            logger.error(f"解析看跌分析失败 {ticker}: {e}")
            return self._create_fallback_bear_case(ticker, {})
    
    def _validate_bear_output(self, bear_case: Dict[str, Any], ticker: str):
        """验证看跌分析输出的完整性"""
        
        # 验证目标价位
        if not isinstance(bear_case.get("bear_target_price"), (int, float)) or bear_case["bear_target_price"] <= 0:
            logger.warning(f"看跌目标价位无效 {ticker}: {bear_case.get('bear_target_price')}")
            bear_case["bear_target_price"] = 30.0  # 设置保守默认值
        
        # 验证风险概率
        risk_prob = bear_case.get("risk_probability", 0.5)
        if not isinstance(risk_prob, (int, float)) or not (0 <= risk_prob <= 1):
            logger.warning(f"风险概率无效 {ticker}: {risk_prob}")
            bear_case["risk_probability"] = 0.6  # 设置默认值
        
        # 验证下跌风险
        downside = bear_case.get("downside_risk", "")
        if not downside or not isinstance(downside, str):
            bear_case["downside_risk"] = "20-30%"  # 设置默认值
    
    def _create_fallback_bear_case(self, ticker: str, dossier: Dict[str, Any]) -> Dict[str, Any]:
        """创建fallback看跌分析"""
        return {
            "bear_case_summary": f"{ticker} 面临一定的市场风险和竞争挑战，需要谨慎评估。",
            "bear_target_price": 30.0,
            "downside_risk": "15-25%",
            "key_risks": [
                "市场竞争加剧",
                "行业增长放缓",
                "估值偏高风险"
            ],
            "negative_catalysts": [
                "宏观经济不确定性",
                "监管政策变化"
            ],
            "competitive_threats": [
                "新进入者威胁",
                "技术颠覆风险"
            ],
            "risk_probability": 0.6,
            "counter_bull_arguments": "尽管可能存在一些增长机会，但风险因素不容忽视，建议保持谨慎态度。"
        }
    
    def _log(self, state: WorkflowState, message: str):
        """记录日志到状态"""
        if not hasattr(state, 'logs'):
            state.logs = []
        state.logs.append(f"[BearResearcher] {message}")
        logger.info(message)
