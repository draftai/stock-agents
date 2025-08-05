import streamlit as st
import json
from utils import run_theme_discovery_with_market_filter, filter_themes_by_market



st.title("🔗 产业链分析 (Supply Chain Analysis)")

# 页面说明
st.markdown("""
**智能产业链深度分析系统**
- 🔍 基于投资主题深挖完整产业链结构
- 🏭 识别产业链各环节的龙头企业
- 📊 覆盖A股、港股、美股等主要市场
- 💼 构建全面的投资标的池
""")

# 输入区域
col1, col2 = st.columns([3, 1])

with col1:
    theme_input = st.text_input(
        "请输入要分析的投资主题：", 
        "人工智能产业链",
        help="例如：新能源汽车、半导体、生物医药等"
    )

with col2:
    market_filter = st.selectbox(
        "选择目标市场：",
        options=["全球市场", "美股", "港股", "A股"],
        index=0,
        help="选择重点关注的股票市场"
    )

if st.button("🚀 分析产业链", type="primary"):
    with st.spinner(f"🔍 深度分析中...搜索{market_filter}产业链数据..."):
        # 先进行主题发现，然后基于主题进行产业链分析
        enhanced_prompt = f"{theme_input}的完整产业链分析 (重点关注{market_filter})"
        
        try:
            # 使用主题发现获取基础数据
            result = run_theme_discovery_with_market_filter(enhanced_prompt, market_filter)
            
            # 解析并展示产业链结构
            if isinstance(result, str):
                try:
                    themes_data = json.loads(result)
                    if isinstance(themes_data, list) and len(themes_data) > 0:
                        display_supply_chain_analysis(themes_data, market_filter)
                    else:
                        st.warning("未发现相关产业链信息")
                        st.json(result)
                except Exception as e:
                    st.error(f"解析产业链数据失败: {e}")
                    st.json(result)
            else:
                st.warning("分析结果格式异常")
                st.json(result)
                
        except Exception as e:
            st.error(f"产业链分析失败: {e}")
            # 显示模拟数据作为降级方案
            display_fallback_supply_chain(theme_input, market_filter)

def display_supply_chain_analysis(themes_data: list, market_filter: str):
    """显示产业链分析结果"""
    st.markdown("### 🔗 产业链分析结果")
    
    # 统计信息
    total_companies = sum(len(theme.get('example_tickers', [])) for theme in themes_data)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("发现主题", f"{len(themes_data)} 个")
    with col2:
        st.metric("相关公司", f"{total_companies} 家")
    with col3:
        st.metric("目标市场", market_filter)
    
    st.divider()
    
    # 按主题展示产业链环节
    for i, theme in enumerate(themes_data):
        theme_name = theme.get('theme_name', '未知主题')
        confidence = theme.get('confidence_score', 0)
        
        # 主题标题
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #3b82f615, #3b82f608);
            border: 1px solid #3b82f640;
            border-left: 4px solid #3b82f6;
            border-radius: 12px;
            padding: 1.5rem;
            margin: 1rem 0;
        ">
            <h3 style="color: #3b82f6; margin: 0;">
                🏭 {theme_name} (置信度: {confidence}/10)
            </h3>
            <p style="margin: 0.5rem 0 0 0; color: #6b7280;">
                {theme.get('theme_description', '暂无描述')}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # 产业链环节分析
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**🔧 产业链关键环节**")
            
            # 根据驱动因素推断产业链环节
            drivers = theme.get('key_drivers', [])
            if drivers:
                for j, driver in enumerate(drivers):
                    st.markdown(f"{j+1}. **{driver}**")
                    
                    # 显示该环节的相关公司
                    tickers = theme.get('example_tickers', [])
                    if tickers and j < len(tickers):
                        ticker_subset = tickers[j:j+2]  # 每个环节显示1-2个代表公司
                        display_market_categorized_tickers(ticker_subset, small=True)
        
        with col2:
            st.markdown("**📈 投资机会**")
            
            market_size = theme.get('market_size', '待确认')
            growth_rate = theme.get('growth_rate', '待确认')
            
            st.markdown(f"• **市场规模**: {market_size}")
            st.markdown(f"• **增长率**: {growth_rate}")
            
            # 催化剂
            catalysts = theme.get('key_catalysts', [])
            if catalysts:
                st.markdown("**⚡ 关键催化剂**")
                for catalyst in catalysts:
                    st.markdown(f"• {catalyst}")
        
        # 完整的股票池
        st.markdown("**🎯 完整投资标的池**")
        # 移除硬编码的股票列表，应该从真实分析结果获取
        if not analysis_data or not analysis_data.get("supply_chain_analysis"):
            st.error("❌ 无法获取供应链分析数据，请检查数据源配置")
            return
        
        supply_chain_data = analysis_data["supply_chain_analysis"]
        
        # 从真实分析结果获取股票代码
        if "initial_ticker_pool" in supply_chain_data:
            selected_stocks = supply_chain_data["initial_ticker_pool"]
        else:
            st.error("❌ 供应链分析结果中缺少股票池数据")
            return

        if selected_stocks:
            display_market_categorized_tickers(selected_stocks, small=False)
        
        if i < len(themes_data) - 1:
            st.divider()

def display_market_categorized_tickers(tickers: list, small: bool = False):
    """分市场显示股票代码"""
    us_stocks = []
    hk_stocks = []
    a_stocks = []
    
    for ticker in tickers:
        ticker_upper = ticker.upper().strip()
        if '.HK' in ticker_upper or (ticker_upper.isdigit() and len(ticker_upper) == 4):
            hk_stocks.append(ticker)
        elif (ticker_upper.isdigit() and len(ticker_upper) == 6) or ticker_upper.endswith('.SH') or ticker_upper.endswith('.SZ'):
            a_stocks.append(ticker)
        else:
            us_stocks.append(ticker)
    
    # 分市场显示
    ticker_html = ""
    base_style = "padding: 0.15rem 0.4rem; font-size: 0.8rem;" if small else "padding: 0.2rem 0.5rem; font-size: 0.9rem;"
    
    if us_stocks:
        ticker_html += "🇺🇸 " + " ".join([
            f'<span style="background: #3b82f620; color: #3b82f6; {base_style} border-radius: 6px; margin: 0.1rem; display: inline-block; font-family: monospace;">{ticker}</span>'
            for ticker in us_stocks
        ]) + " "
    
    if hk_stocks:
        ticker_html += "🇭🇰 " + " ".join([
            f'<span style="background: #ef444420; color: #ef4444; {base_style} border-radius: 6px; margin: 0.1rem; display: inline-block; font-family: monospace;">{ticker}</span>'
            for ticker in hk_stocks
        ]) + " "
    
    if a_stocks:
        ticker_html += "🇨🇳 " + " ".join([
            f'<span style="background: #22c55e20; color: #22c55e; {base_style} border-radius: 6px; margin: 0.1rem; display: inline-block; font-family: monospace;">{ticker}</span>'
            for ticker in a_stocks
        ]) + " "
    
    if ticker_html:
        st.markdown(ticker_html.strip(), unsafe_allow_html=True)

def display_fallback_supply_chain(theme_input: str, market_filter: str):
    """显示降级方案的产业链数据"""
    st.markdown("### 🔗 产业链分析 (模拟数据)")
    
    # 基于主题生成模拟产业链
    fallback_data = {
        "theme": theme_input,
    "supply_chain": [
            {"category": "上游原材料", "tickers": get_sample_tickers(market_filter, 2)},
            {"category": "中游制造", "tickers": get_sample_tickers(market_filter, 3)},
            {"category": "下游应用", "tickers": get_sample_tickers(market_filter, 2)},
        ]
    }
    
    st.markdown(f"**主题**: {fallback_data['theme']}")
    st.markdown(f"**目标市场**: {market_filter}")
    
    for node in fallback_data["supply_chain"]:
        st.markdown(f"**{node['category']}**:")
        display_market_categorized_tickers(node['tickers'], small=True)

def get_sample_tickers(market_filter: str, count: int) -> list:
    """获取示例股票代码"""
    samples = {
        "美股": ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA"],
        "港股": ["0700.HK", "0941.HK", "1299.HK", "2318.HK", "0005.HK"],
        "A股": ["000001.SZ", "600519.SH", "000002.SZ", "600036.SH", "300750.SZ"],
        "全球市场": ["AAPL", "0700.HK", "000001.SZ", "MSFT", "1299.HK", "600519.SH"]
    }
    
    return samples.get(market_filter, samples["全球市场"])[:count] 