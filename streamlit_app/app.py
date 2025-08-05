import streamlit as st
import pandas as pd
import asyncio
import json
import sys
import os
from datetime import datetime
from pathlib import Path

# 添加当前目录到sys.path，确保可以导入本地模块
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# 导入新的工作流架构
from core.workflow_state import WorkflowState
from core.stock_selection_graph import StockSelectionGraph
from config.settings import Config

# 页面配置 - 优化布局和美观度
st.set_page_config(
    page_title="🤖 智能选股Agent系统", 
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 主标题样式 */
    .main-title {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    }
    
    /* 卡片样式 */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
        margin: 1rem 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    }
    
    /* 状态指示器 */
    .status-running {
        color: #ff6b6b;
        animation: pulse 1.5s infinite;
    }
    
    .status-completed {
        color: #51cf66;
    }
    
    .status-pending {
        color: #ffd43b;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    /* 按钮样式 */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s ease;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    /* 侧边栏样式 */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* 成功消息样式 */
    .success-box {
        background: linear-gradient(90deg, #56ab2f 0%, #a8e6cf 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    }
    
    /* 错误消息样式 */
    .error-box {
        background: linear-gradient(90deg, #ff416c 0%, #ff4b2b 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    }
    
    /* 数据表格样式 */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    /* 全局字体设置 */
    .stApp {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    }
</style>
""", unsafe_allow_html=True)

# 添加缓存配置
@st.cache_data(ttl=3600)  # 缓存1小时
def load_config():
    """加载配置（带缓存）"""
    return Config().config

@st.cache_data(ttl=1800)  # 缓存30分钟
def initialize_workflow_graph():
    """初始化工作流图（带缓存）"""
    config = load_config()
    return StockSelectionGraph(config)

def display_stage_status(stage_name: str, status: str, description: str = ""):
    """显示阶段状态"""
    status_icons = {
        "pending": "⏳",
        "running": "🔄",
        "completed": "✅",
        "error": "❌"
    }
    
    status_colors = {
        "pending": "status-pending",
        "running": "status-running", 
        "completed": "status-completed",
        "error": "status-error"
    }
    
    icon = status_icons.get(status, "❓")
    color_class = status_colors.get(status, "")
    
    st.markdown(f"""
    <div class="metric-card">
        <h4>{icon} {stage_name}</h4>
        <p class="{color_class}"><strong>状态:</strong> {status}</p>
        {f'<p><strong>描述:</strong> {description}</p>' if description else ''}
    </div>
    """, unsafe_allow_html=True)

def display_themes(themes: list):
    """显示主题发现结果 - 支持点击交互"""
    if not themes:
        st.warning("暂无主题数据")
        return
        
    st.markdown("### 🎯 发现的投资主题")
    st.caption("💡 点击主题卡片查看详细的供应链分析")
    
    # 创建列布局
    cols = st.columns(min(len(themes), 3))
    
    for i, theme in enumerate(themes):
        with cols[i % 3]:
            confidence = theme.get('confidence_score', 0)
            theme_name = theme.get('theme_name', '未知主题')
            
            # 根据置信度设置颜色
            if confidence >= 8:
                color = "#51cf66"  # 绿色
                level = "高潜力"
            elif confidence >= 6:
                color = "#ffd43b"  # 黄色  
                level = "中等潜力"
            else:
                color = "#ff6b6b"  # 红色
                level = "观察级别"
            
            # 创建可点击的主题卡片
            clicked = st.button(
                f"🎯 {theme_name}",
                key=f"theme_btn_{i}",
                help=f"点击查看 {theme_name} 的供应链分析",
                use_container_width=True
            )
            
            # 显示主题详细信息
            st.markdown(f"""
            <div class="metric-card" style="border-left-color: {color};">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <span style="color: {color}; font-weight: bold;">{level}</span>
                    <span style="background: {color}20; color: {color}; padding: 0.2rem 0.5rem; border-radius: 10px; font-size: 0.8rem;">
                        {confidence}/10
                    </span>  
                </div>
                <p style="margin: 0.3rem 0;"><strong>描述:</strong> {theme.get('theme_description', '暂无描述')}</p>
                <p style="margin: 0.3rem 0;"><strong>催化剂:</strong> {theme.get('key_catalysts', '暂无')}</p>
                <p style="margin: 0.3rem 0;"><strong>市场规模:</strong> {theme.get('market_size', '待分析')}</p>
                <p style="margin: 0.3rem 0;"><strong>增长率:</strong> {theme.get('growth_rate', '待分析')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 处理点击事件 - 展开对应主题的供应链分析
            if clicked:
                st.session_state[f'show_supply_chain_{i}'] = not st.session_state.get(f'show_supply_chain_{i}', False)
            
            # 显示供应链分析（如果被点击）
            if st.session_state.get(f'show_supply_chain_{i}', False):
                with st.expander(f"🔗 {theme_name} - 产业链分析", expanded=True):
                    display_theme_supply_chain(theme, i)

def display_theme_supply_chain(theme: dict, theme_index: int):
    """显示单个主题的供应链分析"""
    st.markdown(f"#### 🏭 {theme.get('theme_name', '未知主题')} 产业链结构")
    
    # 从全局状态获取供应链数据
    if 'workflow_state' in st.session_state and st.session_state.workflow_state:
        supply_chains = st.session_state.workflow_state.theme_supply_chains
        
        # 查找对应主题的供应链数据
        theme_supply_chain = None
        if supply_chains and theme_index < len(supply_chains):
            theme_supply_chain = supply_chains[theme_index]
        
        if theme_supply_chain:
            supply_data = theme_supply_chain.get('supply_chain_data', {})
            
            # 显示产业链环节
            chain_segments = supply_data.get('chain_segments', [])
            if chain_segments:
                st.markdown("##### 📊 产业链环节")
                for segment in chain_segments:
                    st.markdown(f"**{segment.get('segment_name', 'N/A')}**: {segment.get('description', '暂无描述')}")
                    
                    players = segment.get('key_players', [])
                    if players:
                        st.markdown(f"- 关键参与者: {', '.join(players[:5])}")  # 显示前5个
            
            # 显示相关公司
            companies = supply_data.get('related_companies', [])
            if companies:
                st.markdown("##### 🏢 相关上市公司")
                
                # 创建公司表格
                import pandas as pd
                companies_df = pd.DataFrame(companies)
                if not companies_df.empty:
                    st.dataframe(companies_df, use_container_width=True, hide_index=True)
            else:
                st.info("该主题的产业链分析正在进行中，请稍后查看完整结果...")
        else:
            st.info("该主题的产业链分析正在进行中，请稍后查看完整结果...")
    else:
        # 显示基于主题数据的简化供应链信息
        example_tickers = theme.get('example_tickers', [])
        if example_tickers:
            st.markdown("##### 📈 相关股票代码")
            ticker_html = ""
            for ticker in example_tickers:
                ticker_html += f'<span style="background: #3b82f620; color: #3b82f6; padding: 0.2rem 0.5rem; border-radius: 8px; margin: 0.1rem; display: inline-block; font-family: monospace;">{ticker}</span> '
            
            if ticker_html:
                st.markdown(ticker_html, unsafe_allow_html=True)
        else:
            st.info('点击"完整分析"按钮获取详细的产业链分析结果')

def display_supply_chains(supply_chains: list):
    """显示供应链分析结果"""
    if not supply_chains:
        st.warning("暂无供应链数据")
        return
        
    st.markdown("### 🔗 供应链分析结果")
    
    for chain in supply_chains:
        theme_name = chain.get('theme_name', '未知主题')
        supply_data = chain.get('supply_chain_data', {})
        
        with st.expander(f"📊 {theme_name} 产业链", expanded=True):
            # 显示产业链各环节
            chain_segments = supply_data.get('chain_segments', [])
            if chain_segments:
                st.markdown("#### 🏭 产业链环节")
                
                # 创建产业链可视化
                segments_df = pd.DataFrame(chain_segments)
                if not segments_df.empty:
                    st.dataframe(
                        segments_df,
                        use_container_width=True,
                        hide_index=True
                    )
            
            # 显示相关公司
            companies = supply_data.get('related_companies', [])
            if companies:
                st.markdown("#### 🏢 相关上市公司")
                companies_df = pd.DataFrame(companies)
                if not companies_df.empty:
                    st.dataframe(
                        companies_df,
                        use_container_width=True,
                        hide_index=True
                    )

def display_intelligence_dossiers(dossiers: dict):
    """显示公司情报档案"""
    if not dossiers:
        st.warning("暂无公司分析数据")
        return
        
    st.markdown("### 📊 公司情报档案")
    
    # 创建标签页
    if len(dossiers) > 1:
        tabs = st.tabs([f"📈 {ticker}" for ticker in dossiers.keys()])
        
        for i, (ticker, dossier) in enumerate(dossiers.items()):
            with tabs[i]:
                display_single_dossier(ticker, dossier)
    else:
        ticker, dossier = next(iter(dossiers.items()))
        display_single_dossier(ticker, dossier)

def display_single_dossier(ticker: str, dossier: dict):
    """显示单个公司档案 - 优化版"""
    
    # 获取公司基本信息
    company_name = dossier.get('company_name', ticker)
    overall_rating = dossier.get('overall_rating', 0)
    
    # 评级颜色
    if overall_rating >= 8:
        rating_color = "#22c55e"  # 绿色
        rating_level = "强烈推荐"
        rating_icon = "🌟"
    elif overall_rating >= 6:
        rating_color = "#3b82f6"  # 蓝色
        rating_level = "推荐"
        rating_icon = "⭐"
    elif overall_rating >= 4:
        rating_color = "#f59e0b"  # 黄色
        rating_level = "观察"
        rating_icon = "📊"
    else:
        rating_color = "#ef4444"  # 红色
        rating_level = "谨慎"
        rating_icon = "⚠️"
    
    # 公司概览卡片
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {rating_color}15, {rating_color}08);
        border: 1px solid {rating_color}40;
        border-left: 4px solid {rating_color};
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <h3 style="color: {rating_color}; margin: 0;">
                📈 {company_name} ({ticker})
            </h3>
            <div style="text-align: right;">
                <div style="color: {rating_color}; font-weight: bold; font-size: 1.2rem;">
                    {rating_icon} {rating_level}
                </div>
                <div style="color: {rating_color}; font-size: 0.9rem;">
                    评分: {overall_rating}/10
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 详细分析内容
    col1, col2 = st.columns([3, 2])
    
    with col1:
        # 基本面分析
        fundamental = dossier.get('fundamental_analysis', {})
        if fundamental:
            st.markdown("#### 📊 基本面分析")
            
            metrics_col1, metrics_col2 = st.columns(2)
            
            with metrics_col1:
                financial_health = fundamental.get('financial_health', 'N/A')
                st.metric("财务健康度", financial_health)
                
                growth_potential = fundamental.get('growth_potential', 'N/A')
                st.metric("增长潜力", growth_potential)
                
            with metrics_col2:
                valuation = fundamental.get('valuation', 'N/A')
                st.metric("估值水平", valuation)
                
                pe_ratio = fundamental.get('pe_ratio', 'N/A')
                st.metric("PE比率", pe_ratio)
        
        # 技术面分析
        technical = dossier.get('technical_analysis', {})
        if technical:
            st.markdown("#### 📈 技术面分析")
            
            tech_col1, tech_col2 = st.columns(2)
            
            with tech_col1:
                trend = technical.get('trend_direction', 'N/A')
                st.metric("趋势方向", trend)
                
                momentum = technical.get('momentum', 'N/A')
                st.metric("动量指标", momentum)
                
            with tech_col2:
                support_resistance = technical.get('support_resistance', 'N/A')
                st.metric("支撑阻力", support_resistance)
                
                volume_trend = technical.get('volume_trend', 'N/A')
                st.metric("成交量趋势", volume_trend)
    
    with col2:
        # 投资建议卡片
        recommendation = dossier.get('recommendation', '持有')
        target_price = dossier.get('target_price')
        current_price = dossier.get('current_price')
        confidence = dossier.get('confidence', 0)
        
        # 建议颜色
        rec_colors = {
            '买入': '#22c55e',
            '强烈买入': '#16a34a',
            '持有': '#f59e0b',
            '卖出': '#ef4444',
            '强烈卖出': '#dc2626'
        }
        rec_color = rec_colors.get(recommendation, '#6b7280')
        
        st.markdown(f"""
        <div style="
            background: {rec_color}15;
            border: 2px solid {rec_color}40;
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
            margin-bottom: 1rem;
        ">
            <h4 style="color: {rec_color}; margin: 0 0 1rem 0;">💡 投资建议</h4>
            <div style="font-size: 1.5rem; font-weight: bold; color: {rec_color}; margin: 0.5rem 0;">
                {recommendation}
            </div>
            <div style="color: #6b7280; font-size: 0.9rem;">
                置信度: {confidence:.1%}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # 价格信息
        if target_price and current_price:
            price_change = ((target_price - current_price) / current_price) * 100 if current_price else 0
            change_color = "#22c55e" if price_change > 0 else "#ef4444"
            
            st.markdown("#### 💰 价格分析")
            st.metric("当前价格", f"${current_price:.2f}" if current_price else "N/A")
            st.metric("目标价格", f"${target_price:.2f}" if target_price else "N/A", 
                     f"{price_change:+.1f}%" if price_change else None)
        
        # 市场情绪
        sentiment = dossier.get('sentiment_analysis', {})
        if sentiment:
            sentiment_score = sentiment.get('overall_sentiment', 'neutral')
            sentiment_colors = {
                'positive': '#22c55e',
                'negative': '#ef4444',
                'neutral': '#f59e0b'
            }
            sentiment_color = sentiment_colors.get(sentiment_score, '#f59e0b')
            
            st.markdown(f"""
            <div style="
                background: {sentiment_color}15;
                border: 1px solid {sentiment_color}40;
                border-radius: 8px;
                padding: 1rem;
                margin: 1rem 0;
            ">
                <h5 style="color: {sentiment_color}; margin: 0 0 0.5rem 0;">📰 市场情绪</h5>
                <div style="color: {sentiment_color}; font-weight: bold;">
                    {sentiment_score.upper()}
                </div>
                <div style="color: #6b7280; font-size: 0.9rem; margin-top: 0.3rem;">
                    基于 {sentiment.get('news_count', 0)} 条新闻分析
                </div>
            </div>
            """, unsafe_allow_html=True)

def display_final_rating(rating_data: dict):
    """显示增强版最终评级结果"""
    if not rating_data:
        st.warning("暂无评级数据")
        return
        
    st.markdown("### 🏆 最终投资评级 - Bull/Bear辩论结果")
    
    # 修复数据结构处理 - 兼容多种格式
    if 'tiers' in rating_data:
        # 新格式：{"tiers": {"tier_1": [...], ...}}
        tiers = rating_data.get('tiers', {})
        bull_cases = rating_data.get('bull_cases', {})
        bear_cases = rating_data.get('bear_cases', {})
        final_recommendations = rating_data.get('final_recommendations', {})
    else:
        # 旧格式：{"tier_1": [...], "tier_2": [...], ...}
        tiers = rating_data
        bull_cases = {}
        bear_cases = {}
        final_recommendations = {}
    
    # 验证tiers不为空
    if not tiers:
        st.warning("评级数据结构异常")
        st.write("调试信息:")
        st.json(rating_data)
        return
    
    tier_colors = {
        'tier_1': '#22c55e',  # 绿色 - 强烈推荐
        'tier_2': '#3b82f6',  # 蓝色 - 推荐  
        'tier_3': '#f59e0b',  # 黄色 - 观察
        'tier_4': '#f97316',  # 橙色 - 谨慎
        'tier_5': '#ef4444'   # 红色 - 规避
    }
    
    tier_names = {
        'tier_1': '🌟 Tier 1 - 核心引擎 (强烈推荐)',
        'tier_2': '⭐ Tier 2 - 强力竞争者 (推荐)',
        'tier_3': '📊 Tier 3 - 雷达关注 (观察)',
        'tier_4': '⚠️ Tier 4 - 谨慎关注 (谨慎)', 
        'tier_5': '❌ Tier 5 - 规避建议 (规避)'
    }
    
    # 统计总股票数和分布
    total_stocks = sum(len(stocks) if stocks else 0 for stocks in tiers.values())
    
    if total_stocks == 0:
        st.warning("所有评级分层都为空")
        return
    
    # 评级概览统计
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("总评级股票", f"{total_stocks} 只")
    with col2:
        tier1_count = len(tiers.get('tier_1', []))
        st.metric("强烈推荐", f"{tier1_count} 只", help="Tier 1 - 核心引擎")
    with col3:
        tier2_count = len(tiers.get('tier_2', []))
        st.metric("推荐", f"{tier2_count} 只", help="Tier 2 - 强力竞争者")
    with col4:
        avg_confidence = 0
        total_with_confidence = 0
        for tier_stocks in tiers.values():
            for stock in tier_stocks:
                if isinstance(stock, dict) and 'confidence' in stock:
                    avg_confidence += stock['confidence']
                    total_with_confidence += 1
        if total_with_confidence > 0:
            avg_confidence = avg_confidence / total_with_confidence
            st.metric("平均置信度", f"{avg_confidence:.1%}")
        else:
            st.metric("平均置信度", "N/A")
    
    st.divider()
    
    # 详细展示各层级
    for tier_key in ['tier_1', 'tier_2', 'tier_3', 'tier_4', 'tier_5']:
        stocks = tiers.get(tier_key, [])
        if stocks and len(stocks) > 0:
            tier_name = tier_names.get(tier_key, tier_key)
            tier_color = tier_colors.get(tier_key, '#6b7280')
            
            # 层级标题
            st.markdown(f"""
            <div style="
                background: linear-gradient(90deg, {tier_color}20, {tier_color}10); 
                padding: 1.5rem; 
                border-radius: 12px; 
                border-left: 5px solid {tier_color}; 
                margin: 1.5rem 0;
                box-shadow: 0 2px 8px {tier_color}20;
            ">
                <h3 style="color: {tier_color}; margin: 0; font-size: 1.5rem;">
                    {tier_name} ({len(stocks)} 只股票)
                </h3>
            </div>
            """, unsafe_allow_html=True)
            
            # 显示每只股票的详细信息
            for i, stock in enumerate(stocks):
                display_enhanced_stock_rating(stock, tier_color, bull_cases, bear_cases, final_recommendations)
                
                if i < len(stocks) - 1:
                    st.markdown("<hr style='margin: 1rem 0; border: 1px solid #f1f5f9;'>", unsafe_allow_html=True)
            
            st.markdown("<div style='margin: 2rem 0;'></div>", unsafe_allow_html=True)

def display_enhanced_stock_rating(stock, tier_color, bull_cases, bear_cases, final_recommendations):
    """显示单只股票的增强评级信息"""
    
    # 提取股票信息
    ticker = stock.get('ticker', 'N/A') if isinstance(stock, dict) else str(stock)
    rating = stock.get('rating', 'N/A') if isinstance(stock, dict) else 'N/A'
    confidence = stock.get('confidence', 0) if isinstance(stock, dict) else 0
    target_price = stock.get('target_price', 0) if isinstance(stock, dict) else 0
    investment_action = stock.get('investment_action', '持有') if isinstance(stock, dict) else '持有'
    reason = stock.get('reason', '暂无说明') if isinstance(stock, dict) else '暂无说明'
    
    # 从final_recommendations获取更详细信息
    final_rec = final_recommendations.get(ticker, {})
    if final_rec:
        final_rating = final_rec.get('final_rating', rating)
        final_target = final_rec.get('final_target_price', target_price)
        final_confidence = final_rec.get('confidence', confidence)
        risk_score = final_rec.get('risk_score', 0.5)
    else:
        final_rating = rating
        final_target = target_price
        final_confidence = confidence
        risk_score = 0.5
    
    # 主要信息展示
    col1, col2, col3, col4, col5 = st.columns([2, 1.5, 1.5, 1.5, 1.5])
    
    with col1:
        st.markdown(f"""
        <div style="display: flex; align-items: center;">
            <h4 style="margin: 0; color: {tier_color};">📈 {ticker}</h4>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if isinstance(final_target, (int, float)) and final_target > 0:
            st.metric("目标价位", f"${final_target:.2f}")
        else:
            st.metric("目标价位", "N/A")
    
    with col3:
        action_colors = {"买入": "#22c55e", "持有": "#f59e0b", "卖出": "#ef4444"}
        action_color = action_colors.get(investment_action, "#6b7280")
        st.markdown(f"""
        <div style="text-align: center;">
            <p style="margin: 0; font-size: 0.875rem; color: #6b7280;">投资建议</p>
            <p style="margin: 0; font-weight: 600; color: {action_color}; font-size: 1.125rem;">
                {investment_action}
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        if isinstance(final_confidence, (int, float)):
            confidence_pct = final_confidence if final_confidence <= 1 else final_confidence / 10
            st.metric("置信度", f"{confidence_pct:.1%}")
        else:
            st.metric("置信度", "N/A")
    
    with col5:
        if isinstance(risk_score, (int, float)):
            risk_color = "#ef4444" if risk_score > 0.7 else "#f59e0b" if risk_score > 0.4 else "#22c55e"
            st.markdown(f"""
            <div style="text-align: center;">
                <p style="margin: 0; font-size: 0.875rem; color: #6b7280;">风险评分</p>
                <p style="margin: 0; font-weight: 600; color: {risk_color}; font-size: 1.125rem;">
                    {risk_score:.1f}
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.metric("风险评分", "N/A")
    
    st.markdown("<div style='margin: 1rem 0;'></div>", unsafe_allow_html=True)
    
    # 决策理由
    if reason and reason != '暂无说明':
        st.markdown(f"""
        <div style="
            background: {tier_color}08;
            border-left: 3px solid {tier_color};
            padding: 1rem;
            border-radius: 0 8px 8px 0;
            margin: 0.5rem 0;
        ">
            <p style="margin: 0; color: #374151;"><strong>💡 评级理由:</strong> {reason}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Bull/Bear辩论结果
    bull_case = bull_cases.get(ticker, '')
    bear_case = bear_cases.get(ticker, '')
    
    if bull_case or bear_case:
        st.markdown("#### 🎭 Bull/Bear 辩论分析")
        
        debate_col1, debate_col2 = st.columns(2)
        
        with debate_col1:
            if bull_case:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #22c55e15, #22c55e08);
                    border: 1px solid #22c55e40;
                    border-left: 4px solid #22c55e;
                    border-radius: 8px;
                    padding: 1rem;
                    margin: 0.5rem 0;
                ">
                    <h5 style="color: #22c55e; margin: 0 0 0.5rem 0;">🐂 看涨观点</h5>
                    <p style="margin: 0; font-size: 0.875rem; line-height: 1.5;">{bull_case}</p>
                </div>
                """, unsafe_allow_html=True)
        
        with debate_col2:
            if bear_case:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #ef444415, #ef444408);
                    border: 1px solid #ef444440;
                    border-left: 4px solid #ef4444;
                    border-radius: 8px;
                    padding: 1rem;
                    margin: 0.5rem 0;
                ">
                    <h5 style="color: #ef4444; margin: 0 0 0.5rem 0;">🐻 看跌观点</h5>
                    <p style="margin: 0; font-size: 0.875rem; line-height: 1.5;">{bear_case}</p>
                </div>
                """, unsafe_allow_html=True)

def main():
    """主界面"""
    # 主标题
    st.markdown('<h1 class="main-title">🤖 智能选股Agent系统</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem; color: #666;">
        基于多智能体架构的智能选股系统，实现从主题发现到股票评级的完整自动化分析流程
    </div>
    """, unsafe_allow_html=True)
    
    # 侧边栏配置
    with st.sidebar:
        st.markdown("### ⚙️ 系统配置")
        
        # 输入参数
        investment_direction = st.text_input(
            "🎯 投资方向", 
            value="AI",
            help="输入您感兴趣的投资主题，如：AI、新能源、生物医药等"
        )
        
        # 市场选择
        market_selection = st.selectbox(
            "🌍 目标市场",
            options=["全球市场", "美股", "港股", "A股"],
            index=0,
            help="选择重点关注的股票市场，系统将优先推荐该市场的投资标的"
        )
        
        # 显示当前市场配置
        market_info = {
            "全球市场": "🌐 覆盖美股、港股、A股等主要市场",
            "美股": "🇺🇸 重点关注纳斯达克、纽交所上市公司", 
            "港股": "🇭🇰 重点关注港交所上市公司",
            "A股": "🇨🇳 重点关注沪深交易所上市公司"
        }
        st.caption(market_info.get(market_selection, ""))
        
        # 市场特色标签
        if market_selection != "全球市场":
            market_colors = {
                "美股": "#3b82f6",
                "港股": "#ef4444", 
                "A股": "#22c55e"
            }
            color = market_colors.get(market_selection, "#6b7280")
            st.markdown(f"""
            <div style="
                background: {color}15;
                border: 1px solid {color}40;
                border-radius: 8px;
                padding: 0.5rem;
                margin: 0.5rem 0;
                text-align: center;
            ">
                <span style="color: {color}; font-weight: 600;">
                    ✨ 已选择 {market_selection} 专项分析
                </span>
            </div>
            """, unsafe_allow_html=True)
        
        # 高级设置
        with st.expander("🔧 高级设置"):
            max_themes = st.slider("最大主题数量", 3, 15, 8)
            min_confidence = st.slider("最小置信度", 5.0, 9.0, 7.0, 0.5)
            analysis_depth = st.selectbox("分析深度", ["快速", "标准", "深度"], index=1)
            
            # 性能优化设置
            st.markdown("#### ⚡ 性能优化")
            enable_caching = st.checkbox("启用缓存", value=True, help="缓存结果以提升重复查询速度")
            enable_parallel = st.checkbox("启用并行处理", value=True, help="并行处理以提升分析速度")
            
            # 显示当前优化设置
            if analysis_depth == "快速":
                st.info("🚀 快速模式: 6个并行任务，8只股票，3分钟超时")
            elif analysis_depth == "标准":
                st.info("⚖️ 标准模式: 4个并行任务，12只股票，5分钟超时")
            else:
                st.info("🔍 深度模式: 2个并行任务，20只股票，10分钟超时")
        
        # 运行控制
        st.markdown("### 🚀 运行控制")
        
        col1, col2 = st.columns(2)
        with col1:
            run_full_workflow = st.button("🎯 完整分析", type="primary", use_container_width=True)
        with col2:
            clear_results = st.button("🗑️ 清空结果", use_container_width=True)
        
        # 显示缓存状态
        if 'cache_info' in st.session_state:
            cache_info = st.session_state.cache_info
            st.caption(f"💾 缓存状态: {cache_info.get('hits', 0)} 次命中")
    
    # 初始化会话状态
    if 'workflow_state' not in st.session_state:
        st.session_state.workflow_state = None
    
    # 清空结果
    if clear_results:
        st.session_state.workflow_state = None
        # 清空缓存
        if hasattr(st.session_state, 'performance_optimizer'):
            st.session_state.performance_optimizer.clear_cache()
        st.rerun()
    
    # 运行完整工作流
    if run_full_workflow and investment_direction:
        run_full_analysis(investment_direction, market_selection, max_themes, min_confidence, analysis_depth, enable_caching, enable_parallel)
    
    # 显示结果
    if st.session_state.workflow_state:
        display_workflow_results(st.session_state.workflow_state)
    else:
        # 欢迎界面
        display_welcome_screen()

def display_welcome_screen():
    """显示欢迎界面"""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 3rem 0;">
            <h2>🚀 欢迎使用智能选股系统</h2>
            <p style="font-size: 1.2rem; color: #666; margin: 2rem 0;">
                请在左侧输入投资方向，点击"完整分析"开始您的智能选股之旅
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # 功能特性展示
        st.markdown("### ✨ 系统特性")
        
        features = [
            ("🎯", "主题发现", "智能识别市场热点投资主题"),
            ("🔗", "供应链分析", "深度挖掘产业链相关公司"),
            ("📊", "多维分析", "基本面、技术面、情绪面综合分析"),
            ("🏆", "智能评级", "AI辩论式股票分层评级")
        ]
        
        for icon, title, desc in features:
            st.markdown(f"""
            <div class="metric-card">
                <h4>{icon} {title}</h4>
                <p>{desc}</p>
            </div>
            """, unsafe_allow_html=True)

def run_full_analysis(direction: str, market_selection: str, max_themes: int, min_confidence: float, depth: str, enable_caching: bool = True, enable_parallel: bool = True):
    """运行完整分析流程 - 支持性能优化"""
    # 创建进度条
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # 创建工作流状态
        run_id = f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        state = WorkflowState(run_id=run_id)
        state.input_direction = direction
        state.market_selection = market_selection
        
        # 创建动态配置 - 修复配置传递问题
        config = load_config()
        
        # 应用用户设置到配置
        config = apply_user_settings(config, {
            'max_themes': max_themes,
            'min_confidence': min_confidence,
            'analysis_depth': depth,
            'enable_caching': enable_caching,
            'enable_parallel': enable_parallel,
            'market_selection': market_selection
        })
        
        # 使用更新后的配置创建工作流图
        graph = StockSelectionGraph(config)
        
        # 运行工作流
        status_text.text("🚀 启动智能选股工作流...")
        progress_bar.progress(0.1)
        
        # 显示优化信息
        optimization_info = []
        if enable_caching:
            optimization_info.append("💾 缓存加速")
        if enable_parallel:
            optimization_info.append("⚡ 并行处理")
        
        if optimization_info:
            st.info(f"🔧 启用优化: {' + '.join(optimization_info)}")
        
        # 异步运行工作流
        async def run_workflow():
            return await graph.run(state)
        
        # 在Streamlit中运行异步函数
        start_time = datetime.now()
        result_state = asyncio.run(run_workflow())
        execution_time = (datetime.now() - start_time).total_seconds()
        
        progress_bar.progress(1.0)
        status_text.text("✅ 分析完成！")
        
        # 保存结果到会话状态
        st.session_state.workflow_state = result_state
        
        # 显示性能信息
        performance_info = f"""
        ⏱️ 执行时间: {execution_time:.2f}秒
        📊 分析股票: {len(result_state.initial_ticker_pool)} 只
        🏆 完成评级: {sum(len(stocks) for stocks in (result_state.final_tiered_list or {}).values())} 只
        """
        
        # 显示成功消息
        st.markdown(f"""
        <div class="success-box">
            <h4>🎉 分析完成！</h4>
            <p>智能选股工作流已成功完成，请查看下方详细结果。</p>
            <pre>{performance_info}</pre>
        </div>
        """, unsafe_allow_html=True)
        
        # 自动刷新页面显示结果
        st.rerun()
        
    except Exception as e:
        progress_bar.progress(0)
        status_text.text("❌ 分析失败")
        
        st.markdown(f"""
        <div class="error-box">
            <h4>❌ 分析失败</h4>
            <p>错误信息: {str(e)}</p>
            <p>请检查配置和网络连接后重试。</p>
        </div>
        """, unsafe_allow_html=True)

def apply_user_settings(config: dict, user_settings: dict) -> dict:
    """应用用户设置到配置"""
    # 深拷贝配置以避免修改原始配置
    import copy
    updated_config = copy.deepcopy(config)
    
    # 应用主题相关设置
    if 'theme_discovery' not in updated_config:
        updated_config['theme_discovery'] = {}
    
    updated_config['theme_discovery']['max_themes'] = user_settings['max_themes']
    updated_config['theme_discovery']['min_confidence_score'] = user_settings['min_confidence']
    
    # 应用分析深度设置
    if 'analysis' not in updated_config:
        updated_config['analysis'] = {}
    
    # 根据分析深度调整参数
    depth_settings = {
        '快速': {
            'parallel_workers': 6,
            'max_companies': 8,
            'timeout_seconds': 180
        },
        '标准': {
            'parallel_workers': 4,
            'max_companies': 12,
            'timeout_seconds': 300
        },
        '深度': {
            'parallel_workers': 2,
            'max_companies': 20,
            'timeout_seconds': 600
        }
    }
    
    depth_config = depth_settings.get(user_settings['analysis_depth'], depth_settings['标准'])
    updated_config['analysis'].update(depth_config)
    
    # 应用市场选择设置
    if 'market_selection' in user_settings:
        updated_config['market_selection'] = user_settings['market_selection']
        # 根据市场选择调整数据源配置
        market_config = {
            '全球市场': {
                'data_sources': ['us_stocks', 'hk_stocks', 'a_stocks'],
                'priority_market': 'global'
            },
            '美股': {
                'data_sources': ['us_stocks'],
                'priority_market': 'us'
            },
            '港股': {
                'data_sources': ['hk_stocks'],
                'priority_market': 'hk'
            },
            'A股': {
                'data_sources': ['a_stocks'],
                'priority_market': 'cn'
            }
        }
        
        market_setting = market_config.get(user_settings['market_selection'], market_config['全球市场'])
        updated_config['data_sources'] = market_setting['data_sources']
        updated_config['priority_market'] = market_setting['priority_market']
    
    return updated_config

def display_workflow_results(state: WorkflowState):
    """显示工作流结果"""
    st.markdown("## 📊 分析结果")
    
    # 创建标签页
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 主题发现", 
        "🔗 供应链分析", 
        "📊 公司分析", 
        "🏆 最终评级",
        "📝 执行日志"
    ])
    
    with tab1:
        display_themes(state.high_potential_themes)
    
    with tab2:
        display_supply_chains(state.theme_supply_chains)
    
    with tab3:
        display_intelligence_dossiers(state.intelligence_dossiers)
    
    with tab4:
        display_final_rating(state.final_tiered_list)
    
    with tab5:
        display_execution_logs(state)

def display_execution_logs(state: WorkflowState):
    """显示执行日志"""
    st.markdown("### 📝 执行日志")
    
    # 基本信息
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("运行ID", state.run_id)
    with col2:
        st.metric("开始时间", state.start_time.strftime("%Y-%m-%d %H:%M:%S"))
    with col3:
        st.metric("当前阶段", state.current_stage)
    
    # 已完成阶段
    if state.completed_stages:
        st.markdown("**✅ 已完成阶段:**")
        for stage in state.completed_stages:
            st.markdown(f"- {stage}")
    
    # 错误信息
    if state.errors:
        st.markdown("**❌ 错误信息:**")
        for error in state.errors:
            st.error(f"[{error.get('agent', 'Unknown')}] {error.get('message', 'Unknown error')}")
    
    # 详细日志
    if state.logs:
        st.markdown("**📋 详细日志:**")
        log_text = "\n".join(state.logs)
        st.text_area("日志内容", log_text, height=300)

if __name__ == "__main__":
    main() 