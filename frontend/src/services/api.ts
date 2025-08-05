import axios, { AxiosResponse } from 'axios';
import { Trade, PerformanceSummary, AIAnalysisReport, ApiResponse, DashboardData } from '../types';

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 可以在这里添加认证token等
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response: AxiosResponse) => {
    return response;
  },
  (error) => {
    // 统一错误处理
    console.error('API请求错误:', error);
    return Promise.reject(error);
  }
);

// API服务类
export class ApiService {
  // 获取仪表板数据
  static async getDashboardData(): Promise<DashboardData> {
    try {
      const response = await api.get<DashboardData>('/dashboard');
      return response.data;
    } catch (error) {
      console.error('获取仪表板数据失败:', error);
      throw error;
    }
  }

  // 获取所有交易记录
  static async getTrades(): Promise<Trade[]> {
    try {
      const response = await api.get<Trade[]>('/trades');
      return response.data;
    } catch (error) {
      console.error('获取交易记录失败:', error);
      throw error;
    }
  }

  // 获取单个交易详情
  static async getTradeById(id: string): Promise<Trade> {
    try {
      const response = await api.get<Trade>(`/trades/${id}`);
      return response.data;
    } catch (error) {
      console.error('获取交易详情失败:', error);
      throw error;
    }
  }

  // 获取性能摘要
  static async getPerformanceSummary(): Promise<PerformanceSummary> {
    try {
      const response = await api.get<PerformanceSummary>('/performance/summary');
      return response.data;
    } catch (error) {
      console.error('获取性能摘要失败:', error);
      throw error;
    }
  }

  // AI分析交易
  static async analyzeTradeWithAI(trade: Trade): Promise<AIAnalysisReport> {
    try {
      const response = await api.post<AIAnalysisReport>('/analyze_trade', trade);
      return response.data;
    } catch (error) {
      console.error('AI分析失败:', error);
      throw error;
    }
  }

  // 数据同步
  static async syncData(): Promise<ApiResponse<any>> {
    try {
      const response = await api.post<ApiResponse<any>>('/sync');
      return response.data;
    } catch (error) {
      console.error('数据同步失败:', error);
      throw error;
    }
  }

  // 获取同步状态
  static async getSyncStatus(): Promise<any> {
    try {
      const response = await api.get('/sync/status');
      return response.data;
    } catch (error) {
      console.error('获取同步状态失败:', error);
      throw error;
    }
  }
}

export default ApiService; 