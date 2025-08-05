import React from 'react';
import { Card, Row, Col, Statistic, Progress, Divider, Typography } from 'antd';
import { 
  WarningOutlined, 
  TrophyOutlined, 
  ThunderboltOutlined,
  SlidersOutlined 
} from '@ant-design/icons';
import { PerformanceSummary } from '../../types';

const { Text } = Typography;

interface RiskMetricsCardProps {
  performance: PerformanceSummary;
}

const RiskMetricsCard: React.FC<RiskMetricsCardProps> = ({ performance }) => {
  // 模拟风险指标计算（实际应从API获取）
  const calculateRiskMetrics = () => {
    const sharpeRatio = performance.sharpe_ratio || 0.75;
    const maxDrawdown = parseFloat(performance.max_drawdown?.replace('%', '') || '12.5');
    const volatility = 18.2; // 年化波动率
    const var95 = 2.3; // 95% VaR
    
    return { sharpeRatio, maxDrawdown, volatility, var95 };
  };

  const riskMetrics = calculateRiskMetrics();

  // 获取风险等级颜色
  const getRiskColor = (value: number, type: 'sharpe' | 'drawdown' | 'volatility') => {
    switch (type) {
      case 'sharpe':
        if (value >= 1) return '#52c41a';
        if (value >= 0.5) return '#faad14';
        return '#ff4d4f';
      case 'drawdown':
        if (value <= 10) return '#52c41a';
        if (value <= 20) return '#faad14';
        return '#ff4d4f';
      case 'volatility':
        if (value <= 15) return '#52c41a';
        if (value <= 25) return '#faad14';
        return '#ff4d4f';
      default:
        return '#1890ff';
    }
  };

  // 获取风险等级文本
  const getRiskLevel = (value: number, type: 'sharpe' | 'drawdown' | 'volatility') => {
    switch (type) {
      case 'sharpe':
        if (value >= 1) return '优秀';
        if (value >= 0.5) return '良好';
        return '需改进';
      case 'drawdown':
        if (value <= 10) return '低风险';
        if (value <= 20) return '中等风险';
        return '高风险';
      case 'volatility':
        if (value <= 15) return '稳定';
        if (value <= 25) return '适中';
        return '波动大';
      default:
        return '';
    }
  };

  return (
    <Card 
      title={
        <span>
          <SlidersOutlined style={{ marginRight: 8, color: '#1890ff' }} />
          风险指标
        </span>
      }
      className="risk-metrics-card"
      style={{ height: 400 }}
    >
      <Row gutter={[0, 24]}>
        {/* 夏普比率 */}
        <Col span={24}>
          <Statistic
            title={
              <span>
                <TrophyOutlined style={{ marginRight: 4, color: '#1890ff' }} />
                夏普比率
              </span>
            }
            value={riskMetrics.sharpeRatio}
            precision={2}
            valueStyle={{ 
              color: getRiskColor(riskMetrics.sharpeRatio, 'sharpe'),
              fontSize: '20px' 
            }}
          />
          <Text type="secondary" style={{ fontSize: '12px' }}>
            {getRiskLevel(riskMetrics.sharpeRatio, 'sharpe')} • 风险调整收益
          </Text>
          <Progress
            percent={(riskMetrics.sharpeRatio / 2) * 100}
            strokeColor={getRiskColor(riskMetrics.sharpeRatio, 'sharpe')}
            showInfo={false}
            size="small"
            style={{ marginTop: 8 }}
          />
        </Col>

        <Divider style={{ margin: '12px 0' }} />

        {/* 最大回撤 */}
        <Col span={24}>
          <Statistic
            title={
              <span>
                <WarningOutlined style={{ marginRight: 4, color: '#ff4d4f' }} />
                最大回撤
              </span>
            }
            value={riskMetrics.maxDrawdown}
            precision={1}
            suffix="%"
            valueStyle={{ 
              color: getRiskColor(riskMetrics.maxDrawdown, 'drawdown'),
              fontSize: '20px' 
            }}
          />
          <Text type="secondary" style={{ fontSize: '12px' }}>
            {getRiskLevel(riskMetrics.maxDrawdown, 'drawdown')} • 历史最大亏损
          </Text>
          <Progress
            percent={Math.min((riskMetrics.maxDrawdown / 30) * 100, 100)}
            strokeColor={getRiskColor(riskMetrics.maxDrawdown, 'drawdown')}
            showInfo={false}
            size="small"
            style={{ marginTop: 8 }}
          />
        </Col>

        <Divider style={{ margin: '12px 0' }} />

        {/* 波动率 */}
        <Col span={24}>
          <Statistic
            title={
              <span>
                <ThunderboltOutlined style={{ marginRight: 4, color: '#faad14' }} />
                年化波动率
              </span>
            }
            value={riskMetrics.volatility}
            precision={1}
            suffix="%"
            valueStyle={{ 
              color: getRiskColor(riskMetrics.volatility, 'volatility'),
              fontSize: '20px' 
            }}
          />
          <Text type="secondary" style={{ fontSize: '12px' }}>
            {getRiskLevel(riskMetrics.volatility, 'volatility')} • 收益波动程度
          </Text>
          <Progress
            percent={Math.min((riskMetrics.volatility / 40) * 100, 100)}
            strokeColor={getRiskColor(riskMetrics.volatility, 'volatility')}
            showInfo={false}
            size="small"
            style={{ marginTop: 8 }}
          />
        </Col>
      </Row>

      {/* 风险提示 */}
      <div 
        style={{ 
          marginTop: 24,
          padding: '12px',
          backgroundColor: '#f6f9ff',
          borderRadius: '6px',
          border: '1px solid #e6f4ff'
        }}
      >
        <Text style={{ fontSize: '12px', color: '#666' }}>
          💡 <strong>风险提示：</strong>
          {riskMetrics.sharpeRatio < 0.5 && '建议优化投资策略以提高风险调整收益。'}
          {riskMetrics.maxDrawdown > 20 && '回撤较大，建议加强风险控制。'}
          {riskMetrics.volatility > 25 && '波动性较高，适合风险承受能力强的投资者。'}
          {riskMetrics.sharpeRatio >= 0.5 && riskMetrics.maxDrawdown <= 20 && riskMetrics.volatility <= 25 && 
           '当前风险水平适中，投资表现良好。'}
        </Text>
      </div>
    </Card>
  );
};

export default RiskMetricsCard; 