#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查设备 IP 上的 SSH / Telnet / Web / SimpleDocker 端口状态。"""

import socket

import xmir_base
from gateway import *

gw = Gateway(detect_device = False, detect_ssh = False)
ip = gw.ip_addr


def check_port(port, timeout = 3):
    try:
        s = socket.socket()
        s.settimeout(timeout)
        s.connect((ip, port))
        s.close()
        return True
    except Exception:
        return False


print(f'\n正在检查 {ip} 的连接状态 ...\n')

web = check_port(80, 'Web UI (80)')
ssh = check_port(22, 'SSH (22)')
teln = check_port(23, 'Telnet (23)')
dock = check_port(9001, 'SimpleDocker (9001)')

print(f'  Web 管理界面   (80)   : {"开启" if web else "关闭"}')
print(f'  SSH            (22)   : {"开启" if ssh else "关闭"}')
print(f'  Telnet         (23)   : {"开启" if teln else "关闭"}')
print(f'  SimpleDocker   (9001) : {"开启" if dock else "关闭"}')
print()

if ssh:
    print('SSH 已开启，可使用以下命令连接：')
    print(f'  ssh -o HostKeyAlgorithms=+ssh-rsa root@{ip}')
elif dock:
    print('SSH 未开启，但 SimpleDocker 正在运行。')
    print('可用主菜单 2 通过 SimpleDocker cgroup 逃逸（connect9）开启 SSH。')
else:
    print('未发现可用的利用入口。')
    print('请确认已插入带 SimpleDocker 的 U 盘，且容器中已启动 Linux 系统。')
print()
