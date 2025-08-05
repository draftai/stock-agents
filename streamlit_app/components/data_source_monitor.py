import streamlit as st
import asyncio
from typing import Dict, List, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class DataSourceMonitor:
    """数据源状态监控组件"""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.last_check_time = None
        self.source_status = {}
    
    def render_data_source_status(self):
        """渲染数据源状态面板"""
        st.markdown("### 📊 数据源状态监控")
        
        # 检查按钮
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            if st.button("🔄 检查状态", key="check_data_sources"):
                self._check_all_data_sources()
        
        with col2:
            auto_refresh = st.checkbox("自动刷新", value=False)
        
        with col3:
            if self.last_check_time:
                st.caption(f"上次检查: {self.last_check_time.strftime('%H:%M:%S')}")
        
        # 自动刷新逻辑
        if auto_refresh:
            import time
            time.sleep(30)  # 30秒刷新
            st.rerun()
        
        # 显示状态
        self._render_status_cards()
        
        # 显示统计信息
        self._render_statistics()
    
    def _check_all_data_sources(self):
        """检查所有数据源状态"""
        try:
            # 检查各类数据源
            self.source_status = {}
            
            # 检查全球数据源
            self._check_global_sources()
            
            # 检查中国数据源  
            self._check_china_sources()
            
            # 检查新闻数据源
            self._check_news_sources()
            
            self.last_check_time = datetime.now()
            
        except Exception as e:
            st.error(f"数据源检查失败: {e}")
    
    def _check_global_sources(self):
        """检查全球数据源"""
        global_sources = ["finnhub", "yahoo_finance", "alpha_vantage"]
        
        for source in global_sources:
            try:
                is_available = self.data_manager.config["api_keys"].get(source)
                
                if source == "finnhub" and is_available:
                    # 测试FinnHub连接
                    status = self._test_finnhub_connection()
                elif source == "yahoo_finance":
                    # Yahoo Finance不需要API Key，测试导入
                    status = self._test_yfinance_import()
                elif source == "alpha_vantage" and is_available:
                    # 测试Alpha Vantage连接
                    status = self._test_alpha_vantage_connection()
                else:
                    status = {"available": False, "reason": "API Key未配置"}
                
                self.source_status[source] = status
                
            except Exception as e:
                self.source_status[source] = {
                    "available": False,
                    "reason": f"检查失败: {str(e)}"
                }
    
    def _check_china_sources(self):
        """检查中国数据源"""
        china_sources = ["tushare", "akshare", "baostock"]
        
        for source in china_sources:
            try:
                if source == "tushare":
                    status = self._test_tushare_connection()
                elif source == "akshare":
                    status = self._test_akshare_import()
                elif source == "baostock":
                    status = self._test_baostock_import()
                else:
                    status = {"available": False, "reason": "未知数据源"}
                
                self.source_status[source] = status
                
            except Exception as e:
                self.source_status[source] = {
                    "available": False,
                    "reason": f"检查失败: {str(e)}"
                }
    
    def _check_news_sources(self):
        """检查新闻数据源"""
        news_sources = ["news_api", "reddit", "duckduckgo"]
        
        for source in news_sources:
            try:
                if source == "news_api":
                    api_key = self.data_manager.config["api_keys"].get("news_api")
                    status = {"available": bool(api_key), "reason": "API Key检查"}
                elif source == "reddit":
                    client_id = self.data_manager.config["api_keys"].get("reddit_client_id")
                    status = {"available": bool(client_id), "reason": "Client ID检查"}
                elif source == "duckduckgo":
                    status = self._test_duckduckgo_import()
                else:
                    status = {"available": False, "reason": "未知新闻源"}
                
                self.source_status[source] = status
                
            except Exception as e:
                self.source_status[source] = {
                    "available": False,
                    "reason": f"检查失败: {str(e)}"
                }
    
    def _test_finnhub_connection(self) -> Dict[str, Any]:
        """测试FinnHub连接"""
        try:
            import finnhub
            api_key = self.data_manager.config["api_keys"]["finnhub"]
            if not api_key:
                return {"available": False, "reason": "API Key未设置"}
            
            client = finnhub.Client(api_key=api_key)
            # 简单测试调用
            client.quote("AAPL")
            
            return {
                "available": True,
                "reason": "连接正常",
                "last_test": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"available": False, "reason": f"连接失败: {str(e)}"}
    
    def _test_yfinance_import(self) -> Dict[str, Any]:
        """测试Yahoo Finance导入"""
        try:
            import yfinance as yf
            # 简单测试
            ticker = yf.Ticker("AAPL")
            info = ticker.info
            
            return {
                "available": True,
                "reason": "模块可用",
                "last_test": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"available": False, "reason": f"导入失败: {str(e)}"}
    
    def _test_tushare_connection(self) -> Dict[str, Any]:
        """测试Tushare连接"""
        try:
            api_key = self.data_manager.config["api_keys"].get("tushare")
            if not api_key:
                return {"available": False, "reason": "API Key未设置"}
            
            import tushare as ts
            ts.set_token(api_key)
            
            # 简单测试调用
            pro = ts.pro_api()
            df = pro.stock_basic(exchange='', list_status='L', fields='ts_code,symbol,name')
            
            return {
                "available": True,
                "reason": "连接正常",
                "data_count": len(df) if df is not None else 0,
                "last_test": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"available": False, "reason": f"连接失败: {str(e)}"}
    
    def _test_akshare_import(self) -> Dict[str, Any]:
        """测试AKShare导入"""
        try:
            import akshare as ak
            # 简单测试
            data = ak.stock_zh_a_spot_em()
            
            return {
                "available": True,
                "reason": "模块可用",
                "data_count": len(data) if data is not None else 0,
                "last_test": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"available": False, "reason": f"导入失败: {str(e)}"}
    
    def _test_duckduckgo_import(self) -> Dict[str, Any]:
        """测试DuckDuckGo搜索"""
        try:
            from duckduckgo_search import DDGS
            
            return {
                "available": True,
                "reason": "模块可用",
                "last_test": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"available": False, "reason": f"导入失败: {str(e)}"}
    
    def _render_status_cards(self):
        """渲染状态卡片"""
        if not self.source_status:
            st.info("点击'检查状态'按钮查看数据源状态")
            return
        
        # 按类别分组显示
        categories = {
            "🌐 全球数据源": ["finnhub", "yahoo_finance", "alpha_vantage"],
            "🇨🇳 中国数据源": ["tushare", "akshare", "baostock"],
            "📰 新闻数据源": ["news_api", "reddit", "duckduckgo"]
        }
        
        for category_name, sources in categories.items():
            st.markdown(f"#### {category_name}")
            
            cols = st.columns(len(sources))
            
            for i, source in enumerate(sources):
                if source in self.source_status:
                    status = self.source_status[source]
                    
                    with cols[i]:
                        # 状态颜色
                        if status["available"]:
                            color = "🟢"
                            status_text = "正常"
                        else:
                            color = "🔴"
                            status_text = "异常"
                        
                        st.markdown(f"""
                        <div style="
                            border: 1px solid #ddd;
                            border-radius: 8px;
                            padding: 10px;
                            margin: 5px 0;
                            text-align: center;
                        ">
                            <h5>{color} {source.upper()}</h5>
                            <p><strong>状态:</strong> {status_text}</p>
                            <p><small>{status.get('reason', 'N/A')}</small></p>
                        </div>
                        """, unsafe_allow_html=True)
    
    def _render_statistics(self):
        """渲染统计信息"""
        if not self.source_status:
            return
        
        st.markdown("#### 📈 统计概览")
        
        total_sources = len(self.source_status)
        available_sources = sum(1 for status in self.source_status.values() if status["available"])
        unavailable_sources = total_sources - available_sources
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("总数据源", total_sources)
        
        with col2:
            st.metric("可用数据源", available_sources, delta=None)
        
        with col3:
            st.metric("不可用数据源", unavailable_sources, delta=None)
        
        with col4:
            availability_rate = (available_sources / total_sources * 100) if total_sources > 0 else 0
            st.metric("可用率", f"{availability_rate:.1f}%")
        
        # 详细状态表
        if st.expander("📋 详细状态", expanded=False):
            status_data = []
            for source, status in self.source_status.items():
                status_data.append({
                    "数据源": source,
                    "状态": "✅ 可用" if status["available"] else "❌ 不可用",
                    "说明": status.get("reason", "N/A"),
                    "最后检查": status.get("last_test", "N/A")
                })
            
            import pandas as pd
            df = pd.DataFrame(status_data)
            st.dataframe(df, use_container_width=True, hide_index=True)

def render_data_source_sidebar(data_manager):
    """在侧边栏渲染数据源监控"""
    with st.sidebar:
        st.markdown("---")
        monitor = DataSourceMonitor(data_manager)
        
        with st.expander("📊 数据源监控", expanded=False):
            monitor.render_data_source_status() 