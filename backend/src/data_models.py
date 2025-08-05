"""
数据模型定义
"""
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime
import sqlite3
import pandas as pd
import os

@dataclass
class Trade:
    """交易记录数据模型"""
    code: str
    stock_name: str
    instrument_type: str  # STOCK, OPTION
    description: str
    pnl: float
    pnl_percent: str
    holding_days: int
    open_date: str
    close_date: str
    quantity: Optional[int] = None
    avg_price: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'code': self.code,
            'stock_name': self.stock_name,
            'instrument_type': self.instrument_type,
            'description': self.description,
            'pnl': self.pnl,
            'pnl_percent': self.pnl_percent,
            'holding_days': self.holding_days,
            'open_date': self.open_date,
            'close_date': self.close_date,
            'quantity': self.quantity,
            'avg_price': self.avg_price
        }

class TradeDatabase:
    """交易数据数据库管理器"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.ensure_database_exists()
    
    def ensure_database_exists(self):
        """确保数据库和表存在"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建交易表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                stock_name TEXT NOT NULL,
                instrument_type TEXT NOT NULL,
                description TEXT,
                pnl REAL NOT NULL,
                pnl_percent TEXT,
                holding_days INTEGER,
                open_date TEXT NOT NULL,
                close_date TEXT NOT NULL,
                quantity INTEGER,
                avg_price REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_code ON trades(code)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_date ON trades(open_date, close_date)')
        
        conn.commit()
        conn.close()
    
    def save_trades(self, trades: List[Trade]) -> int:
        """批量保存交易记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 清除旧数据（可选，根据需求决定）
        cursor.execute('DELETE FROM trades')
        
        # 插入新数据
        trade_data = [
            (
                t.code, t.stock_name, t.instrument_type, t.description,
                t.pnl, t.pnl_percent, t.holding_days, t.open_date, t.close_date,
                t.quantity, t.avg_price
            )
            for t in trades
        ]
        
        cursor.executemany('''
            INSERT INTO trades (
                code, stock_name, instrument_type, description,
                pnl, pnl_percent, holding_days, open_date, close_date,
                quantity, avg_price
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', trade_data)
        
        conn.commit()
        count = cursor.rowcount
        conn.close()
        
        print(f"✅ 成功保存 {count} 条交易记录到数据库")
        return count
    
    def get_all_trades(self) -> List[Trade]:
        """获取所有交易记录"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('SELECT * FROM trades ORDER BY open_date DESC', conn)
        conn.close()
        
        if df.empty:
            return []
        
        trades = []
        for _, row in df.iterrows():
            trades.append(Trade(
                code=row['code'],
                stock_name=row['stock_name'],
                instrument_type=row['instrument_type'],
                description=row['description'],
                pnl=row['pnl'],
                pnl_percent=row['pnl_percent'],
                holding_days=row['holding_days'],
                open_date=row['open_date'],
                close_date=row['close_date'],
                quantity=row.get('quantity'),
                avg_price=row.get('avg_price')
            ))
        
        return trades
    
    def get_trade_by_id(self, trade_id: int) -> Optional[Trade]:
        """根据ID获取交易记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM trades WHERE id = ?', (trade_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        # 获取列名
        columns = [desc[0] for desc in cursor.description]
        row_dict = dict(zip(columns, row))
        
        return Trade(
            code=row_dict['code'],
            stock_name=row_dict['stock_name'],
            instrument_type=row_dict['instrument_type'],
            description=row_dict['description'],
            pnl=row_dict['pnl'],
            pnl_percent=row_dict['pnl_percent'],
            holding_days=row_dict['holding_days'],
            open_date=row_dict['open_date'],
            close_date=row_dict['close_date'],
            quantity=row_dict.get('quantity'),
            avg_price=row_dict.get('avg_price')
        ) 