"""
增强版可视化组件
用于展示prompt增强后的分析结果
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List, Any
import numpy as np

def create_confidence_radar_chart(themes: List[Dict[str, Any]]):
    """创建主题置信度雷达图"""
    if not themes:
        return None
    
    # 准备数据
    theme_names = [theme.get('theme_name', 'Unknown')[:15] + '...' if len(theme.get('theme_name', '')) > 15 
                   else theme.get('theme_name', 'Unknown') for theme in themes[:8]]  # 限制8个主题
    confidence_scores = [theme.get('confidence_score', 0) for theme in themes[:8]]
    
    # 创建雷达图
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=confidence_scores,
        theta=theme_names,
        fill='toself',
        fillcolor='rgba(34, 197, 94, 0.2)',
        line=dict(color='rgba(34, 197, 94, 0.8)', width=2),
        marker=dict(color='rgba(34, 197, 94, 1)', size=8),
        name='置信度评分'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10],
                tickmode='linear',
                tick0=0,
                dtick=2,
                gridcolor='rgba(128, 128, 128, 0.3)',
                gridwidth=1,
            ),
            angularaxis=dict(
                tickfont=dict(size=12),
                rotation=90,
                direction='counterclockwise'
            ),
            bgcolor='rgba(0,0,0,0)'
        ),
        showlegend=True,
        title={
            'text': '🎯 投资主题置信度分析',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#374151'}
        },
        font=dict(color='#374151'),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=500
    )
    
    return fig

def create_tier_distribution_chart(rating_data: Dict[str, Any]):
    """创建分层分布饼图"""
    if not rating_data or 'tiers' not in rating_data:
        return None
    
    tiers = rating_data['tiers']
    
    # 统计各层级数量
    tier_counts = {}
    tier_labels = {
        'tier_1': 'Tier 1 - 核心引擎',
        'tier_2': 'Tier 2 - 强力竞争者', 
        'tier_3': 'Tier 3 - 雷达关注',
        'tier_4': 'Tier 4 - 谨慎关注',
        'tier_5': 'Tier 5 - 规避建议'
    }
    
    tier_colors = {
        'tier_1': '#22c55e',
        'tier_2': '#3b82f6',
        'tier_3': '#f59e0b',
        'tier_4': '#f97316',
        'tier_5': '#ef4444'
    }
    
    for tier_key, stocks in tiers.items():
        if stocks:
            tier_counts[tier_labels.get(tier_key, tier_key)] = len(stocks)
    
    if not tier_counts:
        return None
    
    # 创建饼图
    fig = go.Figure(data=[go.Pie(
        labels=list(tier_counts.keys()),
        values=list(tier_counts.values()),
        hole=0.4,
        marker_colors=[tier_colors.get(k.split(' - ')[0].lower().replace(' ', '_'), '#6b7280') 
                      for k in tier_counts.keys()],
        textinfo='label+percent+value',
        textposition='outside',
        textfont=dict(size=12),
        hovertemplate='<b>%{label}</b><br>数量: %{value}<br>占比: %{percent}<extra></extra>'
    )])
    
    fig.update_layout(
        title={
            'text': '🏆 投资评级分层分布',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#374151'}
        },
        font=dict(color='#374151'),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.05
        )
    )
    
    return fig

def create_risk_return_scatter(companies: List[Dict[str, Any]]):
    """创建风险收益散点图"""
    if not companies:
        return None
    
    # 准备数据
    tickers = []
    returns = []
    risks = []
    colors = []
    sizes = []
    hover_texts = []
    
    for company in companies:
        if isinstance(company, dict):
            ticker = company.get('ticker', 'Unknown')
            current_price = company.get('current_price', 100)
            target_price = company.get('target_price', 100)
            
            # 计算预期收益率
            expected_return = ((target_price - current_price) / current_price * 100) if current_price > 0 else 0
            
            # 风险评分 (可以从不同来源获取)
            risk_score = company.get('risk_score', 0.5)
            confidence = company.get('confidence', 0.5)
            recommendation = company.get('recommendation', 'hold')
            
            tickers.append(ticker)
            returns.append(expected_return)
            risks.append(risk_score * 100)  # 转换为百分比
            
            # 根据推荐类型设置颜色
            color_map = {'buy': '#22c55e', 'hold': '#f59e0b', 'sell': '#ef4444'}
            colors.append(color_map.get(recommendation, '#6b7280'))
            
            # 根据置信度设置大小
            sizes.append(20 + confidence * 30)  # 20-50之间
            
            hover_texts.append(
                f"<b>{ticker}</b><br>"
                f"预期收益: {expected_return:.1f}%<br>"
                f"风险评分: {risk_score:.2f}<br>"
                f"投资建议: {recommendation}<br>"
                f"置信度: {confidence:.1%}"
            )
    
    # 创建散点图
    fig = go.Figure()
    
    # 添加象限背景
    fig.add_shape(type="rect", x0=0, y0=0, x1=max(returns) if returns else 100, y1=50,
                  fillcolor="rgba(34, 197, 94, 0.1)", layer="below", line_width=0)
    fig.add_shape(type="rect", x0=min(returns) if returns else -100, y0=0, x1=0, y1=50,
                  fillcolor="rgba(239, 68, 68, 0.1)", layer="below", line_width=0)
    
    fig.add_trace(go.Scatter(
        x=returns,
        y=risks,
        mode='markers',
        marker=dict(
            size=sizes,
            color=colors,
            opacity=0.7,
            line=dict(width=2, color='white')
        ),
        text=tickers,
        hovertemplate='%{customdata}<extra></extra>',
        customdata=hover_texts,
        textposition='middle center',
        textfont=dict(size=10, color='white')
    ))
    
    fig.update_layout(
        title={
            'text': '📊 风险收益分布图',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#374151'}
        },
        xaxis_title='预期收益率 (%)',
        yaxis_title='风险评分 (%)',
        font=dict(color='#374151'),
        plot_bgcolor='rgba(248, 250, 252, 0.8)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=500
    )
    
    # 添加参考线
    fig.add_hline(y=50, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    return fig

def create_confidence_histogram(data: List[Dict[str, Any]], data_type: str = "themes"):
    """创建置信度分布直方图"""
    if not data:
        return None
    
    # 提取置信度数据
    if data_type == "themes":
        confidences = [item.get('confidence_score', 0) for item in data]
        title = '🎯 主题置信度分布'
        x_title = '置信度评分 (1-10)'
    else:
        confidences = [item.get('confidence', 0) for item in data]
        title = '📊 分析置信度分布'
        x_title = '置信度 (0-1)'
    
    # 创建直方图
    fig = go.Figure(data=[go.Histogram(
        x=confidences,
        nbinsx=20,
        marker_color='rgba(59, 130, 246, 0.7)',
        marker_line=dict(color='rgba(59, 130, 246, 1)', width=1),
        opacity=0.8
    )])
    
    fig.update_layout(
        title={
            'text': title,
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#374151'}
        },
        xaxis_title=x_title,
        yaxis_title='频次',
        font=dict(color='#374151'),
        plot_bgcolor='rgba(248, 250, 252, 0.8)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=400
    )
    
    return fig

def display_enhanced_metrics_cards(data: Dict[str, Any]):
    """显示增强版指标卡片"""
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #22c55e15, #22c55e08);
            border: 1px solid #22c55e40;
            border-left: 4px solid #22c55e;
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
        ">
            <h3 style="color: #22c55e; margin: 0;">📊</h3>
            <h2 style="color: #22c55e; margin: 0.5rem 0;">8.5</h2>
            <p style="color: #6b7280; margin: 0;">平均置信度</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #3b82f615, #3b82f608);
            border: 1px solid #3b82f640;
            border-left: 4px solid #3b82f6;
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
        ">
            <h3 style="color: #3b82f6; margin: 0;">🎯</h3>
            <h2 style="color: #3b82f6; margin: 0.5rem 0;">$520</h2>
            <p style="color: #6b7280; margin: 0;">平均目标价</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #f59e0b15, #f59e0b08);
            border: 1px solid #f59e0b40;
            border-left: 4px solid #f59e0b;
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
        ">
            <h3 style="color: #f59e0b; margin: 0;">⚠️</h3>
            <h2 style="color: #f59e0b; margin: 0.5rem 0;">0.35</h2>
            <p style="color: #6b7280; margin: 0;">平均风险评分</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #8b5cf615, #8b5cf608);
            border: 1px solid #8b5cf640;
            border-left: 4px solid #8b5cf6;
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
        ">
            <h3 style="color: #8b5cf6; margin: 0;">🏆</h3>
            <h2 style="color: #8b5cf6; margin: 0.5rem 0;">67%</h2>
            <p style="color: #6b7280; margin: 0;">推荐买入比例</p>
        </div>
        """, unsafe_allow_html=True)

def create_target_price_comparison_chart(companies: List[Dict[str, Any]]):
    """创建目标价位对比图"""
    if not companies:
        return None
    
    # 准备数据
    tickers = []
    current_prices = []
    target_prices = []
    recommendations = []
    
    for company in companies:
        if isinstance(company, dict):
            ticker = company.get('ticker', 'Unknown')
            current = company.get('current_price', 0)
            target = company.get('target_price', 0)
            rec = company.get('recommendation', 'hold')
            
            if current > 0 and target > 0:
                tickers.append(ticker)
                current_prices.append(current)
                target_prices.append(target)
                recommendations.append(rec)
    
    if not tickers:
        return None
    
    # 创建对比图
    fig = go.Figure()
    
    # 当前价格
    fig.add_trace(go.Bar(
        name='当前价格',
        x=tickers,
        y=current_prices,
        marker_color='rgba(107, 114, 128, 0.7)',
        text=[f'${price:.2f}' for price in current_prices],
        textposition='outside'
    ))
    
    # 目标价格
    fig.add_trace(go.Bar(
        name='目标价格',
        x=tickers,
        y=target_prices,
        marker_color='rgba(34, 197, 94, 0.7)',
        text=[f'${price:.2f}' for price in target_prices],
        textposition='outside'
    ))
    
    fig.update_layout(
        title={
            'text': '💰 当前价格 vs 目标价格对比',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#374151'}
        },
        xaxis_title='股票代码',
        yaxis_title='价格 ($)',
        barmode='group',
        font=dict(color='#374151'),
        plot_bgcolor='rgba(248, 250, 252, 0.8)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=500,
        showlegend=True
    )
    
    return fig 