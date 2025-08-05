import streamlit as st
import sys
import os

# 添加路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from core.dynamic_pages import page_manager

# 使用动态页面管理器渲染投资组合页面
page_manager.render_dynamic_portfolio_page() 