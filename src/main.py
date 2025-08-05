from agno.agent import Agent
from agno.models.google import Gemini
from agents.theme_discovery_agent import create_theme_discovery_agent
from agents.finance_agent import create_finance_agent

if __name__ == "__main__":
    web_agent = create_theme_discovery_agent()
    finance_agent = create_finance_agent()
    agent_team = Agent(
        team=[web_agent, finance_agent],
        model=Gemini(id="gemini-2.5-pro"),
        instructions=[
            "只返回与投资相关的主题，附带来源。",
            "用表格展示数据。"
        ],
        markdown=True,
    )
    agent_team.print_response(
        "请帮我发现2025年最有潜力的AI投资主题，并分析相关龙头公司的财务表现。",
        stream=True
    )

