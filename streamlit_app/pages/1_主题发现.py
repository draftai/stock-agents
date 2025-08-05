import streamlit as st
import json
from utils import run_theme_discovery

st.title("🎯 主题发现 (Theme Discovery)")

# 页面说明
st.markdown("""
**智能投资主题发现系统**
- 🔍 搜索真实市场数据和行业报告
- 📊 提供具体市场规模和增长率预测
- 🎯 量化置信度评分(1-10)
- 📈 覆盖A股、港股、美股等主要市场
""")

# 输入区域
col1, col2 = st.columns([3, 1])

with col1:
    prompt = st.text_input(
        "请输入你关注的领域：", 
        "2025年最有潜力的投资主题",
        help="例如：人工智能、新能源汽车、生物医药等"
    )

with col2:
    market_filter = st.selectbox(
        "选择目标市场：",
        options=["全球市场", "美股", "港股", "A股"],
        index=0,
        help="选择重点关注的股票市场"
    )

if st.button("🚀 发现主题", type="primary"):
    with st.spinner(f"🔍 智能分析中...搜索{market_filter}相关数据..."):
        # 构建包含市场筛选的分析请求
        enhanced_prompt = f"{prompt} (重点关注{market_filter}的投资机会)"
        result = run_theme_discovery_with_market_filter(enhanced_prompt, market_filter)
        
        # 解析结果
        try:
            if isinstance(result, str):
                themes_data = json.loads(result)
            else:
                themes_data = result
            
            if isinstance(themes_data, list) and len(themes_data) > 0:
                display_enhanced_themes(themes_data)
            else:
                st.warning("未发现符合条件的投资主题")
                st.json(result)  # fallback显示原始数据
                
        except Exception as e:
            st.error(f"解析结果失败: {e}")
            st.json(result)  # fallback显示原始数据

def display_enhanced_themes(themes: list):
    """展示增强版主题发现结果"""
    st.markdown("### 🎯 发现的投资主题")
    
    # 按置信度排序
    sorted_themes = sorted(themes, key=lambda x: x.get('confidence_score', 0), reverse=True)
    
    # 总体统计
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("发现主题", f"{len(themes)} 个")
    with col2:
        avg_confidence = sum(t.get('confidence_score', 0) for t in themes) / len(themes)
        st.metric("平均置信度", f"{avg_confidence:.1f}/10")
    with col3:
        high_confidence = len([t for t in themes if t.get('confidence_score', 0) >= 8])
        st.metric("高置信度主题", f"{high_confidence} 个")
    with col4:
        total_tickers = sum(len(t.get('example_tickers', [])) for t in themes)
        st.metric("相关股票", f"{total_tickers} 只")
    
    st.divider()
    
    # 详细展示每个主题
    for i, theme in enumerate(sorted_themes):
        confidence = theme.get('confidence_score', 0)
        
        # 根据置信度设置颜色和图标
        if confidence >= 8:
            color = "#22c55e"  # 绿色
            icon = "🌟"
            level = "高置信度"
        elif confidence >= 6:
            color = "#3b82f6"  # 蓝色
            icon = "⭐"
            level = "中等置信度"
        else:
            color = "#f59e0b"  # 黄色
            icon = "📊"
            level = "观察级别"
        
        # 主题卡片
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}15, {color}08);
            border: 1px solid {color}40;
            border-left: 4px solid {color};
            border-radius: 12px;
            padding: 1.5rem;
            margin: 1rem 0;
            box-shadow: 0 2px 8px {color}20;
        ">
            <div style="display: flex; justify-content: between; align-items: center; margin-bottom: 1rem;">
                <h3 style="color: {color}; margin: 0; display: flex; align-items: center;">
                    {icon} {theme.get('theme_name', '未知主题')}
                </h3>
                <span style="
                    background: {color}20;
                    color: {color};
                    padding: 0.25rem 0.75rem;
                    border-radius: 20px;
                    font-size: 0.875rem;
                    font-weight: 600;
                ">
                    {level} • {confidence}/10
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # 详细信息
        col1, col2 = st.columns([3, 2])
        
        with col1:
            st.markdown(f"**📝 主题描述**")
            st.write(theme.get('theme_description', '暂无描述'))
            
            # 驱动因素
            drivers = theme.get('key_drivers', [])
            if drivers:
                st.markdown("**🚀 关键驱动因素**")
                for driver in drivers:
                    st.markdown(f"• {driver}")
        
        with col2:
            # 市场数据
            st.markdown("**📊 市场数据**")
            market_size = theme.get('market_size', '待确认')
            growth_rate = theme.get('growth_rate', '待确认')
            risk_level = theme.get('risk_level', '中等')
            
            st.markdown(f"• **市场规模**: {market_size}")
            st.markdown(f"• **增长率**: {growth_rate}")
            st.markdown(f"• **风险等级**: {risk_level}")
            
            # 催化剂
            catalysts = theme.get('key_catalysts', [])
            if catalysts:
                st.markdown("**⚡ 关键催化剂**")
                for catalyst in catalysts:
                    st.markdown(f"• {catalyst}")
        
        # 相关股票
        tickers = theme.get('example_tickers', [])
        if tickers:
            st.markdown("**📈 相关股票代码**")
            # 根据市场分类股票代码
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
            
            # 分市场显示股票代码
            ticker_html = ""
            if us_stocks:
                ticker_html += "🇺🇸 美股: " + " ".join([
                    f'<span style="background: {color}20; color: {color}; padding: 0.2rem 0.5rem; border-radius: 8px; margin: 0.1rem; display: inline-block; font-family: monospace;">{ticker}</span>'
                    for ticker in us_stocks
                ]) + "<br/>"
            
            if hk_stocks:
                ticker_html += "🇭🇰 港股: " + " ".join([
                    f'<span style="background: {color}20; color: {color}; padding: 0.2rem 0.5rem; border-radius: 8px; margin: 0.1rem; display: inline-block; font-family: monospace;">{ticker}</span>'
                    for ticker in hk_stocks
                ]) + "<br/>"
            
            if a_stocks:
                ticker_html += "🇨🇳 A股: " + " ".join([
                    f'<span style="background: {color}20; color: {color}; padding: 0.2rem 0.5rem; border-radius: 8px; margin: 0.1rem; display: inline-block; font-family: monospace;">{ticker}</span>'
                    for ticker in a_stocks
                ]) + "<br/>"
            
            if ticker_html:
                st.markdown(ticker_html, unsafe_allow_html=True)
        
        if i < len(sorted_themes) - 1:
            st.divider() 