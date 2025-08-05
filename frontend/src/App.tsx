import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Layout } from 'antd'
import MainLayout from './components/Layout/MainLayout'
import Dashboard from './pages/Dashboard'
import TradesList from './pages/TradesList'
import TradeDetail from './pages/TradeDetail'
import './App.css'

const { Content } = Layout

const App: React.FC = () => {
  return (
    <Router>
      <Layout className="app-layout">
        <MainLayout>
          <Content className="app-content">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/trades" element={<TradesList />} />
              <Route path="/trades/:id" element={<TradeDetail />} />
            </Routes>
          </Content>
        </MainLayout>
      </Layout>
    </Router>
  )
}

export default App 