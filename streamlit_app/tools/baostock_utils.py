import baostock as bs
import pandas as pd

def get_baostock_provider():
    """返回BaoStock适配器实例"""
    return BaoStockProvider()

class BaoStockProvider:
    def get_stock_data(self, symbol: str, start_date: str = None, end_date: str = None):
        """获取A股日线行情数据"""
        if symbol.startswith('6'):
            bs_code = f"sh.{symbol}"
        else:
            bs_code = f"sz.{symbol}"
        lg = bs.login()
        rs = bs.query_history_k_data_plus(
            bs_code,
            "date,code,open,high,low,close,volume,amount,turn,peTTM,pbMRQ",
            start_date=start_date,
            end_date=end_date,
            frequency="d",
            adjustflag="3"
        )
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        bs.logout()
        if data_list:
            df = pd.DataFrame(data_list, columns=rs.fields)
            return df
        else:
            return None

    def get_stock_info(self, symbol: str):
        """获取A股股票基本信息"""
        if symbol.startswith('6'):
            bs_code = f"sh.{symbol}"
        else:
            bs_code = f"sz.{symbol}"
        lg = bs.login()
        rs = bs.query_stock_basic(code=bs_code)
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        bs.logout()
        if data_list:
            info = {'symbol': symbol, 'source': 'baostock'}
            info['name'] = data_list[0][1]
            info['list_date'] = data_list[0][2]
            return info
        else:
            return {'symbol': symbol, 'name': f'股票{symbol}'} 