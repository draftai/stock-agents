# AI投资魔镜 - 前端界面

这是AI投资魔镜项目的现代化前端界面，基于React 18 + TypeScript + Ant Design构建。

## 🚀 技术栈

- **核心框架**: React 18 + TypeScript
- **构建工具**: Vite
- **UI组件库**: Ant Design 5.x + Ant Design Pro Components
- **图表库**: Apache ECharts + echarts-for-react
- **路由**: React Router v6
- **状态管理**: Redux Toolkit (可选)
- **样式方案**: CSS Modules + 自定义CSS
- **图标**: Ant Design Icons + Lucide React

## 📦 安装依赖

```bash
cd frontend
npm install
```

## 🔧 开发环境启动

```bash
# 启动开发服务器
npm run dev

# 启动后端API服务（另开终端）
cd ..
python -m flask --app src/web/app run --port 5000
```

访问 http://localhost:3000 查看前端界面
后端API运行在 http://localhost:5000

## 🏗️ 构建

```bash
# 构建生产版本
npm run build

# 预览构建结果
npm run preview
```

## 📁 项目结构

```
frontend/
├── public/                 # 静态资源
├── src/
│   ├── components/        # 可复用组件
│   │   ├── Layout/        # 布局组件
│   │   ├── Charts/        # 图表组件
│   │   ├── Tables/        # 表格组件
│   │   └── Cards/         # 卡片组件
│   ├── pages/             # 页面组件
│   │   ├── Dashboard/     # 仪表板页面
│   │   ├── TradesList/    # 交易列表页面
│   │   └── TradeDetail/   # 交易详情页面
│   ├── services/          # API服务
│   ├── types/            # TypeScript类型定义
│   ├── App.tsx           # 主应用组件
│   ├── main.tsx          # 应用入口
│   └── index.css         # 全局样式
├── package.json
├── tsconfig.json
├── vite.config.ts
└── README.md
```

## 🎨 界面特性

### 🌟 现代化设计
- 响应式布局，支持桌面端和移动端
- 清爽的卡片式设计
- 专业的数据可视化图表
- 流畅的动画和交互效果

### 📊 数据可视化
- 投资组合收益率趋势图
- 风险指标雷达图
- 盈亏分布图表
- 实时数据更新

### 🎯 核心功能
- **仪表板**: 一览投资表现和关键指标
- **交易记录**: 详细的交易历史和筛选功能
- **AI分析**: 智能交易分析和建议
- **风险管理**: 专业的风险指标监控

### 🔧 技术特性
- TypeScript严格类型检查
- 组件化开发，易于维护
- 自动代码分割和懒加载
- PWA支持（渐进式Web应用）

## 🔗 API集成

前端通过以下API端点与后端通信：

```typescript
// 主要API端点
/api/dashboard          # 获取仪表板数据
/api/trades            # 获取交易记录
/api/trades/:id        # 获取单个交易详情
/api/analyze_trade     # AI分析交易
/api/sync              # 数据同步
/api/performance       # 性能分析
```

## 🎨 主题定制

项目支持主题定制，可在 `src/main.tsx` 中修改Ant Design主题配置：

```typescript
const theme = {
  token: {
    colorPrimary: '#1890ff',    // 主色调
    colorSuccess: '#52c41a',    // 成功色
    colorWarning: '#faad14',    // 警告色
    colorError: '#ff4d4f',      # 错误色
    borderRadius: 6,            // 圆角大小
  }
}
```

## 📱 响应式设计

界面完全适配不同屏幕尺寸：

- **桌面端** (≥1200px): 完整功能展示
- **平板端** (768px-1199px): 自适应布局
- **手机端** (<768px): 移动优化界面

## 🔒 类型安全

项目使用TypeScript确保类型安全：

```typescript
// 交易数据类型
interface Trade {
  id?: string;
  code: string;
  stock_name: string;
  instrument_type: 'STOCK' | 'OPTION' | 'FUTURE' | 'WARRANT';
  pnl: number;
  pnl_percent: string;
  holding_days: number;
  // ...更多字段
}
```

## 🚧 开发计划

### 近期计划
- [ ] 完善AI分析报告界面
- [ ] 添加更多图表类型
- [ ] 实现数据导出功能
- [ ] 优化移动端体验

### 中期计划
- [ ] 添加实时数据推送
- [ ] 实现投资组合分析
- [ ] 集成更多技术指标
- [ ] 支持多账户管理

### 长期计划
- [ ] PWA离线支持
- [ ] 深色模式完善
- [ ] 国际化支持
- [ ] 性能优化

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](../LICENSE) 文件了解详情。

---

**注意**: 这是AI投资魔镜v1.1版本的前端界面，专注于现代化用户体验和数据可视化。如需了解更多信息，请查看项目根目录的PRD1.1.md文档。 