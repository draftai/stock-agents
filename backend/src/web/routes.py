# src/web/routes.py

from flask import Blueprint, render_template, request, jsonify
from src.trade_analyzer import EnhancedTradeAnalyzer
from src.enhanced_ai_analyzer import EnhancedAIAnalyzer
from src.data_models import Trade

bp = Blueprint('main', __name__)

trade_analyzer_instance = EnhancedTradeAnalyzer()
ai_analyzer_instance = EnhancedAIAnalyzer()

def get_completed_trades():
    """从数据库加载已完成的交易。"""
    print("从数据库加载交易历史数据...")
    return trade_analyzer_instance.load_all_trades()

@bp.route('/')
def index():
    """主仪表板页面视图函数。"""
    print("服务主页...")
    completed_trades = get_completed_trades()
    
    if not completed_trades:
        return render_template('index.html', summary={}, trades=[], no_data=True, error_message="找不到交易数据。请先运行数据同步任务。")

    performance_summary = trade_analyzer_instance.calculate_performance_summary(completed_trades)
    trades_dict = [trade.to_dict() for trade in completed_trades]
    sorted_trades = sorted(trades_dict, key=lambda x: x['pnl'], reverse=True)
    
    return render_template(
        'index.html', 
        summary=performance_summary, 
        trades=sorted_trades
    )

@bp.route('/api/analyze_trade', methods=['POST'])
def analyze_trade_api():
    """用于对单笔交易进行 AI 分析的 API 端点。"""
    trade_data = request.json
    if not trade_data:
        return jsonify({"error": "无效请求。未提供交易数据。"}), 400

    print(f"收到分析交易的请求: {trade_data.get('description')}")

    try:
        trade_to_analyze = Trade(**trade_data)
    except TypeError as e:
        print(f"将字典转换为Trade对象时出错: {e}")
        return jsonify({"error": "请求数据格式与Trade模型不匹配。"}), 400

    all_completed_trades = get_completed_trades()

    try:
        if not ai_analyzer_instance or not ai_analyzer_instance.llm_client:
             return jsonify({"error": "AI 分析器不可用。请检查 LLM API 密钥是否已设置。"}), 500
             
        report = ai_analyzer_instance.analyze_trade(trade_to_analyze, all_completed_trades)
        return jsonify(report)
    except Exception as e:
        print(f"AI 分析过程中发生错误: {e}")
        return jsonify({"error": "服务器发生意外错误。"}), 500