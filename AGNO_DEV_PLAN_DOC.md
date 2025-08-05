我将根据PRD1.2文档设计一个基于Agno框架的开发文档。首先让我了解一下当前的项目结构和Agno框架的特点。

Ran tool
Read file: AGNO_DESIGN_DOC_PRD1.2.md
Search files...
Ran tool
现在我将基于PRD1.2文档和Agno框架的特点，设计一个详细的开发文档。

# 基于 Agno 框架的选股 Agent 开发文档

## 1. 项目概述

### 1.1 项目背景
根据PRD1.2文档，我们需要开发一个基于Agno框架的选股Agent模块，实现从宏观主题发现到微观股票标的分级输出的完整"自上而下"自动化分析流程。

### 1.2 技术栈选择
- **核心框架**: Agno (https://github.com/agno-agi/agno)
- **开发语言**: Python 3.9+
- **数据存储**: JSON文件 + 缓存系统
- **API集成**: Seeking Alpha, Yahoo Finance, 新闻API等

## 2. 系统架构设计

### 2.1 核心组件架构

```
src/
├── agno/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── macro_strategist.py      # FR-1: 宏观策略师
│   │   ├── supply_chain_analyst.py  # FR-2: 产业链分析师
│   │   ├── analysis_team/
│   │   │   ├── __init__.py
│   │   │   ├── fundamental_analyst.py
│   │   │   ├── technical_analyst.py
│   │   │   ├── sentiment_analyst.py
│   │   │   └── news_analyst.py
│   │   └── debate_team/
│   │       ├── __init__.py
│   │       ├── bull_researcher.py
│   │       ├── bear_researcher.py
│   │       └── debate_rating_agent.py
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── stock_selection_graph.py
│   │   └── workflow_states.py
│   ├── data_models/
│   │   ├── __init__.py
│   │   ├── themes.py
│   │   ├── supply_chains.py
│   │   ├── intelligence_dossiers.py
│   │   └── ratings.py
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── llm_client.py
│   │   ├── api_clients/
│   │   │   ├── __init__.py
│   │   │   ├── seeking_alpha_client.py
│   │   │   ├── yahoo_finance_client.py
│   │   │   └── news_api_client.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── cache_manager.py
│   │       └── data_validator.py
│   └── config/
│       ├── __init__.py
│       ├── settings.py
│       └── prompts.py
```

### 2.2 工作流图设计

```mermaid
graph TD
    A[开始] --> B[MacroStrategistAgent]
    B --> C[SupplyChainAnalystAgent]
    C --> D[AnalysisTeam - 并行执行]
    D --> E[FundamentalAnalystAgent]
    D --> F[TechnicalAnalystAgent]
    D --> G[SentimentAnalystAgent]
    D --> H[NewsAnalystAgent]
    E --> I[DebateTeam - 串行执行]
    F --> I
    G --> I
    H --> I
    I --> J[BullResearcherAgent]
    I --> K[BearResearcherAgent]
    J --> L[DebateRatingAgent]
    K --> L
    L --> M[结束: 输出分级列表]
```

## 3. 核心组件实现

### 3.1 状态管理 (WorkflowState)

```python
# src/agno/graph/workflow_states.py
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime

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
```

### 3.2 Agent 基类设计

```python
# src/agno/agents/base_agent.py
from abc import ABC, abstractmethod
from typing import Any, Dict
from agno import Agent
from ..graph.workflow_states import WorkflowState

class BaseStockSelectionAgent(Agent, ABC):
    """选股Agent基类"""
    
    def __init__(self, name: str, config: Dict[str, Any]):
        super().__init__(name=name)
        self.config = config
        self.llm_client = self._init_llm_client()
    
    @abstractmethod
    async def process(self, state: WorkflowState) -> WorkflowState:
        """处理状态并返回更新后的状态"""
        pass
    
    def _init_llm_client(self):
        """初始化LLM客户端"""
        # 根据配置初始化相应的LLM客户端
        pass
    
    def _log(self, state: WorkflowState, message: str):
        """记录日志"""
        state.logs.append(f"[{self.name}] {message}")
```

### 3.3 宏观策略师 Agent

```python
# src/agno/agents/macro_strategist.py
from typing import List, Dict
from .base_agent import BaseStockSelectionAgent
from ..graph.workflow_states import WorkflowState
from ..tools.api_clients.news_api_client import NewsApiClient

class MacroStrategistAgent(BaseStockSelectionAgent):
    """宏观策略师 - 发现高潜力市场主题"""
    
    def __init__(self, config: Dict):
        super().__init__("MacroStrategist", config)
        self.news_client = NewsApiClient(config)
        self.min_confidence_score = config.get("theme_discovery", {}).get("min_confidence_score", 7.0)
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """发现并验证高潜力市场主题"""
        try:
            # 1. 聚合多源数据
            news_data = await self.news_client.get_recent_news()
            social_data = await self._get_social_media_data()
            research_data = await self._get_research_reports()
            
            # 2. 构建分析Prompt
            prompt = self._build_theme_discovery_prompt(news_data, social_data, research_data)
            
            # 3. LLM分析
            themes = await self.llm_client.analyze_themes(prompt)
            
            # 4. 过滤高置信度主题
            filtered_themes = [
                theme for theme in themes 
                if theme.get("confidence_score", 0) >= self.min_confidence_score
            ]
            
            state.high_potential_themes = filtered_themes
            self._log(state, f"发现 {len(filtered_themes)} 个高潜力主题")
            
        except Exception as e:
            state.errors.append({"agent": self.name, "error": str(e)})
            self._log(state, f"处理失败: {str(e)}")
        
        return state
    
    def _build_theme_discovery_prompt(self, news_data, social_data, research_data):
        """构建主题发现Prompt"""
        return f"""
        基于以下数据源，识别具有高增长潜力的市场主题：
        
        新闻数据: {news_data}
        社交媒体: {social_data}
        研究报告: {research_data}
        
        请分析并输出以下格式的主题列表：
        [
            {{
                "theme_name": "主题名称",
                "confidence_score": 8.5,
                "summary": "主题描述",
                "key_drivers": ["驱动因素1", "驱动因素2"],
                "market_size": "市场规模估计",
                "growth_potential": "增长潜力评估"
            }}
        ]
        """
```

### 3.4 产业链分析师 Agent

```python
# src/agno/agents/supply_chain_analyst.py
from typing import List, Dict
from .base_agent import BaseStockSelectionAgent
from ..graph.workflow_states import WorkflowState

class SupplyChainAnalystAgent(BaseStockSelectionAgent):
    """产业链分析师 - 挖掘主题产业链并识别相关公司"""
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """分析主题产业链并识别相关股票"""
        try:
            theme_supply_chains = []
            all_tickers = set()
            
            for theme in state.high_potential_themes:
                # 1. 拆解产业链
                supply_chain = await self._analyze_supply_chain(theme)
                
                # 2. 识别相关公司
                companies = await self._identify_companies(supply_chain)
                
                # 3. 匹配股票代码
                tickers = await self._match_tickers(companies)
                
                theme_supply_chains.append({
                    "theme": theme["theme_name"],
                    "supply_chain": supply_chain,
                    "companies": companies,
                    "tickers": tickers
                })
                
                all_tickers.update(tickers)
            
            state.theme_supply_chains = theme_supply_chains
            state.initial_ticker_pool = list(all_tickers)
            
            self._log(state, f"识别出 {len(all_tickers)} 只相关股票")
            
        except Exception as e:
            state.errors.append({"agent": self.name, "error": str(e)})
            self._log(state, f"处理失败: {str(e)}")
        
        return state
    
    async def _analyze_supply_chain(self, theme: Dict) -> List[Dict]:
        """分析主题的产业链结构"""
        prompt = f"""
        请详细分析"{theme['theme_name']}"主题的完整产业链结构。
        
        输出格式：
        [
            {{
                "category": "产业链环节名称",
                "description": "环节描述",
                "key_technologies": ["关键技术1", "关键技术2"],
                "market_position": "市场地位评估"
            }}
        ]
        """
        
        return await self.llm_client.analyze_supply_chain(prompt)
```

### 3.5 分析团队 Agents (并行执行)

```python
# src/agno/agents/analysis_team/fundamental_analyst.py
from .base_agent import BaseStockSelectionAgent
from ..graph.workflow_states import WorkflowState
from ...tools.api_clients.seeking_alpha_client import SeekingAlphaClient

class FundamentalAnalystAgent(BaseStockSelectionAgent):
    """基本面分析师 - 分析公司基本面"""
    
    def __init__(self, config: Dict):
        super().__init__("FundamentalAnalyst", config)
        self.seeking_alpha_client = SeekingAlphaClient(config)
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """对股票池进行基本面分析"""
        try:
            for ticker in state.initial_ticker_pool:
                # 1. 获取基本面数据
                financial_data = await self.seeking_alpha_client.get_financial_data(ticker)
                
                # 2. 分析基本面
                analysis = await self._analyze_fundamentals(ticker, financial_data)
                
                # 3. 更新情报档案
                if ticker not in state.intelligence_dossiers:
                    state.intelligence_dossiers[ticker] = {}
                
                state.intelligence_dossiers[ticker]["fundamental_summary"] = analysis
                
            self._log(state, f"完成 {len(state.initial_ticker_pool)} 只股票的基本面分析")
            
        except Exception as e:
            state.errors.append({"agent": self.name, "error": str(e)})
            self._log(state, f"处理失败: {str(e)}")
        
        return state
```

### 3.6 辩论团队 Agents

```python
# src/agno/agents/debate_team/bull_researcher.py
from .base_agent import BaseStockSelectionAgent
from ..graph.workflow_states import WorkflowState

class BullResearcherAgent(BaseStockSelectionAgent):
    """看多研究员 - 提炼看多观点"""
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """从情报档案中提炼看多观点"""
        try:
            for ticker, dossier in state.intelligence_dossiers.items():
                # 构建看多分析Prompt
                prompt = self._build_bull_case_prompt(ticker, dossier)
                
                # LLM分析看多观点
                bull_case = await self.llm_client.analyze_bull_case(prompt)
                
                state.bull_cases[ticker] = bull_case
            
            self._log(state, f"完成 {len(state.intelligence_dossiers)} 只股票的看多分析")
            
        except Exception as e:
            state.errors.append({"agent": self.name, "error": str(e)})
            self._log(state, f"处理失败: {str(e)}")
        
        return state
    
    def _build_bull_case_prompt(self, ticker: str, dossier: Dict) -> str:
        """构建看多分析Prompt"""
        return f"""
        基于以下情报档案，提炼{ticker}的看多观点(Bull Case)：
        
        基本面: {dossier.get('fundamental_summary', 'N/A')}
        技术面: {dossier.get('technical_summary', 'N/A')}
        情绪面: {dossier.get('sentiment_summary', 'N/A')}
        新闻面: {dossier.get('news_summary', 'N/A')}
        
        请重点关注：
        1. 公司竞争优势
        2. 增长潜力
        3. 市场机遇
        4. 财务健康度
        5. 管理团队能力
        
        输出格式：
        {{
            "bull_case": "详细的看多观点",
            "key_advantages": ["优势1", "优势2"],
            "growth_drivers": ["增长驱动1", "增长驱动2"],
            "confidence_level": "高/中/低"
        }}
        """
```

### 3.7 辩论评级 Agent

```python
# src/agno/agents/debate_team/debate_rating_agent.py
from .base_agent import BaseStockSelectionAgent
from ..graph.workflow_states import WorkflowState

class DebateRatingAgent(BaseStockSelectionAgent):
    """辩论评级师 - 综合看多看空观点，给出最终评级"""
    
    async def process(self, state: WorkflowState) -> WorkflowState:
        """模拟辩论过程，给出最终评级和分层"""
        try:
            tiered_list = {
                "Core_Engine": [],
                "Strong_Contenders": [],
                "On_The_Radar": []
            }
            
            for ticker in state.intelligence_dossiers.keys():
                bull_case = state.bull_cases.get(ticker, "")
                bear_case = state.bear_cases.get(ticker, "")
                
                # 构建辩论Prompt
                prompt = self._build_debate_prompt(ticker, bull_case, bear_case)
                
                # LLM进行辩论评级
                rating_result = await self.llm_client.debate_and_rate(prompt)
                
                # 根据评级分配到相应层级
                tier = self._assign_tier(rating_result)
                tiered_list[tier].append({
                    "ticker": ticker,
                    "rating": rating_result["rating"],
                    "confidence": rating_result["confidence"],
                    "reason": rating_result["reason"],
                    "bull_case": bull_case,
                    "bear_case": bear_case
                })
            
            state.final_tiered_list = tiered_list
            self._log(state, f"完成评级，核心引擎: {len(tiered_list['Core_Engine'])}, 强竞争者: {len(tiered_list['Strong_Contenders'])}, 观察名单: {len(tiered_list['On_The_Radar'])}")
            
        except Exception as e:
            state.errors.append({"agent": self.name, "error": str(e)})
            self._log(state, f"处理失败: {str(e)}")
        
        return state
    
    def _build_debate_prompt(self, ticker: str, bull_case: str, bear_case: str) -> str:
        """构建辩论Prompt"""
        return f"""
        作为投资辩论的裁判，请基于以下看多和看空观点，对{ticker}进行最终评级：
        
        看多观点: {bull_case}
        看空观点: {bear_case}
        
        请综合考虑：
        1. 双方论点的说服力
        2. 风险收益比
        3. 市场环境
        4. 投资时机
        
        输出格式：
        {{
            "rating": "Strong Buy/Buy/Hold/Sell/Strong Sell",
            "confidence": 0.85,
            "reason": "评级理由",
            "risk_level": "低/中/高",
            "time_horizon": "短期/中期/长期"
        }}
        """
    
    def _assign_tier(self, rating_result: Dict) -> str:
        """根据评级结果分配层级"""
        rating = rating_result.get("rating", "Hold")
        confidence = rating_result.get("confidence", 0.5)
        
        if rating in ["Strong Buy", "Buy"] and confidence >= 0.8:
            return "Core_Engine"
        elif rating in ["Buy", "Hold"] and confidence >= 0.6:
            return "Strong_Contenders"
        else:
            return "On_The_Radar"
```

## 4. 工作流图实现

```python
# src/agno/graph/stock_selection_graph.py
from agno import Graph
from ..graph.workflow_states import WorkflowState
from ..agents.macro_strategist import MacroStrategistAgent
from ..agents.supply_chain_analyst import SupplyChainAnalystAgent
from ..agents.analysis_team.fundamental_analyst import FundamentalAnalystAgent
from ..agents.analysis_team.technical_analyst import TechnicalAnalystAgent
from ..agents.analysis_team.sentiment_analyst import SentimentAnalystAgent
from ..agents.analysis_team.news_analyst import NewsAnalystAgent
from ..agents.debate_team.bull_researcher import BullResearcherAgent
from ..agents.debate_team.bear_researcher import BearResearcherAgent
from ..agents.debate_team.debate_rating_agent import DebateRatingAgent

class StockSelectionGraph:
    """选股工作流图"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.graph = self._build_graph()
    
    def _build_graph(self) -> Graph:
        """构建工作流图"""
        # 创建Agents
        macro_strategist = MacroStrategistAgent(self.config)
        supply_chain_analyst = SupplyChainAnalystAgent(self.config)
        
        # 分析团队 (并行执行)
        fundamental_analyst = FundamentalAnalystAgent(self.config)
        technical_analyst = TechnicalAnalystAgent(self.config)
        sentiment_analyst = SentimentAnalystAgent(self.config)
        news_analyst = NewsAnalystAgent(self.config)
        
        # 辩论团队
        bull_researcher = BullResearcherAgent(self.config)
        bear_researcher = BearResearcherAgent(self.config)
        debate_rating_agent = DebateRatingAgent(self.config)
        
        # 构建图
        graph = Graph()
        
        # 添加节点
        graph.add_node("macro_strategist", macro_strategist)
        graph.add_node("supply_chain_analyst", supply_chain_analyst)
        graph.add_node("fundamental_analyst", fundamental_analyst)
        graph.add_node("technical_analyst", technical_analyst)
        graph.add_node("sentiment_analyst", sentiment_analyst)
        graph.add_node("news_analyst", news_analyst)
        graph.add_node("bull_researcher", bull_researcher)
        graph.add_node("bear_researcher", bear_researcher)
        graph.add_node("debate_rating_agent", debate_rating_agent)
        
        # 定义执行流程
        graph.add_edge("macro_strategist", "supply_chain_analyst")
        graph.add_edge("supply_chain_analyst", "fundamental_analyst")
        graph.add_edge("supply_chain_analyst", "technical_analyst")
        graph.add_edge("supply_chain_analyst", "sentiment_analyst")
        graph.add_edge("supply_chain_analyst", "news_analyst")
        
        # 分析完成后进入辩论阶段
        graph.add_edge("fundamental_analyst", "bull_researcher")
        graph.add_edge("technical_analyst", "bull_researcher")
        graph.add_edge("sentiment_analyst", "bull_researcher")
        graph.add_edge("news_analyst", "bull_researcher")
        
        graph.add_edge("fundamental_analyst", "bear_researcher")
        graph.add_edge("technical_analyst", "bear_researcher")
        graph.add_edge("sentiment_analyst", "bear_researcher")
        graph.add_edge("news_analyst", "bear_researcher")
        
        graph.add_edge("bull_researcher", "debate_rating_agent")
        graph.add_edge("bear_researcher", "debate_rating_agent")
        
        return graph
    
    async def run(self, initial_state: WorkflowState) -> WorkflowState:
        """运行选股工作流"""
        return await self.graph.run(initial_state)
```

## 5. 配置管理

```python
# src/agno/config/settings.py
from typing import Dict, Any
import os

class Config:
    """配置管理"""
    
    def __init__(self):
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        return {
            "llm": {
                "provider": os.getenv("LLM_PROVIDER", "openai"),
                "model": os.getenv("LLM_MODEL", "gpt-4"),
                "api_key": os.getenv("LLM_API_KEY"),
                "base_url": os.getenv("LLM_BASE_URL", ""),
                "temperature": 0.1,
                "max_tokens": 4000
            },
            "theme_discovery": {
                "min_confidence_score": 7.0,
                "max_themes": 10,
                "news_lookback_days": 30
            },
            "analysis": {
                "parallel_workers": 4,
                "timeout_seconds": 300,
                "retry_attempts": 3
            },
            "rating": {
                "tier_thresholds": {
                    "core_engine": 0.8,
                    "strong_contenders": 0.6
                }
            },
            "api_keys": {
                "seeking_alpha": os.getenv("SEEKING_ALPHA_API_KEY"),
                "yahoo_finance": os.getenv("YAHOO_FINANCE_API_KEY"),
                "news_api": os.getenv("NEWS_API_KEY")
            },
            "cache": {
                "enabled": True,
                "ttl_hours": 24,
                "cache_dir": "./cache"
            }
        }
```

## 6. 主程序入口

```python
# src/agno/main.py
import asyncio
import json
from datetime import datetime
from .graph.workflow_states import WorkflowState
from .graph.stock_selection_graph import StockSelectionGraph
from .config.settings import Config

async def main():
    """主程序入口"""
    # 1. 加载配置
    config = Config().config
    
    # 2. 初始化工作流状态
    initial_state = WorkflowState(
        run_id=f"stock_selection_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    
    # 3. 构建工作流图
    graph = StockSelectionGraph(config)
    
    # 4. 运行工作流
    print("开始执行选股工作流...")
    final_state = await graph.run(initial_state)
    
    # 5. 输出结果
    output_file = f"outputs/stock_selection_{final_state.run_id}.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "run_id": final_state.run_id,
            "start_time": final_state.start_time.isoformat(),
            "high_potential_themes": final_state.high_potential_themes,
            "theme_supply_chains": final_state.theme_supply_chains,
            "final_tiered_list": final_state.final_tiered_list,
            "errors": final_state.errors,
            "logs": final_state.logs
        }, f, ensure_ascii=False, indent=2)
    
    print(f"工作流执行完成，结果保存到: {output_file}")
    
    # 6. 打印摘要
    if final_state.final_tiered_list:
        print("\n=== 选股结果摘要 ===")
        print(f"核心引擎: {len(final_state.final_tiered_list['Core_Engine'])} 只")
        print(f"强竞争者: {len(final_state.final_tiered_list['Strong_Contenders'])} 只")
        print(f"观察名单: {len(final_state.final_tiered_list['On_The_Radar'])} 只")

if __name__ == "__main__":
    asyncio.run(main())
```

## 7. 部署和运行

### 7.1 环境配置

```bash
# 安装依赖
pip install agno openai yfinance requests asyncio

# 设置环境变量
export LLM_PROVIDER=openai
export LLM_MODEL=gpt-4
export LLM_API_KEY=your_openai_api_key
export SEEKING_ALPHA_API_KEY=your_seeking_alpha_key
export NEWS_API_KEY=your_news_api_key
```

### 7.2 运行命令

```bash
# 运行选股工作流
python -m src.agno.main

# 或者使用配置文件运行
python -m src.agno.main --config config/production.json
```

## 8. 测试策略

### 8.1 单元测试

```python
# tests/test_macro_strategist.py
import pytest
from src.agno.agents.macro_strategist import MacroStrategistAgent
from src.agno.graph.workflow_states import WorkflowState

@pytest.mark.asyncio
async def test_macro_strategist_agent():
    """测试宏观策略师Agent"""
    config = {"theme_discovery": {"min_confidence_score": 7.0}}
    agent = MacroStrategistAgent(config)
    
    initial_state = WorkflowState(run_id="test")
    final_state = await agent.process(initial_state)
    
    assert len(final_state.high_potential_themes) > 0
    assert all(theme["confidence_score"] >= 7.0 for theme in final_state.high_potential_themes)
```

### 8.2 集成测试

```python
# tests/test_full_workflow.py
import pytest
from src.agno.graph.stock_selection_graph import StockSelectionGraph
from src.agno.graph.workflow_states import WorkflowState

@pytest.mark.asyncio
async def test_full_workflow():
    """测试完整工作流"""
    config = Config().config
    graph = StockSelectionGraph(config)
    
    initial_state = WorkflowState(run_id="integration_test")
    final_state = await graph.run(initial_state)
    
    # 验证工作流完整性
    assert final_state.high_potential_themes is not None
    assert final_state.theme_supply_chains is not None
    assert final_state.final_tiered_list is not None
    assert len(final_state.errors) == 0
```

## 9. 监控和日志

### 9.1 日志配置

```python
# src/agno/utils/logger.py
import logging
from datetime import datetime

def setup_logger():
    """设置日志系统"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'logs/stock_selection_{datetime.now().strftime("%Y%m%d")}.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)
```

### 9.2 性能监控

```python
# src/agno/utils/monitor.py
import time
from functools import wraps

def monitor_performance(func):
    """性能监控装饰器"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        
        print(f"{func.__name__} 执行时间: {end_time - start_time:.2f}秒")
        return result
    return wrapper
```

## 10. 扩展计划

### 10.1 V1.1 功能扩展
- 增加更多数据源 (专利数据库、招聘数据)
- 实现实时数据更新
- 添加回测功能

### 10.2 V1.2 界面优化
- 开发Web管理界面
- 添加可视化图表
- 实现实时监控面板

### 10.3 V2.0 智能化升级
- 引入机器学习模型
- 实现自动参数调优
- 构建反馈学习闭环

这个开发文档基于Agno框架设计了完整的选股Agent系统，实现了PRD1.2中定义的所有功能需求，包括宏观主题发现、产业链分析、多维度评估和辩论评级等核心模块。系统采用模块化设计，具有良好的可扩展性和可维护性。