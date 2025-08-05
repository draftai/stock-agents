# src/futu_connector.py

import futu as ft
from config import settings

class FutuConnector:
    """
    一个专门的连接器，用于处理与富途开放接口 (Futu OpenD API) 的连接和上下文管理。
    使用此类可以简化连接的建立和关闭过程，并支持 'with' 语句。
    """
    def __init__(self, host: str, port: int):
        """
        使用 API 服务器的主机和端口初始化连接器。

        Args:
            host (str): Futu OpenD 的主机地址 (例如 '127.0.0.1')。
            port (int): Futu OpenD 的端口号 (例如 11111)。
        """
        self.host = host
        self.port = port
        self.quote_ctx = None  # 行情上下文
        self.trade_ctx = None  # 交易上下文
        print(f"FutuConnector initialized for {self.host}:{self.port}")

    def connect(self):
        """
        建立与 Futu OpenD 的连接，并初始化行情和交易上下文。
        """
        print("正在连接到富途 API...")
        try:
            # 创建并连接行情上下文
            self.quote_ctx = ft.OpenQuoteContext(host=self.host, port=self.port)
            if self.quote_ctx:
                print("✅ 行情上下文连接成功。")
            else:
                print("❌ 连接行情上下文失败。")
                return False

            # 创建并连接交易上下文
            # 注意: 在实际应用中，这里可能需要处理密码/令牌的管理。
            # 此处我们假设已通过 Futu OpenD 客户端手动解锁交易或设置了免密。
            self.trade_ctx = ft.OpenSecTradeContext(host=self.host, port=self.port)
            if self.trade_ctx:
                print("✅ 交易上下文连接成功。")
            else:
                # 如果交易上下文连接失败，则清理已连接的行情上下文
                self.quote_ctx.close()
                self.quote_ctx = None
                print("❌ 连接交易上下文失败。")
                return False
            
            print("--- 富途 API 已连接 ---")
            return True

        except Exception as e:
            print(f"❌ 连接过程中发生错误: {e}")
            self.close()  # 确保在失败时进行清理
            return False

    def close(self):
        """
        如果行情和交易上下文已打开，则关闭它们。
        """
        print("正在关闭富途 API 连接...")
        if self.quote_ctx:
            self.quote_ctx.close()
            self.quote_ctx = None
            print("行情上下文已关闭。")
        
        if self.trade_ctx:
            self.trade_ctx.close()
            self.trade_ctx = None
            print("交易上下文已关闭。")
        print("--- 富途 API 已断开 ---")

    def __enter__(self):
        """
        实现上下文管理器协议的 __enter__ 方法。
        这使得我们可以使用 'with' 语句来自动管理连接。
        """
        if self.connect():
            return self
        else:
            raise ConnectionError("连接到富途 API 失败。")

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        实现上下文管理器协议的 __exit__ 方法。
        这确保了在退出 'with' 代码块时，连接会被自动关闭。
        """
        self.close()


if __name__ == '__main__':
    # 这是一个如何使用 FutuConnector 的简单演示。
    # 它现在直接从中央配置文件读取设置。
    
    print("--- 运行 FutuConnector 演示 ---")
    
    try:
        # 使用配置文件中的设置
        with FutuConnector(host=settings.FUTU_HOST, port=settings.FUTU_PORT) as connector:
            if connector.quote_ctx and connector.trade_ctx:
                # 1. 获取市场状态
                ret, data = connector.quote_ctx.get_market_state(markets=[ft.Market.HK])
                if ret == ft.RET_OK:
                    print(f"市场状态 (HK):\n{data}")
                else:
                    print(f"获取市场状态时出错: {data}")

                # 2. 获取账户信息
                # 注意: 出于演示目的，使用模拟环境 (SIMULATE)。
                # 在进行真实交易时，应改为 ft.TrdEnv.REAL。
                ret, data = connector.trade_ctx.accinfo_query(trd_env=ft.TrdEnv.SIMULATE)
                if ret == ft.RET_OK:
                    print(f"账户信息:\n{data}")
                else:
                    print(f"获取账户信息时出错: {data}")
            else:
                print("由于连接失败，无法执行操作。")

    except ConnectionError as e:
        print(e)
    except Exception as e:
        print(f"发生意外错误: {e}")

    print("\n--- 演示结束 ---")