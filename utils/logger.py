import logging
# 导入系统模块，用于控制台输出流
import sys
# 导入日志轮转处理器，实现日志文件拆分、归档，避免单个日志文件过大
from logging.handlers import RotatingFileHandler

def setup_logger():
    """
    初始化日志配置函数
    功能：同时输出日志到控制台 + 本地文件，支持日志文件自动轮转
    :return:
    """
    # 创建名为travel_agent的日志实例
    logger = logging.getLogger("travel_agent")
    # 设置日志全局级别
    logger.setLevel(logging.INFO)
    # 关闭日志向上层日志器传播，防止重复打印日志
    logger.propagate = False

    # 创建控制台处理器，日志输出到标准输出（终端）
    console_handler = logging.StreamHandler(sys.stdout)
    # 设置控制台日志格式：时间 - 日志器名称 - 日志级别 - 日志内容
    console_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    # 给日志器绑定控制台处理器
    logger.addHandler(console_handler)
    #=====================文件日志处理器(轮转)==========
    # 创建文件轮转处理器
    # travel_agent.log:日志文件名
    # maxBytes=10*1024*1024：单个日志文件最大10M
    # backupCount=5：最多保留5个历史归档日志文件
    # encoding="utf-8"：指定日志文件编码，防止中文乱码
    file_handler = RotatingFileHandler(
        "travel_agent.log",
        maxBytes=1024 * 1024 * 10,
        backupCount=5,
        encoding="utf-8",
    )
    # 设置文件日志的输出格式，与控制台保持一致
    file_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    # 给日志器绑定文件处理器
    logger.addHandler(file_handler)

    # 返回配置完成的日志器实例
    return logger

# 全局单例日志对象：项目中统一调用此对象打印日志
logger = setup_logger()