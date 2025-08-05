import React, { useState, useEffect } from 'react';
import { Card, Typography, Space, Button, message } from 'antd';
import { ReloadOutlined, DownloadOutlined } from '@ant-design/icons';
import RecentTradesTable from '../../components/Tables/RecentTradesTable';
import { Trade } from '../../types';
import ApiService from '../../services/api';

const { Title } = Typography;

const TradesList: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [trades, setTrades] = useState<Trade[]>([]);

  const loadTrades = async () => {
    try {
      setLoading(true);
      const data = await ApiService.getTrades();
      setTrades(data);
    } catch (error) {
      message.error('加载交易数据失败');
      console.error('Failed to load trades:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTrades();
  }, []);

  const handleExport = () => {
    message.info('导出功能开发中...');
  };

  return (
    <div style={{ padding: 24, background: '#f5f5f5', minHeight: 'calc(100vh - 64px)' }}>
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center', 
        marginBottom: 24 
      }}>
        <Title level={2} style={{ margin: 0 }}>交易记录</Title>
        <Space>
          <Button 
            icon={<DownloadOutlined />}
            onClick={handleExport}
          >
            导出数据
          </Button>
          <Button 
            type="primary" 
            icon={<ReloadOutlined />}
            onClick={loadTrades}
            loading={loading}
          >
            刷新
          </Button>
        </Space>
      </div>

      <Card style={{ borderRadius: 8 }}>
        <RecentTradesTable 
          trades={trades} 
          loading={loading}
        />
      </Card>
    </div>
  );
};

export default TradesList; 