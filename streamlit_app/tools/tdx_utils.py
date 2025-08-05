def get_tdx_provider():
    """返回TDX适配器实例（已弃用，仅占位）"""
    return TDXProvider()

class TDXProvider:
    def get_stock_data(self, symbol: str, start_date: str = None, end_date: str = None):
        """TDX数据源已弃用，返回None"""
        print("⚠️ TDX数据源已弃用，不再提供数据。建议使用Tushare或AKShare。")
        return None

    def get_stock_info(self, symbol: str):
        """TDX数据源已弃用，返回默认信息"""
        print("⚠️ TDX数据源已弃用，不再提供数据。建议使用Tushare或AKShare。")
        return {'symbol': symbol, 'name': f'股票{symbol}', 'source': 'tdx'} 