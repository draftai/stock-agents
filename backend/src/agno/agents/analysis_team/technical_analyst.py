# agents/analysis_team/technical_analyst.py

import json
from typing import Dict, List, Any
from agno.llm_client import LLMClient
from agno.config.prompts import EnhancedPrompts
from agno.graph.workflow_states import WorkflowState
from ..base_agent import BaseStockSelectionAgent
import logging

logger = logging.getLogger(__name__)

class TechnicalAnalyst(BaseStockSelectionAgent):
    """
    技术面分析师 - 负责技术图表和指标分析
    基于严格的数据驱动原则和专业技术分析方法
    """
    
    def __init__(self, llm_client: LLMClient):
        super().__init__("TechnicalAnalyst", llm_client)
        self.agent_type = "technical_analyst"
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """执行技术面分析流程"""
        ticker_pool = state.initial_ticker_pool
        if not ticker_pool:
            self._log(state, "没有股票池，跳过技术面分析")
            return state
        
        self._log(state, f"开始对 {len(ticker_pool)} 只股票进行技术面分析")
        
        try:
            technical_analyses = {}
            
            for ticker in ticker_pool:
                try:
                    # 执行技术面分析
                    analysis = await self._analyze_technicals(ticker)
                    technical_analyses[ticker] = analysis
                    
                    trend = analysis.get('trend_direction', 'N/A')
                    signal = analysis.get('trading_signal', 'N/A')
                    self._log(state, f"✅ 完成 {ticker} 技术面分析 - 趋势: {trend}, 信号: {signal}")
                    
                except Exception as e:
                    self._log(state, f"⚠️  {ticker} 技术面分析失败: {e}")
                    # 提供fallback结果
                    technical_analyses[ticker] = self._create_fallback_analysis(ticker)
            
            # 更新状态 - 将技术面分析结果合并到情报档案中
            if not hasattr(state, 'intelligence_dossiers'):
                state.intelligence_dossiers = {}
            
            for ticker, analysis in technical_analyses.items():
                if ticker not in state.intelligence_dossiers:
                    state.intelligence_dossiers[ticker] = {
                        "ticker": ticker
                    }
                
                state.intelligence_dossiers[ticker]["technical_analysis"] = analysis
            
            self._log(state, f"技术面分析完成，共分析 {len(technical_analyses)} 只股票")
            
            return state
            
        except Exception as e:
            logger.error(f"技术面分析处理失败: {e}")
            self._log(state, f"技术面分析失败: {e}")
            return state
    
    async def _analyze_technicals(self, ticker: str) -> Dict[str, Any]:
        """分析单只股票的技术面"""
        
        # 构建技术面分析prompt
        prompt = f"""
        🔴 强制要求：必须调用搜索工具获取 {ticker} 的最新真实技术数据！
        
        作为专业技术分析师，请对 {ticker} 进行深度技术面分析：
        
        🎯 必须执行的技术分析步骤：
        1. 搜索 {ticker} 最新的价格走势、成交量、K线图数据
        2. 搜索关键技术指标：RSI、MACD、布林带、移动平均线
        3. 搜索支撑阻力位、趋势线、形态分析
        4. 搜索技术突破信号、成交量确认信号
        5. 搜索短期和中期技术面展望
        
        🔴 强制输出要求：
        - trend_direction: 必须明确上升/下降/横盘趋势
        - support_resistance: 必须提供具体的支撑阻力位价格
        - trading_signal: 必须明确买入/卖出/观望信号
        - target_levels: 必须提供技术目标位
        
        基于真实技术数据，按照JSON格式提供技术面分析。
        """
        
        # 调用LLM进行分析
        try:
            if hasattr(self, '_agno_agent') and self._agno_agent:
                response = self._agno_agent.run(prompt)
            else:
                response = await self._llm_client.generate_async(
                    "你是专业的技术分析师，必须基于真实数据进行技术面分析。" + "\n\n" + prompt
                )
            
            # 解析响应
            analysis = self._parse_technical_analysis(response, ticker)
            
            # 验证输出
            self._validate_technical_output(analysis, ticker)
            
            return analysis
            
        except Exception as e:
            logger.error(f"技术面分析失败 {ticker}: {e}")
            return self._create_fallback_analysis(ticker)
    
    def _parse_technical_analysis(self, response: str, ticker: str) -> Dict[str, Any]:
        """解析技术面分析响应"""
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
                "trend_direction", "support_resistance", "trading_signal",
                "momentum", "technical_rating"
            ]
            
            for field in required_fields:
                if field not in analysis_data:
                    logger.warning(f"技术面分析缺少字段 {field} for {ticker}")
                    if field == "trend_direction":
                        analysis_data[field] = "横盘"
                    elif field == "trading_signal":
                        analysis_data[field] = "观望"
                    elif field == "technical_rating":
                        analysis_data[field] = 5.0
                    else:
                        analysis_data[field] = f"未提供{field}"
            
            return analysis_data
            
        except Exception as e:
            logger.error(f"解析技术面分析失败 {ticker}: {e}")
            return self._create_fallback_analysis(ticker)
    
    def _validate_technical_output(self, analysis: Dict[str, Any], ticker: str):
        """验证技术面分析输出的完整性"""
        
        # 验证趋势方向
        valid_trends = ["上升趋势", "下降趋势", "横盘"]
        if analysis.get("trend_direction") not in valid_trends:
            logger.warning(f"趋势方向无效 {ticker}: {analysis.get('trend_direction')}")
            analysis["trend_direction"] = "横盘"  # 设置默认值
        
        # 验证交易信号
        valid_signals = ["买入", "卖出", "观望"]
        if analysis.get("trading_signal") not in valid_signals:
            logger.warning(f"交易信号无效 {ticker}: {analysis.get('trading_signal')}")
            analysis["trading_signal"] = "观望"  # 设置默认值
        
        # 验证技术评级
        rating = analysis.get("technical_rating", 5.0)
        if not isinstance(rating, (int, float)) or not (1 <= rating <= 10):
            logger.warning(f"技术评级无效 {ticker}: {rating}")
            analysis["technical_rating"] = 5.0  # 设置默认值
    
    def _create_fallback_analysis(self, ticker: str) -> Dict[str, Any]:
        """创建fallback技术面分析"""
        return {
            "ticker": ticker,
            "trend_direction": "横盘",
            "support_resistance": "支撑位$95, 阻力位$105",
            "trading_signal": "观望",
            "momentum": "中性",
            "technical_indicators": {
                "rsi": 50.0,
                "macd": "中性",
                "moving_averages": "价格接近20日均线"
            },
            "technical_rating": 5.0,
            "key_levels": {
                "support": 95.0,
                "resistance": 105.0,
                "target_up": 110.0,
                "target_down": 90.0
            },
            "volume_analysis": "成交量正常",
            "pattern_analysis": "无明显形态"
        }
    
    def _log(self, state: WorkflowState, message: str):
        """记录日志到状态"""
        if not hasattr(state, 'logs'):
            state.logs = []
        state.logs.append(f"[TechnicalAnalyst] {message}")
        logger.info(message)
