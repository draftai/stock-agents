// 交易相关类型定义
export interface Trade {
  id?: string;
  code: string;
  stock_name: string;
  instrument_type: 'STOCK' | 'OPTION' | 'FUTURE' | 'WARRANT';
  description: string;
  pnl: number;
  pnl_percent: string;
  holding_days: number;
  open_date: string;
  close_date: string;
  quantity?: number;
  avg_price?: number;
}

// 性能摘要类型
export interface PerformanceSummary {
  total_trades: number;
  total_pnl: number;
  cumulative_return: string;
  win_rate: string;
  profit_loss_ratio: string;
  avg_holding_days: number;
  max_drawdown?: string;
  sharpe_ratio?: number;
  winning_trades: number;
  losing_trades: number;
}

// AI分析报告类型
export interface AIAnalysisReport {
  one_sentence_summary: string;
  detailed_analysis: Array<{
    dimension: string;
    finding: string;
  }>;
  behavioral_analysis?: string;
  fundamental_analysis?: string;
  technical_analysis?: string;
}

// API响应类型
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

// 仪表板数据类型
export interface DashboardData {
  status: string;
  overview: {
    total_trades: number;
    total_pnl: number;
    win_rate: string;
    cumulative_return: string;
  };
  performance: PerformanceSummary;
  recent_trades?: Trade[];
  sync_status?: {
    last_sync: string;
    total_trades: number;
    status: string;
  };
}

// 图表数据类型
export interface ChartData {
  date: string;
  value: number;
  cumulative_return?: number;
  drawdown?: number;
}

// 风险指标类型
export interface RiskMetrics {
  max_drawdown: number;
  volatility: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  var_95: number;
  beta?: number;
  alpha?: number;
}

// 主题配置类型
export type ThemeMode = 'light' | 'dark' | 'auto';

// 组件通用props类型
export interface BaseComponentProps {
  className?: string;
  style?: React.CSSProperties;
  children?: React.ReactNode;
}

// 增强版投资分析相关类型定义

// 主题发现结果
export interface InvestmentTheme {
  theme_name: string;
  theme_description: string;
  confidence_score: number; // 1-10
  market_size: string;
  growth_rate: string;
  risk_level: 'low' | 'medium' | 'high';
  key_drivers: string[];
  key_catalysts: string[];
  example_tickers: string[];
}

// 公司分析结果
export interface CompanyAnalysis {
  ticker: string;
  company_name: string;
  current_price: number;
  target_price: number;
  recommendation: 'buy' | 'hold' | 'sell';
  confidence: number; // 0-1
  overall_rating: number; // 1-10
  fundamental_analysis: {
    financial_health: string;
    growth_potential: string;
    valuation: string;
    pe_ratio: number;
    pb_ratio: number;
    peg_ratio: number;
  };
  technical_analysis: {
    trend_direction: string;
    support_resistance: string;
    momentum: string;
    trading_signal: 'buy' | 'sell' | 'watch';
    technical_rating: number;
  };
  sentiment_analysis: {
    overall_sentiment: 'positive' | 'negative' | 'neutral';
    sentiment_score: number;
    news_count: number;
  };
  key_risks: string[];
  key_opportunities: string[];
}

// Bull/Bear 辩论结果
export interface DebateResult {
  ticker: string;
  bull_case_summary: string;
  bull_target_price: number;
  bull_confidence: number;
  bear_case_summary: string;
  bear_target_price: number;
  bear_risk_probability: number;
}

// 分层评级结果
export interface TieredRating {
  ticker: string;
  rating: string;
  confidence: number;
  target_price: number;
  investment_action: 'buy' | 'hold' | 'sell';
  tier_classification: 'Tier 1' | 'Tier 2' | 'Tier 3' | 'Tier 4' | 'Tier 5';
  reason: string;
  risk_score: number; // 0-1
}

// 最终评级数据结构
export interface FinalRatingData {
  tiers: {
    tier_1: TieredRating[];
    tier_2: TieredRating[];
    tier_3: TieredRating[];
    tier_4: TieredRating[];
    tier_5: TieredRating[];
  };
  bull_cases: Record<string, string>;
  bear_cases: Record<string, string>;
  final_recommendations: Record<string, {
    final_rating: number;
    final_target_price: number;
    tier_classification: string;
    investment_action: string;
    confidence: number;
    risk_score: number;
  }>;
}

// 供应链分析结果
export interface SupplyChainAnalysis {
  theme_supply_chains: Array<{
    theme_name: string;
    market_size: string;
    chain_segments: Array<{
      segment_name: string;
      market_share: string;
      growth_rate: string;
      key_players: Array<{
        company_name: string;
        ticker: string;
        market_cap: string;
        revenue: string;
        market_position: string;
      }>;
    }>;
  }>;
  initial_ticker_pool: string[];
  market_distribution: {
    a_share_count: number;
    hk_share_count: number;
    us_share_count: number;
  };
} 