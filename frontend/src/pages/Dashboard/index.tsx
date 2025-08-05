import React, { useState, useEffect } from 'react';
import { 
  Row, 
  Col, 
  Card, 
  Statistic, 
  Spin, 
  Alert, 
  Typography, 
  Space,
  Button,
  Tag
} from 'antd';
import { 
  DollarOutlined, 
  TrophyOutlined, 
  PercentageOutlined,
  CalendarOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined,
  ReloadOutlined
} from '@ant-design/icons';
import PerformanceChart from '../../components/Charts/PerformanceChart';
import RecentTradesTable from '../../components/Tables/RecentTradesTable';
import RiskMetricsCard from '../../components/Cards/RiskMetricsCard';
import { DashboardData, PerformanceSummary } from '../../types';
import ApiService from '../../services/api';
import './style.css';

const { Title, Text } = Typography;

const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);

  // 加载仪表板数据
  const loadDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await ApiService.getDashboardData();
      setDashboardData(data);
    } catch (err) {
      setError('加载数据失败，请稍后重试');
      console.error('Dashboard data loading error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  // 格式化数字显示
  const formatNumber = (value: number, decimals: number = 2): string => {
    return new Intl.NumberFormat('zh-CN', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    }).format(value);
  };

  // 获取盈亏状态
  const getPnLStatus = (value: number) => {
    if (value > 0) return { color: '#52c41a', icon: <ArrowUpOutlined /> };
    if (value < 0) return { color: '#ff4d4f', icon: <ArrowDownOutlined /> };
    return { color: '#666', icon: null };
  };

  if (loading) {
    return (
      <div className="dashboard-loading">
        <Spin size="large" />
        <Text style={{ marginTop: 16, display: 'block' }}>正在加载数据...</Text>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard-error">
        <Alert
          message="数据加载失败"
          description={error}
          type="error"
          showIcon
          action={
            <Button 
              size="small" 
              type="primary" 
              onClick={loadDashboardData}
              icon={<ReloadOutlined />}
            >
              重试
            </Button>
          }
        />
      </div>
    );
  }

  if (!dashboardData) {
    return (
      <div className="dashboard-no-data">
        <Alert
          message="暂无数据"
          description="请先同步交易数据"
          type="info"
          showIcon
        />
      </div>
    );
  }

  const { overview, performance } = dashboardData;
  const totalPnLStatus = getPnLStatus(overview.total_pnl);

  return (
    <div className="dashboard-container">
      {/* 页面标题 */}
      <div className="dashboard-header">
        <Title level={2}>投资仪表板</Title>
        <Space>
          <Tag color="blue">数据同步时间: {dashboardData.sync_status?.last_sync || '未知'}</Tag>
          <Button 
            type="primary" 
            icon={<ReloadOutlined />}
            onClick={loadDashboardData}
          >
            刷新数据
          </Button>
        </Space>
      </div>

      {/* 核心指标卡片 */}
      <Row gutter={[24, 24]} className="metrics-row">
        <Col xs={24} sm={12} lg={6}>
          <Card className="metric-card">
            <Statistic
              title="总盈亏"
              value={overview.total_pnl}
              precision={2}
              valueStyle={{ color: totalPnLStatus.color, fontSize: '28px' }}
              prefix={<DollarOutlined />}
              suffix="¥"
            />
            <div className="metric-subtitle">
              <Text type="secondary">累计收益率: {overview.cumulative_return}</Text>
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className="metric-card">
            <Statistic
              title="胜率"
              value={parseFloat(overview.win_rate.replace('%', ''))}
              precision={1}
              valueStyle={{ color: '#1890ff', fontSize: '28px' }}
              prefix={<TrophyOutlined />}
              suffix="%"
            />
            <div className="metric-subtitle">
              <Text type="secondary">
                胜{performance.winning_trades}笔 / 负{performance.losing_trades}笔
              </Text>
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className="metric-card">
            <Statistic
              title="盈亏比"
              value={performance.profit_loss_ratio}
              valueStyle={{ color: '#52c41a', fontSize: '28px' }}
              prefix={<PercentageOutlined />}
            />
            <div className="metric-subtitle">
              <Text type="secondary">平均盈利/平均亏损</Text>
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className="metric-card">
            <Statistic
              title="平均持仓天数"
              value={performance.avg_holding_days}
              precision={1}
              valueStyle={{ color: '#722ed1', fontSize: '28px' }}
              prefix={<CalendarOutlined />}
              suffix="天"
            />
            <div className="metric-subtitle">
              <Text type="secondary">总交易数: {overview.total_trades}</Text>
            </div>
          </Card>
        </Col>
      </Row>

      {/* 图表和数据区域 */}
      <Row gutter={[24, 24]} className="charts-row">
        <Col xs={24} lg={16}>
          <Card title="投资表现趋势" className="chart-card">
            <PerformanceChart data={performance} />
          </Card>
        </Col>

        <Col xs={24} lg={8}>
          <RiskMetricsCard performance={performance} />
        </Col>
      </Row>

      {/* 最近交易 */}
      <Row gutter={[24, 24]} className="recent-trades-row">
        <Col span={24}>
          <Card 
            title="最近交易" 
            extra={
              <Button type="link" onClick={() => window.location.href = '/trades'}>
                查看全部
              </Button>
            }
            className="recent-trades-card"
          >
            <RecentTradesTable trades={dashboardData.recent_trades || []} />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard; 