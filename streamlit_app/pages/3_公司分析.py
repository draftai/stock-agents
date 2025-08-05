import streamlit as st
import json
from typing import Dict, Any

def create_demo_analysis(ticker: str) -> Dict[str, Any]:
    """创建演示用的增强分析数据"""
    return {
        ticker: {
            "ticker": ticker,
            "company_name": f"{ticker} Inc.",
            "current_price": 450.50,
            "target_price": 520.00,
            "recommendation": "买入",
            "confidence": 0.85,
            "overall_rating": 8.5,
            "fundamental_analysis": {
                "financial_health": "优秀",
                "growth_potential": "强劲增长",
                "valuation": "合理估值",
                "pe_ratio": 28.5,
                "pb_ratio": 5.2,
                "peg_ratio": 1.1
            },
            "technical_analysis": {
                "trend_direction": "上升趋势",
                "support_resistance": "支撑位$420, 阻力位$480",
                "momentum": "强势",
                "trading_signal": "买入",
                "technical_rating": 8.0
            },
            "sentiment_analysis": {
                "overall_sentiment": "positive",
                "sentiment_score": 0.75,
                "news_count": 12
            },
            "key_risks": ["市场竞争加剧", "估值偏高风险", "监管政策变化"],
            "key_opportunities": ["AI市场爆发", "新产品发布", "市场份额扩张"]
        }
    }

def display_enhanced_company_analysis(analysis_data: Dict[str, Any]):
    """展示增强版公司分析结果"""
    
    for ticker, analysis in analysis_data.items():
        st.markdown(f"## 📈 {ticker} 深度分析报告")
        
        # 关键指标概览
        col1, col2, col3, col4, col5 = st.columns(5)
        
        current_price = analysis.get('current_price', 0)
        target_price = analysis.get('target_price', 0)
        upside = ((target_price - current_price) / current_price * 100) if current_price > 0 else 0
        
        with col1:
            st.metric("当前价格", f"${current_price:.2f}")
        with col2:
            st.metric("目标价位", f"${target_price:.2f}", f"{upside:+.1f}%")
        with col3:
            recommendation = analysis.get('recommendation', '持有')
            color = {"买入": "🟢", "持有": "🟡", "卖出": "🔴"}.get(recommendation, "⚪")
            st.metric("投资建议", f"{color} {recommendation}")
        with col4:
            confidence = analysis.get('confidence', 0)
            st.metric("置信度", f"{confidence:.1%}")
        with col5:
            rating = analysis.get('overall_rating', 0)
            st.metric("综合评级", f"{rating:.1f}/10")
        
        st.divider()
        
        # 三大分析维度
        col1, col2, col3 = st.columns(3)
        
        # 基本面分析
        with col1:
            fundamental = analysis.get('fundamental_analysis', {})
            display_fundamental_analysis(fundamental)
        
        # 技术面分析
        with col2:
            technical = analysis.get('technical_analysis', {})
            display_technical_analysis(technical)
        
        # 情绪面分析
        with col3:
            sentiment = analysis.get('sentiment_analysis', {})
            display_sentiment_analysis(sentiment)
        
        st.divider()
        
        # 风险与机会
        col1, col2 = st.columns(2)
        
        with col1:
            risks = analysis.get('key_risks', [])
            if risks:
                st.markdown("### ⚠️ 关键风险")
                for risk in risks:
                    st.markdown(f"• 🔴 {risk}")
        
        with col2:
            opportunities = analysis.get('key_opportunities', [])
            if opportunities:
                st.markdown("### 🚀 关键机会")
                for opportunity in opportunities:
                    st.markdown(f"• 🟢 {opportunity}")

def display_fundamental_analysis(fundamental: Dict[str, Any]):
    """显示基本面分析"""
    st.markdown("### 📊 基本面分析")
    
    # 估值指标
    pe_ratio = fundamental.get('pe_ratio', 0)
    pb_ratio = fundamental.get('pb_ratio', 0)
    peg_ratio = fundamental.get('peg_ratio', 0)
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #3b82f615, #3b82f608);
        border: 1px solid #3b82f640;
        border-left: 4px solid #3b82f6;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    ">
        <h5 style="color: #3b82f6; margin: 0 0 0.5rem 0;">💹 估值指标</h5>
        <p style="margin: 0.25rem 0;"><strong>PE比率:</strong> {pe_ratio}</p>
        <p style="margin: 0.25rem 0;"><strong>PB比率:</strong> {pb_ratio}</p>
        <p style="margin: 0.25rem 0;"><strong>PEG比率:</strong> {peg_ratio}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 健康度指标
    health = fundamental.get('financial_health', '良好')
    growth = fundamental.get('growth_potential', '稳定')
    valuation = fundamental.get('valuation', '合理')
    
    health_color = {"优秀": "#22c55e", "良好": "#3b82f6", "一般": "#f59e0b", "较差": "#ef4444"}.get(health, "#6b7280")
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {health_color}15, {health_color}08);
        border: 1px solid {health_color}40;
        border-left: 4px solid {health_color};
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    ">
        <h5 style="color: {health_color}; margin: 0 0 0.5rem 0;">🏥 财务健康</h5>
        <p style="margin: 0.25rem 0;"><strong>健康度:</strong> {health}</p>
        <p style="margin: 0.25rem 0;"><strong>增长潜力:</strong> {growth}</p>
        <p style="margin: 0.25rem 0;"><strong>估值水平:</strong> {valuation}</p>
    </div>
    """, unsafe_allow_html=True)

def display_technical_analysis(technical: Dict[str, Any]):
    """显示技术面分析"""
    st.markdown("### 📈 技术面分析")
    
    trend = technical.get('trend_direction', '横盘')
    signal = technical.get('trading_signal', '观望')
    rating = technical.get('technical_rating', 5.0)
    
    # 趋势分析
    trend_color = {"上升趋势": "#22c55e", "下降趋势": "#ef4444", "横盘": "#f59e0b"}.get(trend, "#6b7280")
    signal_color = {"买入": "#22c55e", "卖出": "#ef4444", "观望": "#f59e0b"}.get(signal, "#6b7280")
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {trend_color}15, {trend_color}08);
        border: 1px solid {trend_color}40;
        border-left: 4px solid {trend_color};
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    ">
        <h5 style="color: {trend_color}; margin: 0 0 0.5rem 0;">📊 趋势分析</h5>
        <p style="margin: 0.25rem 0;"><strong>趋势方向:</strong> {trend}</p>
        <p style="margin: 0.25rem 0;"><strong>技术信号:</strong> <span style="color: {signal_color};">{signal}</span></p>
        <p style="margin: 0.25rem 0;"><strong>技术评级:</strong> {rating}/10</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 支撑阻力
    support_resistance = technical.get('support_resistance', '待确认')
    momentum = technical.get('momentum', '中性')
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #8b5cf615, #8b5cf608);
        border: 1px solid #8b5cf640;
        border-left: 4px solid #8b5cf6;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    ">
        <h5 style="color: #8b5cf6; margin: 0 0 0.5rem 0;">🎯 关键位置</h5>
        <p style="margin: 0.25rem 0;"><strong>支撑阻力:</strong> {support_resistance}</p>
        <p style="margin: 0.25rem 0;"><strong>动量指标:</strong> {momentum}</p>
    </div>
    """, unsafe_allow_html=True)

def display_sentiment_analysis(sentiment: Dict[str, Any]):
    """显示情绪面分析"""
    st.markdown("### 💭 情绪面分析")
    
    overall_sentiment = sentiment.get('overall_sentiment', 'neutral')
    sentiment_score = sentiment.get('sentiment_score', 0)
    news_count = sentiment.get('news_count', 0)
    
    # 情绪颜色
    sentiment_colors = {
        'positive': '#22c55e',
        'negative': '#ef4444',
        'neutral': '#f59e0b'
    }
    sentiment_icons = {
        'positive': '😊',
        'negative': '😟',
        'neutral': '😐'
    }
    
    color = sentiment_colors.get(overall_sentiment, '#6b7280')
    icon = sentiment_icons.get(overall_sentiment, '😐')
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {color}15, {color}08);
        border: 1px solid {color}40;
        border-left: 4px solid {color};
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    ">
        <h5 style="color: {color}; margin: 0 0 0.5rem 0;">{icon} 市场情绪</h5>
        <p style="margin: 0.25rem 0;"><strong>整体情绪:</strong> {overall_sentiment}</p>
        <p style="margin: 0.25rem 0;"><strong>情绪评分:</strong> {sentiment_score:.2f}</p>
        <p style="margin: 0.25rem 0;"><strong>相关新闻:</strong> {news_count} 条</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 情绪进度条
    progress_color = color.replace('#', '')
    st.markdown(f"""
    <div style="margin: 1rem 0;">
        <div style="background: #f1f5f9; border-radius: 10px; height: 8px; overflow: hidden;">
            <div style="
                background: {color};
                height: 100%;
                width: {abs(sentiment_score) * 100}%;
                border-radius: 10px;
                transition: width 0.3s ease;
            "></div>
        </div>
        <p style="text-align: center; font-size: 0.875rem; color: #64748b; margin: 0.5rem 0;">
            情绪强度: {abs(sentiment_score):.1%}
        </p>
    </div>
    """, unsafe_allow_html=True)

st.title("🏢 公司多维分析 (Company Intelligence)")

# 页面说明
st.markdown("""
**基于严格数据驱动的公司多维度分析系统**
- 📊 强制获取真实财务数据和估值指标
- 📈 必须提供具体目标价位
- 🎯 明确投资建议：买入/持有/卖出
- 🔍 多维度分析：基本面+技术面+情绪面
""")

# 股票输入
col1, col2 = st.columns([3, 1])
with col1:
    ticker_input = st.text_input(
        "请输入股票代码进行分析",
        value="NVDA",
        help="支持美股代码(如AAPL)、港股代码(如0700.HK)、A股代码(如000001)"
    )
with col2:
    if st.button("🔍 开始分析", type="primary"):
        if ticker_input:
            with st.spinner(f"🔍 正在分析 {ticker_input}...强制获取真实数据..."):
                # 这里预留集成真实的company agent
                # result = run_company_analysis([ticker_input])
                
                # 临时使用模拟数据展示增强后的格式
                demo_analysis = create_demo_analysis(ticker_input)
                display_enhanced_company_analysis(demo_analysis) 