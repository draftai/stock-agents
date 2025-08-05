from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools

def create_theme_discovery_agent():
    return Agent(
        name="Web Agent",
        role="负责搜索最新的科技主题",
        model=Gemini(id="gemini-2.5-pro"),
        tools=[DuckDuckGoTools()],
        instructions="只返回与投资相关的主题，附带来源。",
        markdown=True,
    )
