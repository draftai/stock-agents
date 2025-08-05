import akshare as ak

def get_akshare_provider():
    """返回AKShare适配器实例"""
    return AkShareProvider()

class AkShareProvider:
    def get_stock_data(self, symbol: str, start_date: str = None, end_date: str = None):
        """获取A股日线行情数据"""
        try:
            df = ak.stock_zh_a_hist(symbol=symbol, start_date=start_date, end_date=end_date, adjust="qfq")
            return df
        except Exception as e:
            return None

    def get_stock_info(self, symbol: str):
        """获取A股股票基本信息"""
        try:
            df = ak.stock_individual_info_em(symbol=symbol)
            if df is not None and not df.empty:
                info = {'symbol': symbol, 'source': 'akshare'}
                name_row = df[df['item'] == '股票简称']
                if not name_row.empty:
                    info['name'] = name_row['value'].iloc[0]
                else:
                    info['name'] = f'股票{symbol}'
                return info
            else:
                return {'symbol': symbol, 'name': f'股票{symbol}'}
        except Exception as e:
            return {'symbol': symbol, 'name': f'股票{symbol}', 'error': str(e)} 