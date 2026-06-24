# Mac Persistence

## 基本信息
- 分类：权限维持
- 风险等级：未评估
- 适用场景：红队授权测试

## 技术说明
## ### macOS 持久化方法
1. **Launch Daemons / Launch Agents**
- 在 `/Library/LaunchDaemons`、`~/Library/LaunchAgents` 等目录放置 `.plist` 文件，以系统或用户态守护进程加载。
2. **Login Items (登录项)**
- 利用系统偏好设置或代码将应用加入登录启动项。
3. **Cron（旧版系统仍可用）**
- 类似 Linux 的 cron 定时任务。
4. **Shell 配置文件后门**
- 在 `.zshrc`、`.bash_profile` 中植入命令。
5. **修改 sudoers**
- 类似 Linux，授予无密码执行权限。

## 注意事项
- 仅限授权环境测试