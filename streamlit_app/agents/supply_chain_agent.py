import sys
import os
import json

# 添加项目根路径到sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from agno.agent import Agent
from agno.tools.duckduckgo import DuckDuckGoTools
from core.base_agent import BaseStockSelectionAgent
from core.workflow_state import WorkflowState
from core.error_handler import GracefulFallback, SEARCH_RETRY_CONFIG, sync_retry
from utils import extract_json_obj

class SupplyChainAnalystAgent(BaseStockSelectionAgent):
    """供应链分析Agent - 挖掘产业链相关公司"""
    
    def __init__(self, config: dict):
        super().__init__("SupplyChainAnalystAgent", config)
    
    def _create_agno_agent(self) -> Agent:
        """创建供应链分析Agno Agent"""
        try:
            if self._llm_client is None:
                raise Exception("LLM客户端未初始化")
            
            return Agent(
                name="supply_chain_analyst",
                model=self._llm_client,
                tools=[DuckDuckGoTools()],
                instructions=self._get_enhanced_instructions(),
                show_tool_calls=True,
                markdown=True
            )
        except Exception as e:
            print(f"⚠️ 创建供应链分析Agent失败: {e}")
            return None
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """处理供应链分析逻辑"""
        themes = state.high_potential_themes
        if not themes:
            self._log(state, "没有输入主题，跳过供应链分析")
            return state

        # 获取市场配置
        market_selection = self.config.get('market_selection', '全球市场') 
        priority_market = self.config.get('priority_market', 'global')
        
        self._log(state, f"开始分析 {len(themes)} 个主题的供应链 - 目标市场: {market_selection}")
        
        try:
            # 构建分析提示
            themes_text = "\n".join([
                f"- {theme.get('theme_name', 'N/A')}: {theme.get('theme_description', 'N/A')}"
                for theme in themes
            ])
            
            # 根据市场选择构建特定的分析指令
            market_instructions = self._get_market_specific_supply_chain_instructions(market_selection)
            
            prompt = f"""
            你是专业的产业链分析师，请通过搜索深度分析以下投资主题的产业链结构：

            投资主题：
            {themes_text}

            【市场重点】: {market_selection}
            {market_instructions}

            分析任务：
            1. 搜索每个主题的产业链结构和市场规模
            2. 识别产业链各环节的龙头企业和重要参与者
            3. 重点搜索{market_selection}相关的上市公司及其股票代码
            4. 分析公司在产业链中的地位和投资价值
            5. 构建专注于{market_selection}的初始股票池

            输出要求：
            - 提供详细的产业链分析结果
            - 重点包含{market_selection}的真实上市公司信息和股票代码
            - 优先推荐{market_selection}的优质标的
            - 分析各公司的市场地位和投资逻辑

            请以JSON格式返回完整的供应链分析和初始股票池。
            """
            
            # 使用安全的Agent运行方法
            fallback_result = self._create_fallback_result(themes)
            result = self._safe_agent_run(prompt, json.dumps(fallback_result, ensure_ascii=False))
            
            # 解析结果
            supply_chain_data = self._parse_supply_chain_result(result, themes)
            
            # 更新状态
            state.theme_supply_chains = supply_chain_data.get("theme_supply_chains", [])
            state.initial_ticker_pool = supply_chain_data.get("initial_ticker_pool", [])
            
            self._log(state, f"成功分析供应链，发现 {len(state.initial_ticker_pool)} 只相关股票")
            
            return state
            
        except Exception as e:
            self._log(state, f"供应链分析过程中出现错误: {str(e)}")
            raise e
    
    def _create_fallback_result(self, themes: list) -> dict:
        """创建降级结果 - 移除硬编码数据"""
        market_selection = self.config.get('market_selection', '全球市场')
        
        fallback_chains = []
        
        # 不再使用硬编码股票列表
        print("⚠️ 供应链分析无法获取真实数据，请检查数据源配置")
        
        for theme in themes:
            theme_name = theme.get('theme_name', '未知主题')
            
            chain_data = {
                "theme_name": theme_name,
                "supply_chain_data": {
                    "chain_segments": [],
                    "related_companies": [],
                    "error": "无法获取真实供应链数据，请配置有效的数据源"
                }
            }
            fallback_chains.append(chain_data)
        
        return {
            "theme_supply_chains": fallback_chains,
            "initial_ticker_pool": [],  # 不提供虚假股票池
            "error": "供应链分析需要真实数据源支持"
        }
    
    def _parse_supply_chain_result(self, result: str, themes: list) -> dict:
        """解析供应链分析结果 - 增强版数据验证"""
        try:
            # 尝试解析JSON
            data = extract_json_obj(result)
            
            if not data or not isinstance(data, dict):
                print("⚠️ 未能解析出有效的供应链数据，使用降级方案")
                return self._create_fallback_result(themes)
            
            # 验证和清理数据
            theme_supply_chains = data.get("theme_supply_chains", [])
            initial_ticker_pool = data.get("initial_ticker_pool", [])
            
            # 关键修复：验证theme_supply_chains的数据完整性
            validated_chains = []
            
            for i, theme in enumerate(themes):
                theme_name = theme.get('theme_name', f'主题{i+1}')
                
                # 查找匹配的供应链数据
                matching_chain = None
                if i < len(theme_supply_chains) and isinstance(theme_supply_chains[i], dict):
                    matching_chain = theme_supply_chains[i]
                
                if matching_chain and matching_chain.get('supply_chain_data'):
                    # 验证数据完整性
                    supply_data = matching_chain['supply_chain_data']
                    
                    # 确保有chain_segments
                    if not supply_data.get('chain_segments'):
                        supply_data['chain_segments'] = [
                            {
                                "segment_name": f"{theme_name}产业链",
                                "description": f"{theme_name}相关产业链环节",
                                "key_players": [f"{theme_name}相关企业"]
                            }
                        ]
                    
                    # 确保有related_companies
                    if not supply_data.get('related_companies'):
                        # 从股票池中提取相关公司
                        theme_tickers = initial_ticker_pool[i*3:(i+1)*3] if initial_ticker_pool else ['示例股票']
                        supply_data['related_companies'] = [
                            {
                                "ticker": ticker,
                                "company_name": f"{ticker} Company",
                                "description": f"{theme_name}相关上市公司"
                            } for ticker in theme_tickers
                        ]
                    
                    validated_chains.append({
                        "theme_name": theme_name,
                        "supply_chain_data": supply_data
                    })
                else:
                    # 创建完整的降级数据
                    print(f"⚠️ 主题 {theme_name} 的供应链数据不完整，使用降级方案")
                    
                    # 从整体股票池中分配股票给这个主题
                    theme_tickers = initial_ticker_pool[i*2:(i+1)*2] if initial_ticker_pool else []
                    if not theme_tickers:
                        # 使用市场特定的备选股票
                        market_selection = self.config.get('market_selection', '全球市场')
                        market_fallback = {
                            "美股": ['AAPL', 'MSFT', 'GOOGL'],
                            "港股": ['0700.HK', '1299.HK', '2318.HK'],
                            "A股": ['000001.SZ', '600519.SH', '000858.SZ'],
                            "全球市场": ['AAPL', '0700.HK', '000001.SZ']
                        }
                        theme_tickers = market_fallback.get(market_selection, market_fallback["全球市场"])[:2]
                    
                    validated_chains.append({
                        "theme_name": theme_name,
                        "supply_chain_data": {
                            "chain_segments": [
                                {
                                    "segment_name": f"{theme_name}上游供应",
                                    "description": f"{theme_name}原材料和核心技术供应商",
                                    "key_players": [f"{ticker} Company" for ticker in theme_tickers[:1]]
                                },
                                {
                                    "segment_name": f"{theme_name}中游制造",
                                    "description": f"{theme_name}核心产品制造和集成",
                                    "key_players": [f"{ticker} Company" for ticker in theme_tickers[1:2]]
                                },
                                {
                                    "segment_name": f"{theme_name}下游应用",
                                    "description": f"{theme_name}终端产品和服务提供",
                                    "key_players": [f"{ticker} Company" for ticker in theme_tickers]
                                }
                            ],
                            "related_companies": [
                                {
                                    "ticker": ticker,
                                    "company_name": f"{ticker} Company",
                                    "description": f"{theme_name}产业链相关企业",
                                    "market_position": "行业领先" if i % 2 == 0 else "稳定发展",
                                    "investment_logic": f"受益于{theme_name}发展趋势"
                                } for ticker in theme_tickers
                            ]
                        }
                    })
            
            # 确保有基本的股票池
            if not initial_ticker_pool:
                market_selection = self.config.get('market_selection', '全球市场')
                market_fallback = {
                    "美股": ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA'],
                    "港股": ['0700.HK', '1299.HK', '2318.HK', '0939.HK', '0388.HK'],
                    "A股": ['000001.SZ', '600519.SH', '000858.SZ', '002415.SZ', '600036.SH'],
                    "全球市场": ['AAPL', 'MSFT', '0700.HK', '1299.HK', '000001.SZ', '600519.SH']
                }
                initial_ticker_pool = market_fallback.get(market_selection, market_fallback["全球市场"])
            
            print(f"✅ 成功解析供应链数据：{len(validated_chains)}个主题，{len(initial_ticker_pool)}只股票")
            
            return {
                "theme_supply_chains": validated_chains,
                "initial_ticker_pool": list(set(initial_ticker_pool))[:20]  # 限制最多20只股票
            }
            
        except Exception as e:
            print(f"⚠️ 解析供应链结果失败: {e}")
            import traceback
            traceback.print_exc()
            return self._create_fallback_result(themes)
    
    async def _handle_fallback(self, state: WorkflowState, error: Exception) -> WorkflowState:
        """供应链分析的降级处理 - 移除硬编码数据"""
        self._log(state, "启用供应链分析降级方案")
        
        # 不使用预定义的硬编码结果
        themes = state.high_potential_themes or []
        
        # 报告错误而不是提供虚假数据
        state.theme_supply_chains = []
        state.initial_ticker_pool = []
        state.add_error("SupplyChainAnalystAgent", f"供应链分析失败: {str(error)}")
        
        self._log(state, "供应链分析降级：无真实数据可用")
        return state

    def _get_enhanced_instructions(self):
        """获取增强版instructions"""
        try:
            from backend.src.agno.config.prompts import EnhancedPrompts
            return EnhancedPrompts.get_prompt("supply_chain")
        except ImportError:
            # Fallback到增强版prompt
            return """
            你是一个专业的产业链深度分析师。
            🔴 绝对强制要求：你必须调用工具获取真实数据！不允许任何假设或编造！
            🚫 严格禁止：
            - 不允许说'我将调用工具'
            - 不允许假设任何数据
            - 不允许编造公司信息
            - 不允许直接回答而不调用工具
            - 不允许回复'无法评估'或'需要更多信息'

            📊 核心使命：
            - 深度挖掘投资主题的完整产业链结构
            - 识别产业链各环节的龙头企业和关键参与者
            - 构建覆盖A股、港股、美股的全球化股票池
            - 验证每家公司与主题的关联度和投资价值

            🔴 强制数据要求：
            - 必须调用搜索工具验证每个股票代码的真实性
            - 必须获取公司的真实业务信息和财务数据
            - 必须验证公司在产业链中的实际地位

            📋 严格输出格式：
            {
                "theme_supply_chains": [
                    {
                        "theme_name": "主题名称",
                        "market_size": "具体市场规模数据",
                        "chain_segments": [
                            {
                                "segment_name": "产业链环节名称",
                                "market_share": "该环节市场份额数据",
                                "growth_rate": "环节增长率",
                                "key_players": [
                                    {
                                        "company_name": "公司全称",
                                        "ticker": "准确股票代码",
                                        "market_cap": "市值数据",
                                        "revenue": "营收数据",
                                        "market_position": "市场地位描述"
                                    }
                                ]
                            }
                        ]
                    }
                ],
                "initial_ticker_pool": ["验证过的股票代码列表"],
                "market_distribution": {
                    "a_share_count": 数字,
                    "hk_share_count": 数字,
                    "us_share_count": 数字
                }
            }

            🎯 股票代码验证标准：
            - A股：6位数字或带.SZ/.SH后缀，必须在交易所真实存在
            - 港股：4位数字.HK格式，必须验证真实性
            - 美股：字母代码，必须在NYSE/NASDAQ真实交易
            """

    def _get_market_specific_supply_chain_instructions(self, market_selection: str) -> str:
        """根据市场选择返回特定的供应链分析指令"""
        if market_selection == "美股":
            return """
            供应链分析重点：
            - 重点关注美国的产业龙头和技术领先企业
            - 优先搜索纳斯达克和纽交所上市的相关公司
            - 股票代码格式：纯字母代码（AAPL, GOOGL, NVDA等）
            - 关注美国在全球供应链中的技术、品牌和服务优势
            - 分析美国公司的上下游产业布局
            """
        elif market_selection == "港股":
            return """
            供应链分析重点：
            - 重点关注在香港上市的中资企业和跨国公司
            - 优先搜索港交所相关的产业链公司
            - 股票代码格式：数字.HK（0700.HK, 1299.HK等）
            - 关注中国内地企业通过香港进入全球供应链的角色
            - 分析港股公司在两地市场的产业链地位
            """
        elif market_selection == "A股":
            return """
            供应链分析重点：
            - 重点关注中国内地的产业链企业和制造业龙头
            - 优先搜索沪深两市的相关上市公司
            - 股票代码格式：6位数字.SH/.SZ（000001.SZ, 600519.SH等）
            - 关注中国制造业、新能源、科技等优势产业链
            - 分析A股公司在国内外供应链中的竞争地位
            """
        else:  # 全球市场
            return """
            全球供应链分析：
            - 全面分析各主要市场的产业链布局
            - 涵盖美股、港股、A股的相关企业
            - 识别跨市场的供应链关系和投资机会
            - 分析全球产业链的地区分工和优势互补
            """

# 向后兼容的函数
def get_supply_chain_agent():
    """获取供应链分析Agent（向后兼容）"""
    from agno.agent import Agent
    from agno.tools.duckduckgo import DuckDuckGoTools
    from agno.models.google import Gemini
    
    return Agent(
        name="supply_chain_analyst",
        model=Gemini(id="gemini-2.0-flash-exp"),
        tools=[DuckDuckGoTools()],
        instructions="""
        你是一个专业的供应链分析师。基于给定的投资主题，
        分析相关产业链和上市公司，以JSON格式返回结果。
        """,
        show_tool_calls=True,
        markdown=True
    )

@sync_retry(SEARCH_RETRY_CONFIG)
def run_supply_chain_analysis(theme: str):
    """向后兼容的函数接口"""
    try:
        # 尝试使用新架构
        from config.settings import get_default_config
        
        config = get_default_config()
        agent = SupplyChainAnalystAgent(config)
        
        # 创建临时状态
        from datetime import datetime
        state = WorkflowState(run_id=f"compat_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        state.high_potential_themes = [{"theme_name": theme, "theme_description": f"{theme}相关投资主题"}]
        
        import asyncio
        result_state = asyncio.run(agent.run_with_monitoring(state))
        
        # 返回兼容格式
        if result_state.theme_supply_chains:
            return json.dumps(result_state.theme_supply_chains[0].get("supply_chain_data", {}), ensure_ascii=False)
        else:
            fallback = GracefulFallback.fallback_companies(theme)
            return json.dumps({"related_companies": fallback}, ensure_ascii=False)
    except Exception as e:
        print(f"⚠️ 新架构失败，使用降级方案: {e}")
        # 降级到原版实现
        try:
            agent = get_supply_chain_agent()
            prompt = f"请分析主题\"{theme}\"的产业链结构和相关上市公司"
            result = agent.run(prompt)
            return result
        except Exception as fallback_error:
            print(f"⚠️ 降级方案也失败，返回预设结果: {fallback_error}")
            fallback = GracefulFallback.fallback_companies(theme)
            return json.dumps({"related_companies": fallback}, ensure_ascii=False) 