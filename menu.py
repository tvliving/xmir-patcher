#!/usr/bin/env python3

# -*- coding: utf-8 -*-


import os

import sys

import getpass

import subprocess


import xmir_base

import gateway

from gateway import die


# 让菜单在非 UTF-8 终端环境下也能输出中文（Windows 启动脚本会切换到 UTF-8 代码页）。
try:
  for _stream in (sys.stdout, sys.stderr, sys.stdin):
    if hasattr(_stream, 'reconfigure'):
      _stream.reconfigure(encoding='utf-8', errors='replace')
except Exception:
  pass


# 默认中文；如需英文菜单：XMIR_LANG=en
LANG = os.environ.get('XMIR_LANG', 'zh').strip().lower()
if LANG not in ('zh', 'en'):
  LANG = 'zh'


STRINGS = {
  'zh': {
    'title': '小米路由器补丁工具（XMiR-Patcher）{}',
    'extended': '（扩展功能）',
    'm1_ip': ' 1 - 设置 IP 地址（当前：{}）',
    'm1_connect': ' 2 - 连接设备（安装解锁程序）',
    'm1_check_connect': ' 22- 检查连接（SSH/Telnet/Web/SimpleDocker）',
    'm1_info': ' 3 - 读取设备完整信息',
    'm1_backup': ' 4 - 创建完整备份',
    'm1_lang_install': ' 5 - 安装英文/俄文语言包',
    'm1_ssh': ' 6 - 安装永久 SSH',
    'm1_firmware': ' 7 - 刷入固件（来自“firmware”目录）',
    'm1_other': ' 8 - {{{ 其他功能 }}}',
    'm1_reboot': ' 9 - [[ 重启设备 ]]',
    'm1_install_deps': ' 21- 安装/更新依赖（pip install -r requirements.txt）',
    'm1_exit': ' 0 - 退出',
    'm2_ip': ' 1 - 设置 IP 地址（当前：{}）',
    'm2_passwd': ' 2 - 修改 root 密码',
    'm2_dmesg': ' 3 - 读取 dmesg 与 syslog',
    'm2_backup_part': ' 4 - 备份指定分区',
    'm2_lang_uninstall': ' 5 - 卸载英文/俄文语言包',
    'm2_boot': ' 6 - 设置内核启动地址',
    'm2_breed': ' 7 - 安装 Breed 引导程序',
    'm2_test': ' 8 - __测试__',
    'm2_reboot': ' 9 - [[ 重启设备 ]]',
    'm2_ssh_unlock': ' 10 - 新固件 SSH 解锁（set_global_enable）',
    'm2_ssh_verify': ' 11 - 验证 SSH 持久化（新固件）',
    'm2_ssh_reinstall': ' 12 - 重装 SSH 持久化（新固件）',
    'm2_ssh_uninstall': ' 13 - 卸载 SSH 持久化（新固件）',
    'm2_reset_password': ' 14 - 重置 root 密码（忘记密码，SSH/TELNET）',
    'm2_return': ' 0 - 返回主菜单',
    'prompt_ip': '请输入设备 IP 地址：',
    'prompt_select': '请选择：',
    'prompt_choice': '请输入选项：',
    'prompt_webpwd': '路由器 WEB 后台密码（不回显）：',
    'prompt_webpwd_optional': '输入 WEB 后台密码做深度体检（直接回车仅快速检查，不回显）：',
    'm2_hint': '   提示：10/12/13 需输入 WEB 后台密码；11 直接回车只快速检查，输入密码做 7 项深度体检。',
  },
  'en': {
    'title': 'Xiaomi MiR Patcher {}',
    'extended': '(extended functions)',
    'm1_ip': ' 1 - Set IP-address (current value: {})',
    'm1_connect': ' 2 - Connect to device (install exploit)',
    'm1_check_connect': ' 22- Check connection (SSH/Telnet/Web/SimpleDocker)',
    'm1_info': ' 3 - Read full device info',
    'm1_backup': ' 4 - Create full backup',
    'm1_lang_install': ' 5 - Install EN/RU languages',
    'm1_ssh': ' 6 - Install permanent SSH',
    'm1_firmware': ' 7 - Install firmware (from directory "firmware")',
    'm1_other': ' 8 - {{{ Other functions }}}',
    'm1_reboot': ' 9 - [[ Reboot device ]]',
    'm1_install_deps': ' 21- Install/update dependencies (pip install -r requirements.txt)',
    'm1_exit': ' 0 - Exit',
    'm2_ip': ' 1 - Set IP-address (current value: {})',
    'm2_passwd': ' 2 - Change root password',
    'm2_dmesg': ' 3 - Read dmesg and syslog',
    'm2_backup_part': ' 4 - Create a backup of the specified partition',
    'm2_lang_uninstall': ' 5 - Uninstall EN/RU languages',
    'm2_boot': ' 6 - Set kernel boot address',
    'm2_breed': ' 7 - Install Breed bootloader',
    'm2_test': ' 8 - __test__',
    'm2_reboot': ' 9 - [[ Reboot device ]]',
    'm2_ssh_unlock': ' 10 - New firmware SSH unlock (set_global_enable)',
    'm2_ssh_verify': ' 11 - Verify SSH persistence (new firmware)',
    'm2_ssh_reinstall': ' 12 - Reinstall SSH persistence (new firmware)',
    'm2_ssh_uninstall': ' 13 - Uninstall SSH persistence (new firmware)',
    'm2_reset_password': ' 14 - Reset root password (forgotten, SSH/TELNET)',
    'm2_return': ' 0 - Return to main menu',
    'prompt_ip': 'Enter device IP-address: ',
    'prompt_select': 'Select: ',
    'prompt_choice': 'Choice: ',
    'prompt_webpwd': 'Router WEB admin password (no echo): ',
    'prompt_webpwd_optional': 'Enter WEB admin password for deep check (press Enter for quick check only): ',
    'm2_hint': '   Hint: 10/12/13 require WEB password; 11 does a quick check on Enter, deep check with password.',
  },
}


def tr(key, *args):

  text = STRINGS.get(LANG, STRINGS['zh']).get(key)

  if text is None:

    text = STRINGS['en'].get(key, key)

  if args:

    return text.format(*args)

  return text


# 子进程环境变量：只在 10-13 需要后台密码时临时设置，不写入磁盘。
_child_env = None


def _set_child_password(pwd):

  global _child_env

  if pwd:

    env = os.environ.copy()

    env['MIWIFI_PASSWORD'] = pwd

    _child_env = env

  else:

    _child_env = None


def ask_web_password(optional = False):

  prompt = tr('prompt_webpwd_optional') if optional else tr('prompt_webpwd')

  try:

    return getpass.getpass(prompt)

  except Exception:

    return input(prompt)


gw = gateway.Gateway(detect_device = False, detect_ssh = False)


def get_header(delim, suffix = ''):

  header = delim*58 + '\n'

  header += '\n'

  header += tr('title', suffix) + '\n'

  header += '\n'

  return header



def menu1_show():

  gw.load_config()

  print(get_header('='))

  print(tr('m1_ip', gw.ip_addr))

  print(tr('m1_connect'))

  print(tr('m1_check_connect'))

  print(tr('m1_info'))

  print(tr('m1_backup'))

  print(tr('m1_lang_install'))

  print(tr('m1_ssh'))

  print(tr('m1_firmware'))

  print(tr('m1_other'))

  print(tr('m1_reboot'))

  print(tr('m1_install_deps'))

  print(tr('m1_exit'))



def menu1_process(id):

  if id == 1: 

    ip_addr = input(tr('prompt_ip'))

    return [ "gateway.py", ip_addr ]

  if id == 2: return "connect.py"

  if id == 22: return "check_connect.py"

  if id == 3: return "read_info.py"

  if id == 4: return "create_backup.py"

  if id == 5: return "install_lang.py"

  if id == 6: return "install_ssh.py"

  if id == 7: return "install_fw.py"

  if id == 8: return "__menu2"

  if id == 9: return "reboot.py"

  if id == 21: return "install_deps.py"

  if id == 0: sys.exit(0)

  return None



def menu2_show():

  print(get_header('-', tr('extended')))

  print(tr('m2_ip', gw.ip_addr))

  print(tr('m2_passwd'))

  print(tr('m2_dmesg'))

  print(tr('m2_backup_part'))

  print(tr('m2_lang_uninstall'))

  print(tr('m2_boot'))

  print(tr('m2_breed'))

  print(tr('m2_test'))

  print(tr('m2_reboot'))

  print(tr('m2_ssh_unlock'))

  print(tr('m2_ssh_verify'))

  print(tr('m2_ssh_reinstall'))

  print(tr('m2_ssh_uninstall'))

  print(tr('m2_reset_password'))

  print(tr('m2_return'))

  print('')

  print(tr('m2_hint'))



def menu2_process(id):

  if id == 1:

    ip_addr = input(tr('prompt_ip'))

    return [ "gateway.py", ip_addr ]

  if id == 2: return "passw.py"

  if id == 3: return "read_dmesg.py"

  if id == 4: return [ "create_backup.py", "part" ]

  if id == 5: return [ "install_lang.py", "uninstall" ]

  if id == 6: return "activate_boot.py"

  if id == 7: return [ "install_bl.py", "breed" ]

  if id == 8: return "test.py"

  if id == 9: return "reboot.py"

  if id == 10:

    _set_child_password(ask_web_password())

    return [ "miwifi_ssh_unlock.py", "--ip", gw.ip_addr, "--yes" ]

  if id == 11:

    _set_child_password(ask_web_password(optional = True))

    return [ "miwifi_ssh_unlock.py", "--ip", gw.ip_addr, "--verify", "--yes" ]

  if id == 12:

    _set_child_password(ask_web_password())

    return [ "miwifi_ssh_unlock.py", "--ip", gw.ip_addr, "--persist-only", "--yes" ]

  if id == 13:

    _set_child_password(ask_web_password())

    return [ "miwifi_ssh_unlock.py", "--ip", gw.ip_addr, "--rollback", "--yes" ]

  if id == 14: return "reset_password.py"

  if id == 0: return "__menu1" 

  return None



def menu_show(level):

  if level == 1:

    menu1_show()

    return tr('prompt_select')

  else:

    menu2_show()

    return tr('prompt_choice')



def menu_process(level, id):

  global _child_env

  _child_env = None

  if level == 1:

    return menu1_process(id)

  else:

    return menu2_process(id)



def menu():

  level = 1

  while True:

    print('')

    prompt = menu_show(level)

    print('')

    select = input(prompt)

    print('')

    if not select:

      continue

    try:

      id = int(select)

    except Exception:

      id = -1

    if id < 0:

      continue

    cmd = menu_process(level, id)

    if not cmd:

      continue

    if cmd == '__menu1':

      level = 1

      continue

    if cmd == '__menu2':

      level = 2

      continue

    #print("cmd2 =", cmd)

    if isinstance(cmd, str):

      result = subprocess.run([sys.executable, cmd], env = _child_env)

    else:  

      result = subprocess.run([sys.executable] + cmd, env = _child_env)






menu()
