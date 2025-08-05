# src/ai_analyzer.py

import os
import pandas as pd
import yfinance as yf
import pandas_ta as ta
import google.generativeai as genai
from config import settings
import json
import re
from datetime import datetime

# 定义一个从中文字符串到雅虎财经股票代码的映射字典
# 主要用于处理在不同市场上市的股票，特别是港股，其代码格式为 "XXXX.HK"
HK_TICKER_MAP = {
    "理想汽车-W": "2015.HK",
    "腾讯控股": "0700.HK",
    "阿里巴巴": "9988.HK",
    "美团-W": "3690.HK",
    "小米集团-W": "1810.HK",
}

class GeminiLLMClient:
    """一个用于调用 Google Gemini 大语言模型的简单客户端。"""
    def __init__(self, api_key: str, model_name: str):
        """
        初始化 Gemini LLM 客户端。

        Args:
            api_key (str): 用于访问 Google AI API 的密钥。
            model_name (str): 要使用的具体模型名称 (例如 'gemini-1.5-flash')。
        """
        self.api_key = api_key
        self.model_name = model_name
        if not self.api_key:
            raise ValueError("LLM API key is not set. Please set the GEMINI_API_KEY environment variable.")
        # 配置 Google AI SDK
        genai.configure(api_key=self.api_key)
        # 初始化生成模型
        self.model = genai.GenerativeModel(self.model_name)
        print(f"GeminiLLMClient initialized with model: {self.model_name}")

    def generate(self, prompt: str) -> str:
        """
        使用 Gemini 模型根据给定的提示生成内容。

        Args:
            prompt (str): 发送给模型的文本提示。

        Returns:
            str: 模型生成的文本内容。如果发生错误，则返回一个包含错误信息的 JSON 字符串。
        """
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error during Gemini API call: {e}")
            return '{"error": "Failed to get response from LLM."}'

class AIAnalyzer:
    """
    AI 交易分析器的核心引擎，用于对单笔交易进行深入分析。
    """
    def __init__(self):
        """
        初始化 AIAnalyzer，包括设置 LLM 客户端。
        """
        try:
            self.llm_client = GeminiLLMClient(
                api_key=settings.LLM_API_KEY,
                model_name=settings.LLM_MODEL_NAME
            )
        except ValueError as e:
            print(f"Error initializing AIAnalyzer: {e}")
            self.llm_client = None
        
        print("AIAnalyzer initialized.")

    def _get_underlying_ticker(self, trade: dict) -> str:
        """
        从交易记录中获取标的股票的雅虎财经代码。
        该方法能处理普通股票和期权两种情况。

        Args:
            trade (dict): 包含单笔交易信息的字典。

        Returns:
            str: 适用于 yfinance 的股票代码。如果无法确定，则返回 None。
        """
        instrument_type = trade.get('instrument_type', 'STOCK')
        stock_name = trade.get('stock_name', '')

        # 如果是期权，则从期权代码中提取正股代码
        if instrument_type == 'OPTION':
            # 例如, 从 "NVDA 251219C00150000" 中提取 "NVDA"
            match = re.match(r"([A-Z]+)", stock_name)
            if match:
                return match.group(1)
            return None
        
        # 如果是股票，则使用映射表（主要针对港股）或直接使用名称
        return HK_TICKER_MAP.get(stock_name, stock_name)

    def _analyze_behavioral_patterns(self, trade: dict, all_trades: list) -> str:
        """
        结合用户的历史交易记录，分析本次交易的行为模式。
        例如：是否过早��盈，是否过晚止损等。

        Args:
            trade (dict): 当前待分析的交易。
            all_trades (list): 包含所有历史交易的列表。

        Returns:
            str: 关于行为模式的文本分析。
        """
        print("Analyzing behavioral patterns...")
        if not all_trades:
            return "没有足够的历史数据进行行为分析。"

        df = pd.DataFrame(all_trades)
        # 确保 holding_days 是数值类型，便于计算
        df['holding_days'] = pd.to_numeric(df['holding_days'], errors='coerce')
        df = df.dropna(subset=['holding_days'])

        if df.empty:
            return "没有有效的历史交易数据进行分析。"

        # 计算平均持仓日
        avg_holding_days = df['holding_days'].mean()
        # 分别计算盈利和亏损交易的平均持仓日
        winning_trades = df[df['pnl'] > 0]
        losing_trades = df[df['pnl'] <= 0]
        
        avg_win_holding_days = winning_trades['holding_days'].mean() if not winning_trades.empty else avg_holding_days
        avg_loss_holding_days = losing_trades['holding_days'].mean() if not losing_trades.empty else avg_holding_days

        current_holding_days = trade['holding_days']
        is_win = trade['pnl'] > 0
        
        analysis_parts = []

        # 将当前交易与历史平均水平进行比较
        if is_win:
            if current_holding_days < avg_win_holding_days:
                analysis_parts.append(f"这笔盈利交易持仓 {current_holding_days} 天，短于您平均 {avg_win_holding_days:.1f} 天的盈利持仓周期，这表明您可能倾向于快速止盈。")
            else:
                analysis_parts.append(f"这笔盈利交易持仓 {current_holding_days} 天，长于您平均 {avg_win_holding_days:.1f} 天的盈利持仓周期，这表明您成功地让利润增长。")
        else:
            if current_holding_days > avg_loss_holding_days:
                analysis_parts.append(f"这笔亏损交易持仓 {current_holding_days} 天，长于您平均 {avg_loss_holding_days:.1f} 天的亏损持仓周期，这可能表明您在止损时有所犹豫。")
            else:
                analysis_parts.append(f"这笔亏损交易持仓 {current_holding_days} 天，短于您平均 {avg_loss_holding_days:.1f} 天的亏损持仓周期，这表明您在这笔交易上能够相对快速地止损。")

        # 检查是否存在“处置效应”（持有亏损股过久，过早卖出盈利股）
        if avg_loss_holding_days > avg_win_holding_days:
            analysis_parts.append("总体来看，您倾向于持有亏损交易比持有盈利交易更久，这是一种常见的“处置效应”行为模式。")

        return " ".join(analysis_parts) if analysis_parts else "未检测到此次交易有特殊的行为模式。"

    def _analyze_fundamental_facts(self, ticker_str: str) -> str:
        """
        获取标的股票在交易期间的关键基本面事件（新闻）。

        Args:
            ticker_str (str): 标的股票的雅虎财经代码。

        Returns:
            str: 关于基本面新闻的文本摘要。
        """
        print("Analyzing fundamental facts...")
        if not ticker_str:
            return "无法确定用于基本面分析的标的股票。"
        try:
            ticker = yf.Ticker(ticker_str)
            news = ticker.news
            
            if not news:
                return f"未能找到 {ticker_str} 的相关新闻。"

            # 安全地获取新闻标题，避免因缺少 'title' 键而报错
            headlines = [f"- {item.get('title', '无标题')}" for item in news[:5]]
            return "交易期间的关键新闻头条:\n" + "\n".join(headlines)

        except Exception as e:
            print(f"为 {ticker_str} 获取基本面数据时出错: {e}")
            return f"无法为 {ticker_str} 检索基本面新闻数据。"

    def _analyze_technical_signals(self, ticker_str: str, trade: dict) -> str:
        """
        在买入/卖出点附近识别关键技术指标。

        Args:
            ticker_str (str): 标的股票的雅虎财经代码。
            trade (dict): 当前待分析的交易。

        Returns:
            str: 关于技术信号的文本分析。
        """
        print("Analyzing technical signals...")
        if not ticker_str:
            return "无法确定用于技术分析的标的股票。"
        try:
            # 定义获取历史数据的时间范围
            start_date = pd.to_datetime(trade['open_date']) - pd.Timedelta(days=90)
            end_date = pd.to_datetime(trade['close_date']) + pd.Timedelta(days=10)
            
            hist_data = yf.download(ticker_str, start=start_date, end=end_date, progress=False, auto_adjust=True)
            
            if hist_data.empty:
                print(f"在日期范围 {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')} 内未能找到股票 '{ticker_str}' 的历史数据。")
                return "无法检索用于技术分析的历史价格数据。"

            # 重置索引以处理 yfinance 可能返回的多级索引 (MultiIndex)
            hist_data = hist_data.reset_index()
            # 将 'Date' 列转换为统一的字符串格式以便于查找
            hist_data['DateStr'] = pd.to_datetime(hist_data['Date']).dt.strftime('%Y-%m-%d')

            # 使用 pandas_ta 计算 RSI 和 MACD 指标
            hist_data.ta.rsi(append=True)
            hist_data.ta.macd(append=True)
            
            open_date_str = pd.to_datetime(trade['open_date']).strftime('%Y-%m-%d')
            close_date_str = pd.to_datetime(trade['close_date']).strftime('%Y-%m-%d')
            
            # 安全地获取开仓日和关仓日的数据
            open_day_data = hist_data[hist_data['DateStr'] == open_date_str].iloc[0] if not hist_data[hist_data['DateStr'] == open_date_str].empty else None
            close_day_data = hist_data[hist_data['DateStr'] == close_date_str].iloc[0] if not hist_data[hist_data['DateStr'] == close_date_str].empty else None

            analysis_parts = []
            if open_day_data is not None:
                rsi_open = open_day_data.get('RSI_14')
                if pd.notna(rsi_open):
                    if rsi_open > 70:
                        analysis_parts.append(f"在买入日，标的股票的RSI为 {rsi_open:.1f}，显示超买状态。")
                    elif rsi_open < 30:
                        analysis_parts.append(f"在买入日，标的股票的RSI为 {rsi_open:.1f}，显示超卖状态。")
                
                macd_line = open_day_data.get('MACD_12_26_9')
                signal_line = open_day_data.get('MACDs_12_26_9')
                if pd.notna(macd_line) and pd.notna(signal_line) and macd_line > signal_line:
                    analysis_parts.append("在买入日，标的股票的MACD线在信号线上方，这是一个看涨信号。")

            if close_day_data is not None:
                rsi_close = close_day_data.get('RSI_14')
                if pd.notna(rsi_close) and rsi_close > 70:
                    analysis_parts.append(f"在卖出日，标的股票的RSI为 {rsi_close:.1f}，处于超买区域。")
            
            if not analysis_parts:
                return "在交易日期附近未检测到明显的技术信号。"

            return " ".join(analysis_parts)

        except Exception as e:
            print(f"在为 {ticker_str} 进行技术分析时出错: {e}")
            return f"无法为 {ticker_str} 执行技术分析。"

    def _generate_report_with_llm(self, trade_info: str, analysis_results: dict) -> str:
        """
        使用大语言模型将各项分析结果整合成一份易于理解的报告。

        Args:
            trade_info (str): 格式化后的交易基本信息。
            analysis_results (dict): 包含行为、基本面和技术分析结果的字典。

        Returns:
            str: 由 LLM 生成的 JSON 格式的报告字符串。
        """
        print("Generating final report with LLM...")
        
        prompt = f"""
        你是一位专业的投资分析AI。你的任务是为一位个人投资者创建一份简洁、客观的交易复盘报告。

        **交易详情:**
        {trade_info}

        **来自你团队的分析:**
        - 行为分析: {analysis_results['behavioral']}
        - 基本面分析: {analysis_results['fundamental']}
        - 技术面分析: {analysis_results['technical']}

        **你的任务:**
        基于以上所有信息，生成一个结构化的 JSON 报告，包含两个键：
        1. "one_sentence_summary": 用一句话有力地总结这笔交易成功或失败最可能的原因。
        2. "detailed_analysis": 一个包含各个分析维度简要发现的列表。
        
        请在你的回复中只提供原始的 JSON 对象。
        """
        
        return self.llm_client.generate(prompt)

    def analyze_trade(self, trade_to_analyze: dict, all_completed_trades: list) -> dict:
        """
        对单笔交易执行完整的 AI 分析的主方法。

        Args:
            trade_to_analyze (dict): 需要分析的具体交易。
            all_completed_trades (list): 用于行为分析的所有历史交易列表。

        Returns:
            dict: 包含结构化 AI 分析报告的字典。
        """
        print(f"\n--- 开始为交易进行AI分析: {trade_to_analyze['description']} ---")
        
        # 1. 获取标的资产的股票代码
        underlying_ticker = self._get_underlying_ticker(trade_to_analyze)
        
        # 2. 从各个维度收集分析结果
        behavioral_result = self._analyze_behavioral_patterns(trade_to_analyze, all_completed_trades)
        fundamental_result = self._analyze_fundamental_facts(underlying_ticker)
        technical_result = self._analyze_technical_signals(underlying_ticker, trade_to_analyze)
        
        analysis_results = {
            "behavioral": behavioral_result,
            "fundamental": fundamental_result,
            "technical": technical_result,
        }
        
        # 3. 格式化交易基本信息以供 LLM 使用
        trade_info = (
            f"- 交易工具: {trade_to_analyze['description']}\n"
            f"- 类型: {trade_to_analyze.get('instrument_type', 'STOCK')}\n"
            f"- 盈亏: ${trade_to_analyze['pnl']:.2f} ({trade_to_analyze['pnl_percent']})\n"
            f"- 持仓天数: {trade_to_analyze['holding_days']} 天"
        )
        
        # 4. 生成最终报告
        report = self._generate_report_with_llm(trade_info, analysis_results)
        
        # 5. 解析 LLM 的响应
        try:
            # 清理响应字符串，确保它是有效的 JSON
            clean_report = report.strip().replace('```json', '').replace('```', '')
            return json.loads(clean_report)
        except json.JSONDecodeError:
            print("错误: LLM 的响应不是有效的 JSON 格式。")
            return {"error": "解析AI响应失败。", "raw_response": report}

if __name__ == '__main__':
    # 这是一个如何使用 AIAnalyzer 的演示。
    
    # 用于测试的股票交易模拟数据
    sample_stock_trade = {
        'code': 'HK.2015', 'stock_name': '理想汽车-W', 'instrument_type': 'STOCK',
        'description': '理想汽车-W', 'pnl': 17600.00, 'pnl_percent': '24.14%', 
        'holding_days': 50, 'open_date': '2024-05-01', 'close_date': '2024-06-20'
    }
    
    # 用于测试的期权交易模拟数据
    sample_option_trade = {
        'code': 'NVDA 251219C00150000', 'stock_name': 'NVDA', 'instrument_type': 'OPTION',
        'description': 'NVDA 251219C00150000 Call Option', 'pnl': 810.00, 'pnl_percent': '67.50%', 
        'holding_days': 14, 'open_date': '2024-06-01', 'close_date': '2024-06-15'
    }
    
    # 模拟的历史交易记录
    all_trades_history = [sample_stock_trade, sample_option_trade]
    
    analyzer = AIAnalyzer()

    print("\n\n--- 分析股票交易 ---")
    final_report_stock = analyzer.analyze_trade(sample_stock_trade, all_trades_history)
    print("\n--- 最终AI报告 (股票) ---")
    print(json.dumps(final_report_stock, indent=4, ensure_ascii=False))
    print("----------------------------")

    print("\n\n--- 分析期权交易 ---")
    final_report_option = analyzer.analyze_trade(sample_option_trade, all_trades_history)
    print("\n--- 最终AI报告 (期权) ---")
    print(json.dumps(final_report_option, indent=4, ensure_ascii=False))
    print("-----------------------------")