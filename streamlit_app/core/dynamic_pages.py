"""
动态页面管理系统 - 替换写死的页面内容
"""

import streamlit as st
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class DynamicPageManager:
    """动态页面管理器"""
    
    def __init__(self):
        self.page_cache = {}
    
    def render_dynamic_stock_pool(self, workflow_state=None):
        """动态渲染分层股票池页面"""
        st.title("🏆 分层股票池 (Tiered Stock List)")
        
        if workflow_state and workflow_state.final_tiered_list:
            # 使用实际数据
            self._render_real_stock_pool(workflow_state.final_tiered_list)
        else:
            # 检查会话状态
            if 'workflow_state' in st.session_state and st.session_state.workflow_state:
                state = st.session_state.workflow_state
                if state.final_tiered_list:
                    self._render_real_stock_pool(state.final_tiered_list)
                    return
            
            # 显示空状态或示例数据
            self._render_empty_stock_pool()
    
    def _render_real_stock_pool(self, tiered_list: Dict):
        """渲染真实的股票池数据"""
        st.success(f"📊 基于最新分析结果，更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        tier_names = {
            'tier_1': '🌟 Tier 1 - 强烈推荐',
            'tier_2': '⭐ Tier 2 - 推荐',
            'tier_3': '📊 Tier 3 - 中性',
            'tier_4': '⚠️ Tier 4 - 观望',
            'tier_5': '❌ Tier 5 - 回避'
        }
        
        tier_colors = {
            'tier_1': '#51cf66',
            'tier_2': '#74c0fc',
            'tier_3': '#ffd43b',
            'tier_4': '#ff8cc8',
            'tier_5': '#ff6b6b'
        }
        
        # 统计信息
        total_stocks = sum(len(stocks) if stocks else 0 for stocks in tiered_list.values())
        st.info(f"📈 总计 {total_stocks} 只股票已完成分层评级")
        
        # 显示各层级
        for tier_key, stocks in tiered_list.items():
            if stocks and len(stocks) > 0:
                tier_name = tier_names.get(tier_key, tier_key)
                tier_color = tier_colors.get(tier_key, '#ffd43b')
                
                st.markdown(f"""
                <div style="background: linear-gradient(90deg, {tier_color}20, {tier_color}10); 
                           padding: 1rem; border-radius: 10px; border-left: 4px solid {tier_color}; margin: 1rem 0;">
                    <h3 style="color: {tier_color}; margin: 0;">{tier_name} ({len(stocks)} 只股票)</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # 创建表格数据
                for stock in stocks:
                    col1, col2, col3, col4 = st.columns([2, 2, 1, 3])
                    
                    with col1:
                        st.markdown(f"**📈 {stock.get('ticker', 'N/A')}**")
                    
                    with col2:
                        rating = stock.get('rating', 'N/A')
                        st.markdown(f"评级: **{rating}**")
                    
                    with col3:
                        confidence = stock.get('confidence', 'N/A')
                        st.markdown(f"置信度: **{confidence}**")
                    
                    with col4:
                        reason = stock.get('reason', '暂无说明')
                        st.markdown(f"理由: {reason}")
                    
                    st.divider()
    
    def _render_empty_stock_pool(self):
        """渲染空状态的股票池"""
        st.info("📊 暂无分层股票池数据")
        st.markdown("### 🔄 获取数据")
        st.markdown("请先在主页面运行完整分析，生成分层股票池数据。")
        
        if st.button("🚀 前往主页面", use_container_width=True):
            st.switch_page("app.py")
        
        # 显示示例数据
        with st.expander("📋 查看示例数据格式"):
            example_data = {
                "tier_1": [
                    {"ticker": "NVDA", "rating": "强烈推荐", "confidence": 9.2, "reason": "AI芯片龙头，业绩持续超预期"}
                ],
                "tier_2": [
                    {"ticker": "MSFT", "rating": "推荐", "confidence": 8.5, "reason": "云计算业务增长强劲"}
                ],
                "tier_3": [
                    {"ticker": "GOOGL", "rating": "中性", "confidence": 7.0, "reason": "搜索业务稳定，AI发展潜力"}
                ]
            }
            st.json(example_data)
    
    def render_dynamic_portfolio_page(self, workflow_state=None):
        """动态渲染投资组合页面"""
        st.title("💼 智能投资组合")
        
        if workflow_state and workflow_state.final_tiered_list:
            self._render_portfolio_analysis(workflow_state)
        else:
            if 'workflow_state' in st.session_state and st.session_state.workflow_state:
                self._render_portfolio_analysis(st.session_state.workflow_state)
            else:
                self._render_empty_portfolio()
    
    def _render_portfolio_analysis(self, state):
        """渲染投资组合分析"""
        tiers = state.final_tiered_list
        
        # 投资组合建议
        st.markdown("### 🎯 投资组合建议")
        
        tier1_stocks = tiers.get('tier_1', [])
        tier2_stocks = tiers.get('tier_2', [])
        tier3_stocks = tiers.get('tier_3', [])
        
        if tier1_stocks:
            st.markdown("#### 🌟 核心持仓 (建议权重: 40-50%)")
            for stock in tier1_stocks:
                st.markdown(f"- **{stock.get('ticker')}**: {stock.get('reason', '')}")
        
        if tier2_stocks:
            st.markdown("#### ⭐ 卫星持仓 (建议权重: 30-40%)")
            for stock in tier2_stocks[:3]:  # 显示前3只
                st.markdown(f"- **{stock.get('ticker')}**: {stock.get('reason', '')}")
        
        if tier3_stocks:
            st.markdown("#### 📊 观察名单 (建议权重: 10-20%)")
            for stock in tier3_stocks[:2]:  # 显示前2只
                st.markdown(f"- **{stock.get('ticker')}**: {stock.get('reason', '')}")
        
        # 风险提示
        st.markdown("### ⚠️ 风险提示")
        st.warning("""
        - 以上建议仅供参考，不构成投资建议
        - 请根据个人风险承受能力调整投资比例
        - 建议定期重新评估和调整投资组合
        - 投资有风险，入市需谨慎
        """)
    
    def _render_empty_portfolio(self):
        """渲染空的投资组合页面"""
        st.info("💼 暂无投资组合数据")
        st.markdown("请先运行股票分析以生成投资组合建议。")
        
        # 显示投资组合构建原则
        st.markdown("### 📚 投资组合构建原则")
        st.markdown("""
        1. **分散投资**: 不要把所有鸡蛋放在一个篮子里
        2. **风险控制**: 根据风险承受能力配置资产
        3. **定期调整**: 根据市场变化调整持仓
        4. **长期投资**: 坚持价值投资理念
        """)
    
    def render_dynamic_analysis_page(self, workflow_state=None):
        """动态渲染分析页面"""
        st.title("📊 深度分析报告")
        
        if workflow_state:
            state = workflow_state
        elif 'workflow_state' in st.session_state:
            state = st.session_state.workflow_state
        else:
            state = None
        
        if state:
            self._render_analysis_report(state)
        else:
            self._render_empty_analysis()
    
    def _render_analysis_report(self, state):
        """渲染分析报告"""
        # 执行摘要
        st.markdown("### 📋 执行摘要")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            theme_count = len(state.high_potential_themes)
            st.metric("发现主题", f"{theme_count} 个")
        
        with col2:
            stock_count = len(state.initial_ticker_pool)
            st.metric("分析股票", f"{stock_count} 只")
        
        with col3:
            dossier_count = len(state.intelligence_dossiers)
            st.metric("深度分析", f"{dossier_count} 只")
        
        with col4:
            if state.final_tiered_list:
                rated_count = sum(len(stocks) for stocks in state.final_tiered_list.values())
                st.metric("完成评级", f"{rated_count} 只")
            else:
                st.metric("完成评级", "0 只")
        
        # 主题分析
        if state.high_potential_themes:
            st.markdown("### 🎯 主题分析")
            
            themes_df = pd.DataFrame(state.high_potential_themes)
            if not themes_df.empty:
                # 按置信度排序
                themes_df = themes_df.sort_values('confidence_score', ascending=False)
                
                # 显示图表
                st.bar_chart(themes_df.set_index('theme_name')['confidence_score'])
                
                # 显示详细表格
                st.dataframe(
                    themes_df[['theme_name', 'confidence_score', 'market_size', 'growth_potential']],
                    use_container_width=True
                )
        
        # Bull/Bear分析
        if state.bull_cases and state.bear_cases:
            st.markdown("### 🐂🐻 多空观点对比")
            
            for ticker in list(state.bull_cases.keys())[:5]:  # 显示前5只
                with st.expander(f"📈 {ticker} 多空分析"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### 🐂 多头观点")
                        st.markdown(state.bull_cases.get(ticker, "暂无"))
                    
                    with col2:
                        st.markdown("#### 🐻 空头观点")
                        st.markdown(state.bear_cases.get(ticker, "暂无"))
    
    def _render_empty_analysis(self):
        """渲染空的分析页面"""
        st.info("📊 暂无分析数据")
        st.markdown("请先运行完整分析以生成深度分析报告。")
        
        # 显示分析框架
        st.markdown("### 🔍 分析框架")
        st.markdown("""
        我们的分析框架包括以下几个维度：
        
        1. **主题发现**: 基于市场趋势识别投资主题
        2. **供应链分析**: 深入挖掘产业链相关公司
        3. **多维分析**: 基本面、技术面、情绪面综合评估
        4. **智能评级**: AI辩论式分层评级系统
        """)

# 全局页面管理器实例
page_manager = DynamicPageManager() 