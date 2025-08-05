"""
增强的AI交易分析器
集成智能代码映射、缓存机制和多维度分析
"""

import os
import pandas as pd
import yfinance as yf
import pandas_ta as ta
import google.generativeai as genai
from config import settings
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import hashlib
import pickle

from src.ticker_mapper import ticker_mapper
from src.data_models import Trade

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CacheManager:
    """缓存管理器"""
    
    def __init__(self, cache_dir: str = 'data/cache'):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def _get_cache_key(self, data: str) -> str:
        """生成缓存键"""
        return hashlib.md5(data.encode()).hexdigest()
    
    def get(self, key: str, expire_hours: int = 24) -> Optional[Any]:
        """获取缓存数据"""
        cache_file = os.path.join(self.cache_dir, f"{key}.pkl")
        
        if not os.path.exists(cache_file):
            return None
        
        try:
            file_time = os.path.getmtime(cache_file)
            current_time = datetime.now().timestamp()
            
            if (current_time - file_time) > (expire_hours * 3600):
                os.remove(cache_file)
                return None
            
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
                
        except Exception as e:
            logger.error(f"读取缓存失败: {e}")
            return None
    
    def set(self, key: str, data: Any):
        """设置缓存数据"""
        cache_file = os.path.join(self.cache_dir, f"{key}.pkl")
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            logger.error(f"写入缓存失败: {e}")

class EnhancedGeminiLLMClient:
    """增强的Gemini LLM客户端"""
    
    def __init__(self, api_key: str, model_name: str):
        self.api_key = api_key
        self.model_name = model_name
        self.cache = CacheManager()
        
        if not self.api_key:
            raise ValueError("LLM API key is not set. Please set the GEMINI_API_KEY environment variable.")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)
        logger.info(f"EnhancedGeminiLLMClient initialized with model: {self.model_name}")

    def generate(self, prompt: str, use_cache: bool = True) -> str:
        """生成内容，支持缓存"""
        cache_key = hashlib.md5(prompt.encode()).hexdigest()
        
        if use_cache:
            cached_result = self.cache.get(cache_key, expire_hours=168)
            if cached_result:
                logger.info("使用缓存的LLM结果")
                return cached_result
        
        try:
            response = self.model.generate_content(prompt)
            result = response.text
            
            if use_cache:
                self.cache.set(cache_key, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Gemini API调用失败: {e}")
            return '{"error": "Failed to get response from LLM."}'

class EnhancedAIAnalyzer:
    """增强的AI交易分析器"""
    
    def __init__(self):
        """初始化增强分析器"""
        try:
            provider = settings.LLM_PROVIDER.lower()
            if provider == 'gemini':
                api_key = settings.GEMINI_API_KEY
                model_name = settings.GEMINI_MODEL
            elif provider == 'openai':
                api_key = settings.OPENAI_API_KEY
                model_name = settings.OPENAI_MODEL
            else:
                raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")

            self.llm_client = EnhancedGeminiLLMClient(
                api_key=api_key,
                model_name=model_name
            )
        except (ValueError, AttributeError) as e:
            logger.error(f"初始化AI分析器失败: {e}")
            self.llm_client = None
        
        self.cache = CacheManager()
        self.ticker_mapper = ticker_mapper
        logger.info("EnhancedAIAnalyzer initialized.")

    def _get_underlying_ticker(self, trade: Trade) -> Optional[str]:
        """获取标的资产的Yahoo Finance代码"""
        return self.ticker_mapper.get_yahoo_ticker(
            trade.code,
            trade.stock_name,
            trade.instrument_type
        )

    def _analyze_behavioral_patterns(self, trade: Trade, all_trades: List[Trade]) -> str:
        """增强的行为模式分析"""
        logger.info("执行增强行为模式分析...")
        
        if not all_trades:
            return "没有足够的历史数据进行行为分析。"

        df = pd.DataFrame([t.to_dict() for t in all_trades])
        df['holding_days'] = pd.to_numeric(df['holding_days'], errors='coerce')
        df['pnl'] = pd.to_numeric(df['pnl'], errors='coerce')
        df = df.dropna(subset=['holding_days', 'pnl'])

        if df.empty:
            return "没有有效的历史交易数据进行分析。"

        analysis_parts = []
        
        avg_holding_days = df['holding_days'].mean()
        winning_trades = df[df['pnl'] > 0]
        losing_trades = df[df['pnl'] <= 0]
        
        avg_win_holding_days = winning_trades['holding_days'].mean() if not winning_trades.empty else avg_holding_days
        avg_loss_holding_days = losing_trades['holding_days'].mean() if not losing_trades.empty else avg_holding_days

        current_holding_days = trade.holding_days
        is_win = trade.pnl > 0
        
        if is_win:
            if current_holding_days < avg_win_holding_days:
                analysis_parts.append(f"这笔盈利交易持仓 {current_holding_days} 天，短于您平均 {avg_win_holding_days:.1f} 天的盈利持仓周期，表明您可能倾向于快速止盈。")
            else:
                analysis_parts.append(f"这笔盈利交易持仓 {current_holding_days} 天，长于您平均 {avg_win_holding_days:.1f} 天的盈利持仓周期，表明您成功地让利润增长。")
        else:
            if current_holding_days > avg_loss_holding_days:
                analysis_parts.append(f"这笔亏损交易持仓 {current_holding_days} 天，长于您平均 {avg_loss_holding_days:.1f} 天的亏损持仓周期，可能表明您在止损时有所犹豫。")
            else:
                analysis_parts.append(f"这笔亏损交易持仓 {current_holding_days} 天，短于您平均 {avg_loss_holding_days:.1f} 天的亏损持仓周期，表明您在这笔交易上能够相对快速地止损。")

        return " ".join(analysis_parts) if analysis_parts else "未检测到特殊的行为模式。"

    def _analyze_fundamental_facts(self, ticker_str: str, trade: Trade) -> str:
        """增强的基本面分析"""
        logger.info(f"执行基本面分析: {ticker_str}")
        
        if not ticker_str:
            return "无法确定用于基本面分析的标的股票。"

        cache_key = f"fundamental_{ticker_str}_{trade.open_date}_{trade.close_date}"
        cached_result = self.cache.get(cache_key, expire_hours=168)
        if cached_result:
            logger.info("使用缓存的基本面分析结果")
            return cached_result

        try:
            ticker = yf.Ticker(ticker_str)
            info = ticker.info
            
            analysis_parts = []
            if info:
                pe_ratio = info.get('trailingPE')
                if pe_ratio:
                    analysis_parts.append(f"当前市盈率: {pe_ratio:.2f}")
                
                market_cap = info.get('marketCap')
                if market_cap:
                    analysis_parts.append(f"市值: {market_cap / 1e9:.1f}B")
            
            result = "\n".join(analysis_parts) if analysis_parts else f"未能获取 {ticker_str} 的详细基本面信息。"
            self.cache.set(cache_key, result)
            return result

        except Exception as e:
            logger.error(f"基本面分析失败: {e}")
            return f"无法为 {ticker_str} 执行基本面分析。"

    def _analyze_technical_signals(self, ticker_str: str, trade: Trade) -> str:
        """增强的技术面分析"""
        logger.info(f"执行技术分析: {ticker_str}")
        
        if not ticker_str:
            return "无法确定用于技术分析的标的股票。"

        cache_key = f"technical_{ticker_str}_{trade.open_date}_{trade.close_date}"
        cached_result = self.cache.get(cache_key, expire_hours=24)
        if cached_result:
            logger.info("使用缓存的技术分析结果")
            return cached_result

        try:
            start_date = pd.to_datetime(trade.open_date) - timedelta(days=120)
            end_date = pd.to_datetime(trade.close_date) + timedelta(days=10)
            
            hist_data = yf.download(ticker_str, start=start_date, end=end_date, progress=False, auto_adjust=True)
            
            if hist_data.empty:
                return "无法获取技术分析所需的历史数据。"

            # **关键修复：立即重置索引**
            hist_data.reset_index(inplace=True)

            hist_data.ta.rsi(length=14, append=True)
            hist_data.ta.macd(fast=12, slow=26, signal=9, append=True)
            
            hist_data['DateStr'] = pd.to_datetime(hist_data['Date']).dt.strftime('%Y-%m-%d')

            open_date_str = pd.to_datetime(trade.open_date).strftime('%Y-%m-%d')
            
            analysis_parts = []
            
            open_day_data = hist_data[hist_data['DateStr'] == open_date_str]
            if not open_day_data.empty:
                open_data = open_day_data.iloc[0]
                
                rsi_14 = open_data.get('RSI_14')
                if pd.notna(rsi_14):
                    if rsi_14 > 70:
                        analysis_parts.append(f"开仓时RSI为 {rsi_14:.1f} (超买)")
                    elif rsi_14 < 30:
                        analysis_parts.append(f"开仓时RSI为 {rsi_14:.1f} (超卖)")
                
                macd_line = open_data.get('MACD_12_26_9')
                signal_line = open_data.get('MACDs_12_26_9')
                if pd.notna(macd_line) and pd.notna(signal_line):
                    if macd_line > signal_line:
                        analysis_parts.append("MACD金叉")
                    else:
                        analysis_parts.append("MACD死叉")

            result = ", ".join(analysis_parts) if analysis_parts else "未检测到明显的技术信号。"
            self.cache.set(cache_key, result)
            return result

        except Exception as e:
            logger.error(f"技术分析失败: {e}")
            return f"无法为 {ticker_str} 执行技术分析。"

    def _generate_report_with_llm(self, trade_info: str, analysis_results: Dict[str, str]) -> str:
        """使用LLM生成综合报告"""
        logger.info("生成AI综合报告...")
        
        if not self.llm_client:
            return '{"error": "LLM客户端未初始化"}'
        
        prompt = f"""
        您是一位专业的投资分析师，请基于以下信息为投资者撰写一份客观、专业的交易复盘报告。

        **交易基本信息:**
        {trade_info}

        **多维度分析结果:**
        - 行为模式分析: {analysis_results['behavioral']}
        - 基本面分析: {analysis_results['fundamental']}
        - 技术面分析: {analysis_results['technical']}

        **要求:**
        1. 请生成一个JSON格式的报\u001a告，包含以下两个字段：
           - "one_sentence_summary": 用一句话总结这笔交易的核心问题或亮点
           - "detailed_analysis": 一个包含要点的数组，每个要点都是一个字符串。

        2. 只返回JSON格式的结果，不要包含其他文字。
        """
        
        return self.llm_client.generate(prompt, use_cache=True)

    def analyze_trade(self, trade: Trade, all_trades: List[Trade]) -> Dict[str, Any]:
        """
        执行完整的交易分析
        """
        logger.info(f"开始分析交易: {trade.description}")
        
        underlying_ticker = self._get_underlying_ticker(trade)
        
        if not underlying_ticker:
            logger.warning(f"无法获取 {trade.code} 的Yahoo Finance代码")
            return {"error": f"无法识别股票代码: {trade.code}"}
        
        logger.info(f"使用Yahoo Finance代码: {underlying_ticker}")
        
        try:
            analysis_results = {
                "behavioral": self._analyze_behavioral_patterns(trade, all_trades),
                "fundamental": self._analyze_fundamental_facts(underlying_ticker, trade),
                "technical": self._analyze_technical_signals(underlying_ticker, trade),
            }
            
            trade_info = f"交易标的: {trade.description}, 盈亏: ${trade.pnl:.2f} ({trade.pnl_percent}), 持仓期: {trade.holding_days} 天"
            
            if self.llm_client:
                llm_report = self._generate_report_with_llm(trade_info, analysis_results)
                try:
                    parsed_report = json.loads(llm_report.strip().replace('```json', '').replace('```', ''))
                    return {"success": True, "ai_report": parsed_report}
                except json.JSONDecodeError as e:
                    logger.error(f"解析LLM响应失败: {e}")
                    return {"success": False, "error": "AI报告生成失败"}
            else:
                return {"success": False, "error": "LLM客户端未初始化"}
                
        except Exception as e:
            logger.error(f"分析过程中发生错误: {e}")
            return {"success": False, "error": str(e)}