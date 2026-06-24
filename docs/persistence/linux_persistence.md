# Linux Persistence

## 基本信息
- 分类：权限维持
- 风险等级：未评估
- 适用场景：红队授权测试

## 技术说明
## ### Linux 持久化方法
1. **Cron 定时任务**
- 写入 `crontab -e`、`/etc/crontab`、`/etc/cron.d/`、`/etc/cron.hourly/` 等目录，配合 `@reboot` 实现开机启动。
2. **Systemd 服务**
- 在 `/etc/systemd/system/` 创建 `.service` 单元，启用后实现开机或定时触发。
3. **启动脚本修改**
- 修改 `/etc/rc.local`、`/etc/init.d/` 下的脚本，或在 `.bashrc`、`.bash_profile`、`/etc/profile` 等 shell 配置文件中添加命令。
4. **SSH 后门与信任公钥**
- 将攻击者公钥写入 `~/.ssh/authorized_keys`，实现免密登录。
- 修改 sshd 配置，开启反向隧道或创建恶意的 `.ssh/rc`。
5. **PAM 认证后门**
- 修改 PAM 模块（如 `pam_unix.so`），记录明文密码或接受万能密码。
6. **Rootkit / 内核模块 / LD_PRELOAD**
- 加载内核模块隐藏进程、文件，或通过 `LD_PRELOAD` 劫持系统调用。
7. **Superuser 配置滥用**
- 在 `/etc/sudoers` 中配置 `NOPASSWD` 让低权用户以 root 权限执行特定命令。
8. **inetd / xinetd 服务**
- 添加网络监听服务，收到特定网络包后反弹 shell。

## 注意事项
- 仅限授权环境测试