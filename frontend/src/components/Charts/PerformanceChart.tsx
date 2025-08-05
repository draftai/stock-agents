import React from 'react';
import ReactECharts from 'echarts-for-react';
import { PerformanceSummary } from '../../types';

interface PerformanceChartProps {
  data: PerformanceSummary;
  height?: number;
}

const PerformanceChart: React.FC<PerformanceChartProps> = ({ 
  data, 
  height = 350 
}) => {
  // 模拟生成收益曲线数据（实际项目中应该从API获取）
  const generateMockData = () => {
    const dates = [];
    const returns = [];
    const benchmark = [];
    
    const startDate = new Date();
    startDate.setMonth(startDate.getMonth() - 12);
    
    let currentReturn = 0;
    let benchmarkReturn = 0;
    
    for (let i = 0; i < 252; i++) {
      const date = new Date(startDate);
      date.setDate(date.getDate() + i);
      dates.push(date.toISOString().split('T')[0]);
      
      // 模拟收益波动
      const dailyReturn = (Math.random() - 0.48) * 0.02;
      const benchmarkDaily = (Math.random() - 0.5) * 0.015;
      
      currentReturn += dailyReturn;
      benchmarkReturn += benchmarkDaily;
      
      returns.push((currentReturn * 100).toFixed(2));
      benchmark.push((benchmarkReturn * 100).toFixed(2));
    }
    
    return { dates, returns, benchmark };
  };

  const chartData = generateMockData();

  const option = {
    title: {
      text: '投资组合收益率',
      left: 'left',
      textStyle: {
        fontSize: 16,
        fontWeight: 'normal',
        color: '#262626'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        crossStyle: {
          color: '#999'
        }
      },
      formatter: function(params: any) {
        const date = params[0].axisValue;
        let content = `<div style="margin-bottom: 4px; font-weight: 600;">${date}</div>`;
        
        params.forEach((param: any) => {
          const color = param.color;
          const name = param.seriesName;
          const value = param.value;
          const indicator = parseFloat(value) >= 0 ? '↗' : '↘';
          content += `
            <div style="display: flex; align-items: center; margin-bottom: 2px;">
              <span style="display: inline-block; width: 10px; height: 10px; background-color: ${color}; border-radius: 50%; margin-right: 6px;"></span>
              <span style="margin-right: 8px;">${name}:</span>
              <span style="color: ${parseFloat(value) >= 0 ? '#52c41a' : '#ff4d4f'}; font-weight: 600;">
                ${indicator} ${value}%
              </span>
            </div>
          `;
        });
        
        return content;
      }
    },
    legend: {
      data: ['我的组合', '基准(沪深300)'],
      right: 'right',
      textStyle: {
        color: '#666'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: chartData.dates,
      boundaryGap: false,
      axisLine: {
        lineStyle: {
          color: '#d9d9d9'
        }
      },
      axisLabel: {
        color: '#666',
        formatter: function(value: string) {
          return new Date(value).toLocaleDateString('zh-CN', { 
            month: 'short', 
            day: 'numeric' 
          });
        }
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: '{value}%',
        color: '#666'
      },
      axisLine: {
        lineStyle: {
          color: '#d9d9d9'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#f0f0f0',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: '我的组合',
        type: 'line',
        data: chartData.returns,
        smooth: true,
        lineStyle: {
          color: '#1890ff',
          width: 3
        },
        itemStyle: {
          color: '#1890ff'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [{
              offset: 0, color: 'rgba(24, 144, 255, 0.3)'
            }, {
              offset: 1, color: 'rgba(24, 144, 255, 0.05)'
            }]
          }
        },
        emphasis: {
          focus: 'series'
        }
      },
      {
        name: '基准(沪深300)',
        type: 'line',
        data: chartData.benchmark,
        smooth: true,
        lineStyle: {
          color: '#52c41a',
          width: 2,
          type: 'dashed'
        },
        itemStyle: {
          color: '#52c41a'
        },
        emphasis: {
          focus: 'series'
        }
      }
    ],
    backgroundColor: 'transparent',
    animation: true,
    animationDuration: 1000,
    animationEasing: 'cubicOut'
  };

  return (
    <ReactECharts
      option={option}
      style={{ height: `${height}px`, width: '100%' }}
      notMerge={true}
      lazyUpdate={true}
    />
  );
};

export default PerformanceChart; 