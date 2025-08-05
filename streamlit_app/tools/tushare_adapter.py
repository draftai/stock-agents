import os
import tushare as ts

def get_tushare_adapter():
    """返回Tushare适配器实例"""
    return TushareAdapter()

class TushareAdapter:
    def __init__(self):
        token = os.getenv('TUSHARE_TOKEN')
        if not token:
            raise RuntimeError('Tushare token未配置，请设置TUSHARE_TOKEN环境变量')
        self.pro = ts.pro_api(token)

    def get_stock_data(self, symbol: str, start_date: str = None, end_date: str = None):
        """获取A股日线行情数据"""
        df = self.pro.daily(ts_code=symbol, start_date=start_date, end_date=end_date)
        return df

    def get_stock_info(self, symbol: str):
        """获取A股股票基本信息"""
        df = self.pro.stock_basic(ts_code=symbol)
        if not df.empty:
            info = df.iloc[0].to_dict()
            info['symbol'] = symbol
            return info
        return {'symbol': symbol, 'name': f'股票{symbol}'} 