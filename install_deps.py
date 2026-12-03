#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""安装/更新 xmir-patcher 的 Python 依赖（requirements.txt）。"""

import os
import subprocess
import sys

# 兼容非 UTF-8 终端
try:
    for _stream in (sys.stdout, sys.stderr, sys.stdin):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REQUIREMENTS = os.path.join(BASE_DIR, 'requirements.txt')

if not os.path.isfile(REQUIREMENTS):
    print('找不到依赖清单：{}'.format(REQUIREMENTS))
    sys.exit(1)

cmd = [sys.executable, '-m', 'pip', 'install', '-r', REQUIREMENTS]
print('正在安装/更新依赖：')
print('  ' + ' '.join(cmd))
print()

try:
    ret = subprocess.run(cmd, cwd = BASE_DIR).returncode
except Exception as e:
    print('安装失败：{}'.format(e))
    ret = 1

print()
if ret == 0:
    print('依赖安装完成。')
else:
    print('依赖安装失败，请检查网络或 pip 配置。')
    print('国内网络可尝试：pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple')

try:
    input('按回车返回菜单...')
except Exception:
    pass

sys.exit(ret)
