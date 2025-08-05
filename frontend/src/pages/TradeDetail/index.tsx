import React from 'react';
import { Card, Typography, Button, Space, Tag, message } from 'antd';
import { ArrowLeftOutlined, RobotOutlined } from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';

const { Title, Text } = Typography;

const TradeDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  // 模拟交易数据（实际应从API获取）
  const mockTrade = {
    id: id,
    code: 'HK.00700',
    stock_name: '腾讯控股',
    instrument_type: 'STOCK',
    description: '腾讯控股',
    pnl: 5600.00,
    pnl_percent: '+12.5%',
    holding_days: 45,
    open_date: '2024-10-01',
    close_date: '2024-11-15',
    quantity: 100,
    avg_price: 350.00,
  };

  const handleAIAnalysis = () => {
    message.info('AI分析功能开发中...');
  };

  const getPnLColor = (pnl: number) => {
    return pnl > 0 ? '#52c41a' : pnl < 0 ? '#ff4d4f' : '#666';
  };

  return (
    <div style={{ padding: 24, background: '#f5f5f5', minHeight: 'calc(100vh - 64px)' }}>
      <div style={{ marginBottom: 24 }}>
        <Space>
          <Button 
            icon={<ArrowLeftOutlined />} 
            onClick={() => navigate(-1)}
          >
            返回
          </Button>
          <Title level={2} style={{ margin: 0 }}>交易详情</Title>
        </Space>
      </div>

      <Card style={{ borderRadius: 8, marginBottom: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            <Title level={3} style={{ margin: 0, marginBottom: 8 }}>
              {mockTrade.stock_name}
            </Title>
            <Space>
              <Text type="secondary">{mockTrade.code}</Text>
              <Tag color="blue">股票</Tag>
            </Space>
          </div>
          <Space direction="vertical" align="end">
            <Text style={{ 
              fontSize: 24, 
              fontWeight: 600, 
              color: getPnLColor(mockTrade.pnl) 
            }}>
              ¥{mockTrade.pnl.toLocaleString()}
            </Text>
            <Text style={{ 
              fontSize: 16, 
              color: getPnLColor(mockTrade.pnl) 
            }}>
              {mockTrade.pnl_percent}
            </Text>
          </Space>
        </div>

        <div style={{ 
          marginTop: 24, 
          padding: 16, 
          background: '#fafafa', 
          borderRadius: 6 
        }}>
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', 
            gap: 16 
          }}>
            <div>
              <Text type="secondary">持仓天数</Text>
              <div style={{ fontSize: 16, fontWeight: 500 }}>
                {mockTrade.holding_days}天
              </div>
            </div>
            <div>
              <Text type="secondary">开仓日期</Text>
              <div style={{ fontSize: 16, fontWeight: 500 }}>
                {new Date(mockTrade.open_date).toLocaleDateString('zh-CN')}
              </div>
            </div>
            <div>
              <Text type="secondary">平仓日期</Text>
              <div style={{ fontSize: 16, fontWeight: 500 }}>
                {new Date(mockTrade.close_date).toLocaleDateString('zh-CN')}
              </div>
            </div>
            <div>
              <Text type="secondary">交易数量</Text>
              <div style={{ fontSize: 16, fontWeight: 500 }}>
                {mockTrade.quantity?.toLocaleString()}股
              </div>
            </div>
            <div>
              <Text type="secondary">平均成本</Text>
              <div style={{ fontSize: 16, fontWeight: 500 }}>
                ¥{mockTrade.avg_price?.toFixed(2)}
              </div>
            </div>
          </div>
        </div>

        <div style={{ marginTop: 24, textAlign: 'center' }}>
          <Button 
            type="primary" 
            size="large"
            icon={<RobotOutlined />}
            onClick={handleAIAnalysis}
          >
            启动AI深度分析
          </Button>
        </div>
      </Card>

      {/* AI分析结果区域 */}
      <Card 
        title="AI分析报告" 
        style={{ borderRadius: 8 }}
      >
        <div style={{ 
          textAlign: 'center', 
          padding: 40,
          color: '#999'
        }}>
          点击上方按钮开始AI分析
        </div>
      </Card>
    </div>
  );
};

export default TradeDetail; 