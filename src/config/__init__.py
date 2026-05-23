"""
配置加载器
"""

import os
import json
from typing import Dict, Optional


def load_config(config_dir: str = "config", config_name: str = "rules_default.json") -> Dict:
    """
    加载规则配置

    Args:
        config_dir: 配置目录
        config_name: 配置文件名

    Returns:
        配置字典
    """
    config_path = os.path.join(config_dir, config_name)

    if not os.path.exists(config_path):
        # 返回默认配置
        return {
            "mapping_diff_threshold": 0.0,
            "cycle_diff_threshold_days": 3,
            "precision_diff_threshold": 0.001,
            "amount_diff_threshold_pct": 0.01,
        }

    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def validate_config(config: Dict) -> bool:
    """
    验证配置格式

    Returns:
        是否有效
    """
    required_fields = [
        "mapping_diff_threshold",
        "cycle_diff_threshold_days",
        "precision_diff_threshold",
        "amount_diff_threshold_pct",
    ]

    for field in required_fields:
        if field not in config:
            return False

    return True


if __name__ == "__main__":
    config = load_config()
    print("配置加载成功:")
    for k, v in config.items():
        if not isinstance(v, dict):
            print(f"  {k}: {v}")