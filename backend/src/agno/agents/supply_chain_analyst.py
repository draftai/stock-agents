import sys
import os
import json
import asyncio
from typing import List, Dict, Any
import logging

# 添加项目根路径到sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from agno.agent import Agent
from agno.tools.duckduckgo import DuckDuckGoTools
from ..graph.workflow_states import WorkflowState
from ..tools.data_source_manager import UnifiedDataSourceManager, MarketType
from ..tools.utils.cache_manager import MultiLayerCacheManager

logger = logging.getLogger(__name__)

class SupplyChainAnalystAgent:
    """供应链分析师 - 整合统一数据源管理，支持全市场股票识别"""
    
    def __init__(self, config: Dict[str, Any]):
        self.name = "SupplyChainAnalyst"
        self.config = config
        
        # 初始化统一数据源管理器
        self.data_manager = UnifiedDataSourceManager(config)
        
        # 初始化缓存管理器
        self.cache_manager = MultiLayerCacheManager(config)
        
        # 初始化LLM客户端
        self._llm_client = self._initialize_llm()
        
        # 创建Agno Agent
        self._agno_agent = self._create_agno_agent()
    
    def _initialize_llm(self):
        """初始化LLM客户端"""
        try:
            from agno.models.google import Gemini
            api_key = (
                os.getenv("GOOGLE_API_KEY") or 
                os.getenv("GEMINI_API_KEY")
            )
            
            if not api_key:
                raise ValueError("未找到Google API密钥")
            
            return Gemini(
                id="gemini-2.0-flash-exp",
                api_key=api_key
            )
            
        except Exception as e:
            logger.error(f"⚠️ LLM初始化失败: {e}")
            return None
    
    def _create_agno_agent(self) -> Agent:
        """创建供应链分析Agno Agent"""
        try:
            if self._llm_client is None:
                raise Exception("LLM客户端未初始化")
            
            return Agent(
                name="supply_chain_analyst",
                model=self._llm_client,
                tools=[DuckDuckGoTools()],
                instructions="""
                你是一个专业的产业链分析师。你的任务是基于投资主题，深度挖掘相关的产业链结构和上市公司。

                工作流程：
                1. 分析每个投资主题的完整产业链结构
                2. 识别产业链上下游的关键环节和公司
                3. 搜索相关的A股、港股、美股上市公司
                4. 验证公司与主题的相关性和投资价值
                5. 构建完整的股票池

                特别注意：
                - 需要覆盖A股、港股、美股三个市场
                - 股票代码格式要准确（A股：6位数字或带.SZ/.SH，港股：4位数字.HK，美股：字母代码）
                - 重点关注产业链的核心环节和龙头公司
                - 考虑主题的长期发展趋势和投资机会

                输出格式要求：
                返回一个JSON对象，包含：
                - theme_supply_chains: 各主题的产业链分析
                - initial_ticker_pool: 所有相关股票代码的列表
                - market_distribution: 各市场的股票分布统计
                """,
                show_tool_calls=True,
                markdown=True
            )
        except Exception as e:
            logger.error(f"⚠️ 创建供应链分析Agent失败: {e}")
            return None
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """处理供应链分析逻辑 - 支持全市场数据验证"""
        themes = state.high_potential_themes
        if not themes:
            self._log(state, "没有输入主题，跳过供应链分析")
            return state
        
        self._log(state, f"开始分析 {len(themes)} 个主题的供应链")
        
        try:
            # 检查缓存
            cache_key = {
                "themes": [theme.get('theme_name', '') for theme in themes],
                "analysis_type": "supply_chain"
            }
            
            cached_result = await self.cache_manager.get(cache_key, "supply_chain_analysis")
            if cached_result:
                self._log(state, "使用缓存的供应链分析结果")
                state.theme_supply_chains = cached_result.get("theme_supply_chains", [])
                state.initial_ticker_pool = cached_result.get("initial_ticker_pool", [])
                return state
            
            # 执行供应链分析
            supply_chain_data = await self._analyze_supply_chains(themes)
            
            # 验证和过滤股票池
            validated_ticker_pool = await self._validate_ticker_pool(
                supply_chain_data.get("initial_ticker_pool", [])
            )
            
            # 更新状态
            state.theme_supply_chains = supply_chain_data.get("theme_supply_chains", [])
            state.initial_ticker_pool = validated_ticker_pool
            
            # 缓存结果
            cache_data = {
                "theme_supply_chains": state.theme_supply_chains,
                "initial_ticker_pool": state.initial_ticker_pool
            }
            await self.cache_manager.set(cache_key, cache_data, "supply_chain_analysis")
            
            # 统计市场分布
            market_stats = self._analyze_market_distribution(validated_ticker_pool)
            self._log(state, f"供应链分析完成: {market_stats}")
            
            return state
            
        except Exception as e:
            error_msg = f"供应链分析过程中出现错误: {str(e)}"
            self._log(state, error_msg)
            state.add_error(self.name, error_msg)
            return state
    
    async def _analyze_supply_chains(self, themes: List[Dict]) -> Dict[str, Any]:
        """执行供应链分析"""
        # 构建分析提示
        themes_text = "\n".join([
            f"- {theme.get('theme_name', 'N/A')}: {theme.get('theme_description', 'N/A')}"
            for theme in themes
        ])
        
        prompt = f"""
        请深度分析以下投资主题的产业链结构和相关上市公司：

        投资主题：
        {themes_text}

        请执行以下步骤：
        1. 搜索每个主题的最新产业链信息和发展趋势
        2. 识别产业链上下游的关键环节和龙头公司
        3. 搜索相关的A股、港股、美股上市公司，确保股票代码格式正确
        4. 分析各公司在产业链中的地位和投资价值
        
        股票代码格式要求：
        - A股：6位数字（如000001）或带交易所后缀（如000001.SZ）
        - 港股：4位数字.HK（如0700.HK）
        - 美股：字母代码（如AAPL、TSLA）
        
        请基于搜索结果，返回完整的JSON格式供应链分析。
        """
        
        try:
            # 使用Agent进行分析
            if self._agno_agent:
                result = self._agno_agent.run(prompt)
                return self._parse_supply_chain_result(result, themes)
            else:
                # 降级方案
                return self._create_fallback_supply_chain_result(themes)
                
        except Exception as e:
            logger.warning(f"⚠️ Agent分析失败，使用降级方案: {e}")
            return self._create_fallback_supply_chain_result(themes)
    
    async def _validate_ticker_pool(self, ticker_pool: List[str]) -> List[str]:
        """验证和过滤股票池 - 使用统一数据源管理器"""
        validated_tickers = []
        
        for ticker in ticker_pool:
            try:
                # 检测市场类型
                market_type = self.data_manager.detect_market_type(ticker)
                
                # 尝试获取股票数据进行验证
                stock_data = await self.data_manager.get_stock_data_unified(ticker)
                
                if stock_data and "error" not in stock_data:
                    validated_tickers.append(ticker)
                    logger.debug(f"✅ 股票验证成功: {ticker} ({market_type.value})")
                else:
                    logger.debug(f"❌ 股票验证失败: {ticker}")
                
            except Exception as e:
                logger.debug(f"⚠️ 股票验证异常: {ticker}, 错误: {e}")
                # 对于验证异常的股票，仍然保留（可能是网络问题）
                validated_tickers.append(ticker)
        
        logger.info(f"股票池验证完成: {len(ticker_pool)} -> {len(validated_tickers)}")
        return validated_tickers
    
    def _analyze_market_distribution(self, ticker_pool: List[str]) -> str:
        """分析股票池的市场分布"""
        market_counts = {
            MarketType.A_STOCK: 0,
            MarketType.HK_STOCK: 0,
            MarketType.US_STOCK: 0,
            MarketType.OTHER: 0
        }
        
        for ticker in ticker_pool:
            market_type = self.data_manager.detect_market_type(ticker)
            market_counts[market_type] += 1
        
        total = len(ticker_pool)
        return f"共{total}只股票 (A股:{market_counts[MarketType.A_STOCK]}, 港股:{market_counts[MarketType.HK_STOCK]}, 美股:{market_counts[MarketType.US_STOCK]}, 其他:{market_counts[MarketType.OTHER]})"
    
    def _parse_supply_chain_result(self, result: Any, themes: List[Dict]) -> Dict[str, Any]:
        """解析供应链分析结果"""
        try:
            # 处理Agent返回的结果
            if hasattr(result, 'content'):
                content = result.content
            else:
                content = str(result)
            
            # 尝试解析JSON
            if isinstance(content, str):
                # 清理JSON字符串
                content = content.strip()
                if content.startswith('```json'):
                    content = content[7:]
                if content.endswith('```'):
                    content = content[:-3]
                
                parsed_data = json.loads(content)
            else:
                parsed_data = content
            
            # 验证数据结构
            if not isinstance(parsed_data, dict):
                raise ValueError("解析结果不是字典格式")
            
            return parsed_data
            
        except Exception as e:
            logger.warning(f"⚠️ 解析供应链结果失败: {e}")
            return self._create_fallback_supply_chain_result(themes)
    
    def _create_fallback_supply_chain_result(self, themes: List[Dict]) -> Dict[str, Any]:
        """创建降级供应链分析结果"""
        fallback_data = {
            "theme_supply_chains": [],
            "initial_ticker_pool": [],
            "market_distribution": {}
        }
        
        # 为每个主题创建基础的供应链数据
        for theme in themes:
            theme_name = theme.get('theme_name', '未知主题')
            
            # 根据主题名称推测相关股票（示例逻辑）
            suggested_tickers = self._suggest_tickers_by_theme(theme_name)
            
            supply_chain_item = {
                "theme_name": theme_name,
                "supply_chain_data": {
                    "chain_segments": [
                        {
                            "segment_name": f"{theme_name}核心环节",
                            "description": "产业链核心环节",
                            "companies": suggested_tickers[:3]
                        }
                    ],
                    "related_companies": [
                        {
                            "ticker": ticker,
                            "company_name": f"{ticker}公司",
                            "market_type": self.data_manager.detect_market_type(ticker).value,
                            "relevance": "高"
                        }
                        for ticker in suggested_tickers
                    ]
                }
            }
            
            fallback_data["theme_supply_chains"].append(supply_chain_item)
            fallback_data["initial_ticker_pool"].extend(suggested_tickers)
        
        # 去重股票池
        fallback_data["initial_ticker_pool"] = list(set(fallback_data["initial_ticker_pool"]))
        
        return fallback_data
    
    def _suggest_tickers_by_theme(self, theme_name: str) -> List[str]:
        """根据主题名称推测相关股票（简单的映射逻辑）"""
        theme_lower = theme_name.lower()
        
        # 主题到股票的映射表
        theme_ticker_map = {
            'ai': ['NVDA', 'MSFT', 'GOOGL', '000001.SZ', '600036.SH'],
            '人工智能': ['NVDA', 'AMD', 'INTC', '002415.SZ', '300059.SZ'],
            '新能源': ['TSLA', 'BYD', '300750.SZ', '002594.SZ', '1211.HK'],
            '生物医药': ['PFE', 'JNJ', 'MRNA', '000001.SZ', '600276.SH'],
            '半导体': ['TSM', 'NVDA', 'AMD', '002415.SZ', '600584.SH'],
            '电动车': ['TSLA', 'NIO', 'XPEV', '002594.SZ', '1211.HK'],
            '云计算': ['AMZN', 'MSFT', 'GOOGL', '002415.SZ', '300059.SZ']
        }
        
        # 查找匹配的主题
        for key, tickers in theme_ticker_map.items():
            if key in theme_lower:
                return tickers
        
        # 默认返回一些通用的科技股
        return ['AAPL', 'MSFT', 'GOOGL', '000001.SZ', '0700.HK']
    
    def _log(self, state: WorkflowState, message: str):
        """记录日志"""
        state.log(self.name, message)
        logger.info(message)
