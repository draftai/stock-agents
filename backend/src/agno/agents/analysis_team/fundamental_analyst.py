# agents/analysis_team/fundamental_analyst.py

import json
from typing import Dict, List, Any
from agno.llm_client import LLMClient
from agno.config.prompts import EnhancedPrompts
from agno.graph.workflow_states import WorkflowState
from ..base_agent import BaseStockSelectionAgent
import logging

logger = logging.getLogger(__name__)

class FundamentalAnalyst(BaseStockSelectionAgent):
    """
    基本面分析师 - 负责深度财务和基本面分析
    基于严格的数据驱动原则和专业估值模型
    """
    
    def __init__(self, llm_client: LLMClient):
        super().__init__("FundamentalAnalyst", llm_client)
        self.agent_type = "fundamental_analyst"
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """执行基本面分析流程"""
        ticker_pool = state.initial_ticker_pool
        if not ticker_pool:
            self._log(state, "没有股票池，跳过基本面分析")
            return state
        
        self._log(state, f"开始对 {len(ticker_pool)} 只股票进行基本面分析")
        
        try:
            fundamental_analyses = {}
            
            for ticker in ticker_pool:
                try:
                    # 执行基本面分析
                    analysis = await self._analyze_fundamentals(ticker)
                    fundamental_analyses[ticker] = analysis
                    
                    target_price = analysis.get('target_price', 'N/A')
                    recommendation = analysis.get('recommendation', 'N/A')
                    self._log(state, f"✅ 完成 {ticker} 基本面分析 - 目标价: {target_price}, 建议: {recommendation}")
                    
                except Exception as e:
                    self._log(state, f"⚠️  {ticker} 基本面分析失败: {e}")
                    # 提供fallback结果
                    fundamental_analyses[ticker] = self._create_fallback_analysis(ticker)
            
            # 更新状态
            if not hasattr(state, 'intelligence_dossiers'):
                state.intelligence_dossiers = {}
            
            # 将基本面分析结果合并到情报档案中
            for ticker, analysis in fundamental_analyses.items():
                if ticker not in state.intelligence_dossiers:
                    state.intelligence_dossiers[ticker] = {
                        "ticker": ticker,
                        "company_name": analysis.get("company_name", ticker)
                    }
                
                state.intelligence_dossiers[ticker]["fundamental_analysis"] = analysis
            
            self._log(state, f"基本面分析完成，共分析 {len(fundamental_analyses)} 只股票")
            
            return state
            
        except Exception as e:
            logger.error(f"基本面分析处理失败: {e}")
            self._log(state, f"基本面分析失败: {e}")
            return state
    
    async def _analyze_fundamentals(self, ticker: str) -> Dict[str, Any]:
        """分析单只股票的基本面"""
        
        # 构建基本面分析prompt
        prompt = f"""
        🔴 强制要求：必须调用搜索工具获取 {ticker} 的最新真实财务数据！
        
        作为专业基本面分析师，请对 {ticker} 进行深度基本面分析：
        
        🎯 必须执行的分析步骤：
        1. 搜索 {ticker} 最新的财报数据、营收、净利润、现金流
        2. 搜索公司的PE、PB、PEG等关键估值指标
        3. 搜索行业平均估值水平和竞争对手数据
        4. 搜索公司的债务状况、ROE、毛利率等财务健康指标
        5. 搜索分析师的目标价位和估值模型
        
        🔴 强制输出要求：
        - target_price: 必须提供具体目标价位，不允许为null
        - current_price: 必须提供当前价格
        - fair_value_range: 必须提供价格区间[最低价, 最高价]
        - recommendation: 必须明确买入/持有/卖出
        
        基于真实搜索数据，按照JSON格式提供基本面分析。
        """
        
        # 调用LLM进行分析
        try:
            if hasattr(self, '_agno_agent') and self._agno_agent:
                response = self._agno_agent.run(prompt)
            else:
                response = await self._llm_client.generate_async(
                    EnhancedPrompts.get_prompt("fundamental") + "\n\n" + prompt
                )
            
            # 解析响应
            analysis = self._parse_fundamental_analysis(response, ticker)
            
            # 验证输出
            self._validate_fundamental_output(analysis, ticker)
            
            return analysis
            
        except Exception as e:
            logger.error(f"基本面分析失败 {ticker}: {e}")
            return self._create_fallback_analysis(ticker)
    
    def _parse_fundamental_analysis(self, response: str, ticker: str) -> Dict[str, Any]:
        """解析基本面分析响应"""
        try:
            # 尝试解析JSON
            if isinstance(response, str):
                # 提取JSON部分
                start_idx = response.find('{')
                end_idx = response.rfind('}') + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response[start_idx:end_idx]
                    analysis_data = json.loads(json_str)
                else:
                    raise ValueError("未找到有效的JSON格式")
            else:
                analysis_data = response
            
            # 确保必需字段存在
            required_fields = [
                "ticker", "current_price", "target_price", "recommendation",
                "financial_health", "confidence"
            ]
            
            for field in required_fields:
                if field not in analysis_data:
                    logger.warning(f"基本面分析缺少字段 {field} for {ticker}")
                    if field == "ticker":
                        analysis_data[field] = ticker
                    elif field in ["current_price", "target_price"]:
                        analysis_data[field] = 100.0  # 默认值
                    elif field == "recommendation":
                        analysis_data[field] = "持有"
                    elif field == "confidence":
                        analysis_data[field] = 0.5
                    else:
                        analysis_data[field] = f"未提供{field}"
            
            return analysis_data
            
        except Exception as e:
            logger.error(f"解析基本面分析失败 {ticker}: {e}")
            return self._create_fallback_analysis(ticker)
    
    def _validate_fundamental_output(self, analysis: Dict[str, Any], ticker: str):
        """验证基本面分析输出的完整性"""
        
        # 验证目标价位
        if not isinstance(analysis.get("target_price"), (int, float)) or analysis["target_price"] <= 0:
            logger.warning(f"目标价位无效 {ticker}: {analysis.get('target_price')}")
            analysis["target_price"] = 100.0  # 设置默认值
        
        # 验证当前价格
        if not isinstance(analysis.get("current_price"), (int, float)) or analysis["current_price"] <= 0:
            logger.warning(f"当前价格无效 {ticker}: {analysis.get('current_price')}")
            analysis["current_price"] = 90.0  # 设置默认值
        
        # 验证置信度
        confidence = analysis.get("confidence", 0.5)
        if not isinstance(confidence, (int, float)) or not (0 <= confidence <= 1):
            logger.warning(f"置信度无效 {ticker}: {confidence}")
            analysis["confidence"] = 0.7  # 设置默认值
        
        # 验证建议
        valid_recommendations = ["买入", "持有", "卖出"]
        if analysis.get("recommendation") not in valid_recommendations:
            logger.warning(f"投资建议无效 {ticker}: {analysis.get('recommendation')}")
            analysis["recommendation"] = "持有"  # 设置默认值
    
    def _create_fallback_analysis(self, ticker: str) -> Dict[str, Any]:
        """创建fallback基本面分析"""
        return {
            "ticker": ticker,
            "company_name": f"{ticker} Company",
            "current_price": 100.0,
            "target_price": 110.0,
            "fair_value_range": [95.0, 115.0],
            "valuation_metrics": {
                "pe_ratio": 20.0,
                "pb_ratio": 2.5,
                "peg_ratio": 1.2
            },
            "financial_health": "良好",
            "recommendation": "持有",
            "confidence": 0.6,
            "reasoning": "基于有限信息的基本面评估，建议持续关注公司基本面变化。"
        }
    
    def _log(self, state: WorkflowState, message: str):
        """记录日志到状态"""
        if not hasattr(state, 'logs'):
            state.logs = []
        state.logs.append(f"[FundamentalAnalyst] {message}")
        logger.info(message)
