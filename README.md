[![Download latest](https://img.shields.io/badge/⏬-Download_latest-green)](https://github.com/openwrt-xiaomi/xmir-patcher/archive/refs/heads/main.zip)
[![dowloads](https://raw.githubusercontent.com/openwrt-xiaomi/xmir-patcher/gh-pages/traffic/clones.svg)](https://github.com/openwrt-xiaomi/xmir-patcher/archive/refs/heads/main.zip)
[![GitHub Stars](https://img.shields.io/github/stars/openwrt-xiaomi/xmir-patcher?style=flat)](https://github.com/openwrt-xiaomi/xmir-patcher/stargazers)
[![ViewCount](https://views.whatilearened.today/views/github/openwrt-xiaomi/xmir-patcher.svg)](https://github.com/openwrt-xiaomi/xmir-patcher)
[![Donations Page](https://github.com/andry81-cache/gh-content-static-cache/raw/master/common/badges/donate/donate.svg)](https://github.com/remittor/donate)

# XMiR-Patcher
Firmware patcher for Xiaomi routers


## Usage

### Windows

* Run `run.bat`

### Linux / Mac OS

* Install python 3.8+ and openssl
* Run `run.sh`

## Donations

[![Donations Page](https://github.com/andry81-cache/gh-content-static-cache/raw/master/common/badges/donate/donate.svg)](https://github.com/remittor/donate)

## New firmware SSH unlock (2026 / set_global_enable)

XMiR-Patcher now supports the latest MiWiFi firmware branch that broke the
old `/api/xqsystem/start_binding` ("4 x curl") method. The new injection
point is:

```
POST /cgi-bin/luci/;stok=<stok>/api/device_security/local_access/set_global_enable
```

It uses the `mac` parameter together with the `X-Cmd` HTTP header; the shell
command is executed as root. A successful `{"code":0}` alone does **not**
prove execution, so the module first probes with `sleep 8` and measures the
round-trip time.

### Supported firmware branches

RP01 1.0.67 / RP02 1.0.46 / RP03 1.0.63 / RP04 1.0.89 / RP09 1.0.44
RN01 1.0.74 / RN02 1.0.64 (BE6500) / RN04 1.0.94
RD01 1.0.52 / RD02 1.0.39 / RD03V2 2.0.12 / RD08 1.1.96

Other models/versions can be tried with the standalone script, but they are
not verified.

### How to use

* `Main menu -> 2 Connect to device`: `connect8.py` is tried first for the
  models listed above; older exploits are used as fallback.
* `Main menu -> 8 Other functions`:
  * `10` - one-click unlock + soft persistence (new firmware)
  * `11` - verify SSH and persistence after reboot
  * `12` - reinstall persistence only (after firmware upgrade / factory reset)
  * `13` - uninstall persistence

Command line (pure Python standard library, no pip install):

```
python3 miwifi_ssh_unlock.py --password 'your WEB admin password'
python3 miwifi_ssh_unlock.py --verify                 # quick check, no password
python3 miwifi_ssh_unlock.py --password '...' --verify # 7-point deep check
python3 miwifi_ssh_unlock.py --stok <stok> --persist-only --yes
python3 miwifi_ssh_unlock.py --stok <stok> --rollback --yes
```

SSH login uses `ssh -o HostKeyAlgorithms=+ssh-rsa root@<router-ip>` because
OpenSSH 8.8+ disables `ssh-rsa` by default while dropbear still uses it.

Persistence is installed as `/data/auto_ssh/auto_ssh.sh` plus a firewall
`include` (`uci commit firewall`), because `/etc` is ramfs and `/data` is
ubifs. Host keys are copied only after they are fully generated, and only
non-empty key files are restored on boot.

Only use this on a router you own or are explicitly authorized to modify.
Enabling SSH may void the warranty.

## 中文菜单

菜单默认显示中文，菜单编号和流程与英文版完全一致。Windows 的 `run.bat` 与
`!START.bat` 已切换到 UTF-8 代码页并设置 Python UTF-8 模式；Linux / macOS
直接运行 `./run.sh` 即可。

如需恢复英文菜单，在启动前设置环境变量 `XMIR_LANG=en`：

```
:: Windows CMD
set XMIR_LANG=en
run.bat
```

```
# Linux / macOS
XMIR_LANG=en ./run.sh
```

常用入口：主菜单 `2` 连接设备、`8` 其他功能；扩展菜单 `10`~`13` 为新固件
SSH 解锁 / 验证 / 重装固化 / 卸载固化。

### 扩展菜单 10~13 的执行条件

* **不需要**先执行主菜单 `2` 连接设备：新固件走 Web API 注入，不依赖已有 SSH。
* 路由器本身必须已经在 Web 后台完成初始化向导（`inited=1`），脚本会自动检查并拒绝未初始化的设备。
* 目标 IP 使用主菜单 `1` 设置的值，不再固定为 `192.168.31.1`。
* `10` / `12` / `13` 会在执行时提示输入 **WEB 后台密码**（不回显，仅通过临时环境变量传给子进程，不落盘）。
* `11` 直接回车只做快速检查（22 端口 + `fac_info`，无需密码）；输入后台密码则做 7 项深度体检（脚本、落盘、host key、nvram、监听等）。
