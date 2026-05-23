"""
日志模块
"""

import os
import logging
from datetime import datetime
from typing import Optional


def setup_logger(
    name: str = "insurance_reconciliation",
    log_dir: str = "logs",
    level: int = logging.INFO,
) -> logging.Logger:
    """
    设置日志记录器

    Args:
        name: 日志记录器名称
        log_dir: 日志目录
        level: 日志级别

    Returns:
        日志记录器
    """
    # 创建日志目录
    os.makedirs(log_dir, exist_ok=True)

    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # 避免重复添加handler
    if logger.handlers:
        return logger

    # 创建文件handler
    today = datetime.now().strftime("%Y%m%d")
    log_file = os.path.join(log_dir, f"{name}_{today}.log")
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(level)

    # 创建控制台handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)

    # 设置格式
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # 添加handler
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def get_logger(name: str = "insurance_reconciliation") -> logging.Logger:
    """获取日志记录器"""
    return logging.getLogger(name)


if __name__ == "__main__":
    logger = setup_logger()
    logger.info("日志模块测试")
    logger.debug("这是调试信息")
    logger.warning("这是警告信息")
    logger.error("这是错误信息")