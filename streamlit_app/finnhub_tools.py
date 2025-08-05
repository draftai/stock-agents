import os
import finnhub
import datetime

class FinnhubClient:
    def __init__(self):
        api_key = os.getenv("FINNHUB_API_KEY")
        if not api_key:
            raise ValueError("请先设置环境变量 FINNHUB_API_KEY")
        self.client = finnhub.Client(api_key=api_key)

    def get_company_news(self, symbol, days=7):
        today = datetime.date.today()
        start = today - datetime.timedelta(days=days)
        news = self.client.company_news(symbol, _from=start.isoformat(), to=today.isoformat())
        news_list = []
        for n in news[:5]:
            news_list.append({
                "title": n.get("headline"),
                "summary": n.get("summary"),
                "published_at": n.get("datetime"),
                "source": n.get("source"),
                "url": n.get("url")
            })
        return news_list

    def get_quote(self, symbol):
        return self.client.quote(symbol)

    def get_basic_financials(self, symbol):
        return self.client.company_basic_financials(symbol, 'all') 