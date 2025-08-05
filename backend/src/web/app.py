# src/web/app.py

from flask import Flask

def create_app():
    """
    创建并配置一个 Flask web 应用实例。
    这是一个遵循应用工厂（Application Factory）模式的标准实践，
    有助于测试和扩展。
    """
    # 创建 Flask 应用实例
    # __name__ 是当前 Python 模块的名称。Flask 用它来定位资源。
    # template_folder 指定了存放 Jinja2 模板文件的目录。
    app = Flask(__name__, template_folder='templates')
    
    # 在一个更复杂的应用中，你可能会从文件或环境变量中加载配置，例如：
    # app.config.from_object('config.settings')

    print("正在创建 Flask 应用...")

    # 在应用上下文中注册蓝图（Blueprint）
    # 这样做可以将路由、视图函数等组织在不同的模块中，使代码结构更清晰。
    from . import routes
    app.register_blueprint(routes.bp)
    print("已注册路由。")

    return app

if __name__ == '__main__':
    # 这部分代码使得我们可以直接运行这个文件来启动开发服务器。
    # 运行命令: python -m src.web.app
    
    # 创建应用实例
    app = create_app()
    
    # 启动 Flask 开发服务器
    # debug=True 会启用调试模式，这包括：
    # 1. 自动重载：当代码发生变化时，服务器会自动重启。
    # 2. 调试器：在发生错误时，浏览器会显示一个交互式的调试界面。
    # port=5001 指定了服务器监听的端口。
    # 警告：切勿在生产环境中使用 Flask 的内置开发服务器。
    # 在生产环境中，应该使用像 Gunicorn 或 uWSGI 这样的专业 WSGI 服务器。
    app.run(debug=True, port=5001)