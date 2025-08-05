import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.agents.theme_discovery_agent import create_theme_discovery_agent
import json
import re
import streamlit as st

def get_global_market_selection():
    """获取全局市场选择，如果没有设置则返回默认值"""
    if hasattr(st.session_state, 'global_market_selection'):
        return st.session_state.global_market_selection
    return "全球市场"  # 默认值

def run_theme_discovery(prompt: str):
    """运行主题发现，自动应用当前的市场选择"""
    try:
        # 获取当前的市场选择
        market_selection = get_global_market_selection()
        
        # 如果有市场选择且不是全球市场，则使用市场筛选版本
        if market_selection and market_selection != "全球市场":
            return run_theme_discovery_with_market_filter(prompt, market_selection)
        else:
            # 使用原版函数
            agent = create_theme_discovery_agent()
            return agent.run(prompt)
    except Exception as e:
        print(f"⚠️ 主题发现失败，使用降级方案: {e}")
        # 降级到原版
        agent = create_theme_discovery_agent()
        return agent.run(prompt)

def run_theme_discovery_with_market_filter(prompt: str, market_filter: str):
    """支持市场筛选的主题发现"""
    try:
        # 尝试使用新架构
        from agents.theme_agent import run_theme_discovery
        
        # 构建包含市场筛选信息的prompt
        market_specific_prompt = f"""
        {prompt}
        
        市场重点：{market_filter}
        请在分析时特别关注{market_filter}的相关投资机会和上市公司。
        
        股票代码格式要求：
        - 如果选择"美股"：重点提供美股代码(如AAPL、GOOGL)
        - 如果选择"港股"：重点提供港股代码(如0700.HK、0941.HK)  
        - 如果选择"A股"：重点提供A股代码(如000001.SZ、600519.SH)
        - 如果选择"全球市场"：提供各市场的代表性股票代码
        """
        
        result = run_theme_discovery(market_specific_prompt)
        
        # 后处理：根据市场筛选过滤股票代码
        if isinstance(result, str):
            try:
                themes_data = json.loads(result)
                if isinstance(themes_data, list):
                    filtered_themes = filter_themes_by_market(themes_data, market_filter)
                    return json.dumps(filtered_themes, ensure_ascii=False)
            except:
                pass
        
        return result
        
    except Exception as e:
        print(f"⚠️ 市场筛选主题发现失败: {e}")
        # 降级到原版
        return run_theme_discovery(prompt)

def filter_themes_by_market(themes: list, market_filter: str) -> list:
    """根据市场筛选过滤主题中的股票代码"""
    if market_filter == "全球市场":
        return themes  # 不过滤
    
    def is_valid_ticker_for_market(ticker: str, market: str) -> bool:
        ticker = ticker.upper().strip()
        
        if market == "美股":
            # 美股：纯字母代码，不含数字开头
            return ticker.isalpha() and not ticker.endswith('.HK') and not ticker.endswith('.SH') and not ticker.endswith('.SZ')
        elif market == "港股":
            # 港股：数字.HK格式
            return '.HK' in ticker or (ticker.isdigit() and len(ticker) == 4)
        elif market == "A股": 
            # A股：6位数字或.SH/.SZ后缀
            return (ticker.isdigit() and len(ticker) == 6) or ticker.endswith('.SH') or ticker.endswith('.SZ')
        
        return True
    
    filtered_themes = []
    for theme in themes:
        if isinstance(theme, dict):
            # 过滤example_tickers
            original_tickers = theme.get('example_tickers', [])
            filtered_tickers = [
                ticker for ticker in original_tickers 
                if is_valid_ticker_for_market(ticker, market_filter)
            ]
            
            # 如果过滤后为空，添加一些该市场的示例代码
            if not filtered_tickers and original_tickers:
                if market_filter == "美股":
                    filtered_tickers = ["AAPL", "MSFT"]
                elif market_filter == "港股":
                    filtered_tickers = ["0700.HK", "0941.HK"]
                elif market_filter == "A股":
                    filtered_tickers = ["000001.SZ", "600519.SH"]
            
            # 创建过滤后的主题
            filtered_theme = theme.copy()
            filtered_theme['example_tickers'] = filtered_tickers
            filtered_themes.append(filtered_theme)
    
    return filtered_themes

def extract_json_array(text):
    if hasattr(text, "content"):
        text = text.content
    if isinstance(text, str) and text.lower().startswith("json"):
        idx = text.find("[")
        if idx != -1:
            text = text[idx:]
    if isinstance(text, str):
        try:
            return json.loads(text)
        except Exception:
            objs = re.findall(r'\{.*?\}', text, re.DOTALL)
            if objs:
                return [json.loads(obj) for obj in objs]
            raise ValueError("无法解析为JSON数组")
    raise ValueError("无法解析主题结果")

def extract_json_obj(text):
    if hasattr(text, "content"):
        text = text.content
    if not text or not str(text).strip():
        raise ValueError("LLM未返回有效内容")
    if isinstance(text, str) and text.lower().startswith("json"):
        idx = text.find("{")
        if idx != -1:
            text = text[idx:]
    if isinstance(text, str):
        text = re.sub(r"^```json|```$", "", text.strip(), flags=re.MULTILINE)
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return json.loads(text)
    raise ValueError("无法解析产业链结构结果") 