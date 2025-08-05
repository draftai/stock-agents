import asyncio
import json
import os
from datetime import datetime
from pathlib import Path

from .workflow_state import WorkflowState
from .stock_selection_graph import StockSelectionGraph
from ..config.settings import Config

async def run_stock_selection_workflow(
    input_direction: str = "AI",
    config_path: str = None,
    output_dir: str = "./outputs"
) -> WorkflowState:
    """运行完整的选股工作流"""
    
    # 1. 加载配置
    if config_path:
        from ..config.settings import load_config_from_file
        config = load_config_from_file(config_path)
    else:
        config_manager = Config()
        config_manager.validate()
        config = config_manager.config
    
    # 2. 初始化工作流状态
    run_id = f"stock_selection_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    initial_state = WorkflowState(run_id=run_id)
    initial_state.input_direction = input_direction
    
    initial_state.log("Main", f"开始执行选股工作流，输入方向: {input_direction}")
    
    # 3. 构建工作流图
    graph = StockSelectionGraph(config)
    
    # 4. 运行工作流
    print(f"🚀 开始执行选股工作流 (Run ID: {run_id})")
    print(f"📊 输入方向: {input_direction}")
    
    final_state = await graph.run(initial_state)
    
    # 5. 保存结果
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    output_file = output_path / f"{run_id}.json"
    final_state.save_to_file(str(output_file))
    
    # 6. 打印结果摘要
    print("\n" + "="*60)
    print("📈 选股工作流执行完成")
    print("="*60)
    
    print(f"🆔 运行ID: {final_state.run_id}")
    print(f"⏱️  执行时间: {(datetime.now() - final_state.start_time).total_seconds():.2f}秒")
    print(f"📁 结果文件: {output_file}")
    
    # 打印各阶段结果
    if final_state.high_potential_themes:
        print(f"\n🎯 发现主题: {len(final_state.high_potential_themes)} 个")
        for i, theme in enumerate(final_state.high_potential_themes[:3], 1):
            print(f"   {i}. {theme.get('theme_name', 'N/A')} (置信度: {theme.get('confidence_score', 'N/A')})")
    
    if final_state.initial_ticker_pool:
        print(f"\n📊 股票池: {len(final_state.initial_ticker_pool)} 只股票")
        print(f"   示例: {', '.join(final_state.initial_ticker_pool[:10])}")
    
    if final_state.intelligence_dossiers:
        print(f"\n🔍 分析档案: {len(final_state.intelligence_dossiers)} 个")
    
    if final_state.final_tiered_list:
        tiers = final_state.final_tiered_list
        print(f"\n🏆 最终评级:")
        print(f"   核心引擎: {len(tiers.get('Core_Engine', []))} 只")
        print(f"   强竞争者: {len(tiers.get('Strong_Contenders', []))} 只")
        print(f"   观察名单: {len(tiers.get('On_The_Radar', []))} 只")
    
    # 打印错误信息
    if final_state.errors:
        print(f"\n⚠️  错误信息: {len(final_state.errors)} 个")
        for error in final_state.errors[-3:]:  # 只显示最近3个错误
            print(f"   - [{error['agent']}] {error['error']}")
    
    # 打印性能指标
    performance = graph.get_performance_report()
    if performance:
        print(f"\n📊 性能指标:")
        print(f"   总执行时间: {performance.get('total_execution_time', 0):.2f}秒")
        print(f"   完成阶段: {performance.get('stages_completed', 0)} 个")
        print(f"   错误数量: {performance.get('errors_count', 0)} 个")
    
    print("="*60)
    
    return final_state

async def run_single_stage(
    stage_name: str,
    state_file: str = None,
    input_direction: str = "AI"
) -> WorkflowState:
    """运行单个阶段（用于调试）"""
    
    # 加载或创建状态
    if state_file and Path(state_file).exists():
        state = WorkflowState.load_from_file(state_file)
        print(f"📂 从文件加载状态: {state_file}")
    else:
        run_id = f"debug_{stage_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        state = WorkflowState(run_id=run_id)
        state.input_direction = input_direction
        print(f"🆕 创建新状态: {run_id}")
    
    # 加载配置
    config = Config().config
    
    # 构建工作流图
    graph = StockSelectionGraph(config)
    
    # 运行指定阶段
    print(f"🎯 运行阶段: {stage_name}")
    result_state = await graph.run_single_stage(stage_name, state)
    
    # 保存结果
    output_file = f"debug_{stage_name}_{result_state.run_id}.json"
    result_state.save_to_file(output_file)
    print(f"💾 结果保存到: {output_file}")
    
    return result_state

def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="选股Agent系统")
    parser.add_argument("--direction", "-d", default="AI", help="输入方向/关键词")
    parser.add_argument("--config", "-c", help="配置文件路径")
    parser.add_argument("--output", "-o", default="./outputs", help="输出目录")
    parser.add_argument("--stage", "-s", help="运行单个阶段（调试用）")
    parser.add_argument("--state-file", help="状态文件路径（用于单阶段调试）")
    
    args = parser.parse_args()
    
    try:
        if args.stage:
            # 运行单个阶段
            result = asyncio.run(run_single_stage(
                stage_name=args.stage,
                state_file=args.state_file,
                input_direction=args.direction
            ))
        else:
            # 运行完整工作流
            result = asyncio.run(run_stock_selection_workflow(
                input_direction=args.direction,
                config_path=args.config,
                output_dir=args.output
            ))
        
        # 检查是否有严重错误
        if len(result.errors) > 5:
            print("⚠️  检测到多个错误，请检查配置和日志")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"❌ 执行失败: {str(e)}")
        return 1

if __name__ == "__main__":
    exit(main()) 