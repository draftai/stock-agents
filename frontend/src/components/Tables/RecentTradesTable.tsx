import React from 'react';
import { Table, Tag, Button, Space } from 'antd';
import { EyeOutlined, RobotOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { Trade } from '../../types';

interface RecentTradesTableProps {
  trades: Trade[];
  loading?: boolean;
}

const RecentTradesTable: React.FC<RecentTradesTableProps> = ({ 
  trades, 
  loading = false 
}) => {
  // 获取盈亏状态
  const getPnLStatus = (pnl: number) => {
    if (pnl > 0) return { color: 'success', text: `+${pnl.toFixed(2)}` };
    if (pnl < 0) return { color: 'error', text: pnl.toFixed(2) };
    return { color: 'default', text: '0.00' };
  };

  // 获取工具类型标签
  const getInstrumentTag = (type: string) => {
    const typeMap: { [key: string]: { color: string; text: string } } = {
      'STOCK': { color: 'blue', text: '股票' },
      'OPTION': { color: 'orange', text: '期权' },
      'FUTURE': { color: 'purple', text: '期货' },
      'WARRANT': { color: 'cyan', text: '权证' },
    };
    return typeMap[type] || { color: 'default', text: type };
  };

  const columns: ColumnsType<Trade> = [
    {
      title: '股票名称',
      dataIndex: 'stock_name',
      key: 'stock_name',
      render: (text: string, record: Trade) => (
        <Space direction="vertical" size={0}>
          <span style={{ fontWeight: 500 }}>{text}</span>
          <span style={{ fontSize: '12px', color: '#999' }}>{record.code}</span>
        </Space>
      ),
    },
    {
      title: '类型',
      dataIndex: 'instrument_type',
      key: 'instrument_type',
      width: 80,
      render: (type: string) => {
        const tag = getInstrumentTag(type);
        return <Tag color={tag.color}>{tag.text}</Tag>;
      },
    },
    {
      title: '盈亏金额',
      dataIndex: 'pnl',
      key: 'pnl',
      width: 120,
      sorter: (a, b) => a.pnl - b.pnl,
      render: (pnl: number) => {
        const status = getPnLStatus(pnl);
        return (
          <span style={{ 
            color: status.color === 'success' ? '#52c41a' : 
                   status.color === 'error' ? '#ff4d4f' : '#666',
            fontWeight: 600 
          }}>
            ¥{status.text}
          </span>
        );
      },
    },
    {
      title: '收益率',
      dataIndex: 'pnl_percent',
      key: 'pnl_percent',
      width: 100,
      render: (percent: string, record: Trade) => {
        const isPositive = record.pnl > 0;
        return (
          <span style={{ 
            color: isPositive ? '#52c41a' : record.pnl < 0 ? '#ff4d4f' : '#666',
            fontWeight: 500 
          }}>
            {percent}
          </span>
        );
      },
    },
    {
      title: '持仓天数',
      dataIndex: 'holding_days',
      key: 'holding_days',
      width: 100,
      sorter: (a, b) => a.holding_days - b.holding_days,
      render: (days: number) => (
        <span>{days}天</span>
      ),
    },
    {
      title: '关闭日期',
      dataIndex: 'close_date',
      key: 'close_date',
      width: 120,
      render: (date: string) => (
        <span style={{ color: '#666' }}>
          {new Date(date).toLocaleDateString('zh-CN')}
        </span>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 140,
      render: (_, record: Trade) => (
        <Space size="small">
          <Button 
            type="text" 
            size="small" 
            icon={<EyeOutlined />}
            onClick={() => {
              // 跳转到交易详情页
              window.location.href = `/trades/${record.id || record.code}`;
            }}
          >
            详情
          </Button>
          <Button 
            type="text" 
            size="small" 
            icon={<RobotOutlined />}
            style={{ color: '#1890ff' }}
            onClick={() => {
              // 触发AI分析
              console.log('AI分析:', record);
            }}
          >
            AI分析
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <Table
      columns={columns}
      dataSource={trades}
      loading={loading}
      pagination={{
        pageSize: 5,
        showSizeChanger: false,
        showQuickJumper: false,
        showTotal: (total, range) => 
          `显示 ${range[0]}-${range[1]} 条，共 ${total} 条记录`,
      }}
      rowKey={(record) => record.id || record.code}
      size="middle"
      style={{
        backgroundColor: '#fff',
      }}
      scroll={{ x: 800 }}
    />
  );
};

export default RecentTradesTable; 