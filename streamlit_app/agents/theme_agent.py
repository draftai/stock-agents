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
from utils import extract_json_array

class ThemeDiscoveryAgent(BaseStockSelectionAgent):
    """主题发现Agent - 智能识别投资热点主题"""
    
    def __init__(self, config: dict):
        super().__init__("ThemeDiscoveryAgent", config)
    
    def _create_agno_agent(self) -> Agent:
        """创建主题发现Agno Agent"""
        try:
            if self._llm_client is None:
                raise Exception("LLM客户端未初始化")
            
            # 导入增强版prompts
            try:
                from backend.src.agno.config.prompts import EnhancedPrompts
                enhanced_instructions = EnhancedPrompts.get_prompt("theme_discovery")
            except ImportError:
                # 如果无法导入，使用原始prompt作为fallback
                enhanced_instructions = """
                你是一个专业的投资主题发现分析师。你的任务是基于用户提供的投资方向，
                通过网络搜索发现当前最热门和最具投资潜力的相关主题。

                工作流程：
                1. 基于用户输入的方向，搜索相关的最新市场信息和投资趋势
                2. 识别具有高增长潜力的投资主题
                3. 评估每个主题的投资价值和风险
                4. 按照置信度排序，返回JSON格式的结果

                输出格式要求：
                返回一个JSON数组，每个主题包含以下字段：
                - theme_name: 主题名称
                - theme_description: 主题描述
                - confidence_score: 置信度评分(1-10)
                - market_size: 市场规模描述
                - growth_potential: 增长潜力描述
                - key_drivers: 关键驱动因素列表
                - key_catalysts: 关键催化剂
                - example_tickers: 示例股票代码列表

                注意：
                - 置信度评分要客观，基于市场数据和趋势
                - 优先关注有实际业务支撑的主题
                - 避免过于投机的概念股主题
                """
            
            return Agent(
                name="theme_discovery_agent",
                model=self._llm_client,
                tools=[DuckDuckGoTools()],
                instructions=enhanced_instructions,
                show_tool_calls=True,
                markdown=True
            )
        except Exception as e:
            print(f"⚠️ 创建主题发现Agent失败: {e}")
            return None
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """处理主题发现逻辑"""
        direction = state.input_direction
        self._log(state, f"开始分析投资方向: {direction}")
        
        # 获取市场配置
        market_selection = self.config.get('market_selection', '全球市场')
        priority_market = self.config.get('priority_market', 'global')
        
        self._log(state, f"目标市场: {market_selection} (优先级: {priority_market})")
        
        try:
            # 根据市场选择构建专项搜索提示
            market_specific_instructions = self._get_market_specific_instructions(market_selection)
            
            # 构建优化版搜索提示 - 集成市场筛选并要求中文输出
            prompt = f"""
            你是专业的投资主题发现分析师，请通过搜索分析投资方向 "{direction}" 的相关投资机会。
            
            【市场重点】: {market_selection}
            {market_specific_instructions}
            
            【重要要求】: 所有主题名称和描述必须使用中文，便于中文用户理解。
            
            分析步骤：
            1. 搜索 "{direction}" 相关的最新市场动态、行业报告和投资趋势
            2. 搜索该领域的市场规模、增长潜力和主要参与者
            3. 重点搜索{market_selection}相关的上市公司股票代码和基本业务信息
            4. 搜索政策环境、技术进展等关键催化因素
            
            输出要求：
            - 识别3-8个最具潜力的投资主题，主题名称必须是中文
            - 主题描述、关键催化剂等所有文本内容都必须是中文
            - 提供市场规模和增长率的具体数据（尽可能准确）
            - 重点包含{market_selection}的真实股票代码
            - 基于搜索结果给出客观的置信度评分(1-10)
            
            JSON格式示例：
            {{
                "theme_name": "人工智能芯片",
                "theme_description": "AI芯片市场快速增长，驱动算力需求",
                "key_catalysts": "ChatGPT推动AI应用，政策支持",
                "market_size": "500亿美元",
                "growth_rate": "25%",
                "confidence_score": 8.5,
                "example_tickers": ["NVDA", "AMD"]
            }}
            
            请严格按照以上格式返回JSON数组，确保所有文本内容都是中文。
            """
            
            # 使用安全的Agent运行方法
            fallback_themes = GracefulFallback.fallback_themes(direction)
            result = self._safe_agent_run(prompt, json.dumps(fallback_themes, ensure_ascii=False))
            
            # 解析结果
            themes = self._parse_themes_result(result, direction)
            
            # 更新状态
            state.high_potential_themes = themes
            self._log(state, f"成功发现 {len(themes)} 个投资主题")
            
            return state
            
        except Exception as e:
            self._log(state, f"主题发现过程中出现错误: {str(e)}")
            raise e
    
    def _get_market_specific_instructions(self, market_selection: str) -> str:
        """根据市场选择返回特定的搜索指令"""
        if market_selection == "美股":
            return """
            重点关注：
            - 纳斯达克(NASDAQ)和纽约证交所(NYSE)上市公司
            - 股票代码格式：纯字母代码（如 AAPL, GOOGL, MSFT）
            - 重点搜索美国相关的政策、监管和市场动态
            - 关注美国科技、医疗、金融等领域的领先企业
            """
        elif market_selection == "港股":
            return """
            重点关注：
            - 香港交易所(HKEX)上市公司
            - 股票代码格式：数字.HK（如 0700.HK, 1299.HK, 2318.HK）
            - 重点搜索香港和中概股相关的政策动态
            - 关注互联网、地产、金融、消费等在港上市的企业
            """
        elif market_selection == "A股":
            return """
            重点关注：
            - 上海证券交易所和深圳证券交易所上市公司
            - 股票代码格式：6位数字.SH或.SZ（如 000001.SZ, 600519.SH）
            - 重点搜索中国大陆的政策、行业规划和市场趋势
            - 关注制造业、新能源、医药、消费等A股优势领域
            """
        else:  # 全球市场
            return """
            全面覆盖：
            - 美股（纯字母代码）、港股（数字.HK）、A股（6位数字.SH/.SZ）
            - 关注全球主要市场的政策和趋势动态
            - 寻找跨市场的投资机会和相关性
            """
    
    def _parse_themes_result(self, result: str, direction: str) -> list:
        """解析主题发现结果"""
        try:
            # 尝试解析JSON
            themes = extract_json_array(result)
            
            if not themes:
                self._log(None, "未能解析出有效的主题数据，使用降级方案")
                return GracefulFallback.fallback_themes(direction)
            
            # 验证和清理数据
            validated_themes = []
            for theme in themes:
                if isinstance(theme, dict) and theme.get('theme_name'):
                    # 确保必要字段存在
                    validated_theme = {
                        'theme_name': theme.get('theme_name', '未知主题'),
                        'theme_description': theme.get('theme_description', '暂无描述'),
                        'confidence_score': float(theme.get('confidence_score', 6.0)),
                        'market_size': theme.get('market_size', '暂无数据'),
                        'growth_potential': theme.get('growth_potential', '暂无数据'),
                        'key_drivers': theme.get('key_drivers', []),
                        'key_catalysts': theme.get('key_catalysts', '暂无'),
                        'example_tickers': theme.get('example_tickers', [])
                    }
                    validated_themes.append(validated_theme)
            
            # 按置信度排序
            validated_themes.sort(key=lambda x: x['confidence_score'], reverse=True)
            
            # 应用配置的最大主题数和最小置信度
            max_themes = self.config.get('theme_discovery', {}).get('max_themes', 8)
            min_confidence = self.config.get('theme_discovery', {}).get('min_confidence_score', 7.0)
            
            # 过滤低置信度主题
            filtered_themes = [
                theme for theme in validated_themes 
                if theme['confidence_score'] >= min_confidence
            ]
            
            # 如果过滤后主题太少，放宽置信度要求
            if len(filtered_themes) < 3:
                filtered_themes = validated_themes[:max(3, max_themes // 2)]
            
            return filtered_themes[:max_themes]  # 限制最大数量
            
        except Exception as e:
            print(f"⚠️ 解析主题结果失败: {e}")
            return GracefulFallback.fallback_themes(direction)
    
    async def _handle_fallback(self, state: WorkflowState, error: Exception) -> WorkflowState:
        """主题发现的降级处理"""
        self._log(state, "启用主题发现降级方案")
        
        # 使用预定义的降级主题
        fallback_themes = GracefulFallback.fallback_themes(state.input_direction)
        state.high_potential_themes = fallback_themes
        
        self._log(state, f"降级方案提供了 {len(fallback_themes)} 个基础主题")
        return state

# 向后兼容的函数
def get_theme_agent():
    """获取主题发现Agent（向后兼容）"""
    from agno.agent import Agent
    from agno.tools.duckduckgo import DuckDuckGoTools
    from agno.models.google import Gemini
    
    return Agent(
        name="theme_discovery_agent",
        model=Gemini(id="gemini-2.0-flash-exp"),  # 修复初始化方式
        tools=[DuckDuckGoTools()],
        instructions="""
        你是一个专业的投资主题发现分析师。基于用户输入的投资方向，
        发现相关的投资主题并以JSON数组格式返回。
        """,
        show_tool_calls=True,
        markdown=True
    )

@sync_retry(SEARCH_RETRY_CONFIG)
def run_theme_discovery(prompt: str):
    """向后兼容的函数接口"""
    try:
        # 尝试使用新架构
        from config.settings import get_default_config
        
        config = get_default_config()
        agent = ThemeDiscoveryAgent(config)
        
        # 创建临时状态
        from datetime import datetime
        state = WorkflowState(run_id=f"compat_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        state.input_direction = prompt
        
        import asyncio
        result_state = asyncio.run(agent.run_with_monitoring(state))
        
        # 返回兼容格式
        if result_state.high_potential_themes:
            return json.dumps(result_state.high_potential_themes, ensure_ascii=False)
        else:
            return json.dumps(GracefulFallback.fallback_themes(prompt), ensure_ascii=False)
    except Exception as e:
        print(f"⚠️ 新架构失败，使用降级方案: {e}")
        # 降级到原版实现
        try:
            agent = get_theme_agent()
            result = agent.run(prompt)
            return result
        except Exception as fallback_error:
            print(f"⚠️ 降级方案也失败，返回预设结果: {fallback_error}")
            return json.dumps(GracefulFallback.fallback_themes(prompt), ensure_ascii=False) 