from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.yfinance import YFinanceTools

def create_finance_agent():
    return Agent(
        name="Finance Agent",
        role="负责获取公司财务数据",
        model=Gemini(id="gemini-2.5-pro"),
        tools=[YFinanceTools(stock_price=True, analyst_recommendations=True, company_info=True)],
        instructions="用表格展示数据。",
        markdown=True,
    )
