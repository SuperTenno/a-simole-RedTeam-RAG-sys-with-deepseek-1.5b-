# Database Getkey Byatk

## 基本信息
- 分类：内网渗透
- 风险等级：未评估
- 适用场景：红队授权测试

## 技术说明
### 🔑 直接针对数据库的攻击与绕过
- **利用已知漏洞获取哈希**
- **MySQL UDF 提权**拿到系统权限后，提取 `user.MYD` 文件。
- **SQL Server** 通过 `xp_cmdshell` 或 `sp_OACreate` 执行系统命令读取 SAM/NTDS.dit 中的哈希，或直接利用 **PowerUpSQL** 寻找弱密码实例。
- **嗅探与中间人攻击**
- 内网 ARP 欺骗后，配合 **Wireshark** 或 **tcpdump** 抓取认证握手包（如 MySQL 的 `mysql_native_password`、SQL Server 的 NTLM 验证）。
- 针对未启用 SSL 的 **MongoDB**、**Redis**（你之前问过）等，抓取明文密码。
- 工具：**bettercap**、**Ettercap**。
- **爆破与默认口令**
- **内网专用字典**：结合公司名、项目名、常见弱口令生成。
- 工具：**hydra**、**medusa**、**Ncrack**、**MSF 的 `auxiliary/scanner/mssql/mssql_login`**。
- 注意爆破的速率和锁定策略，避免触发告警。
- **从数据库自身存储中获取**
- **MySQL**：拿到文件权限后 `SELECT LOAD_FILE('/etc/my.cnf');`，或直接 `SELECT * FROM mysql.user;` 获取 `authentication_string` 并尝试破解。
- **SQL Server**：获取 `sys.sql_logins` 中的密码哈希（`PWDCOMPARE` 可能对较新版本无效，但可用 `xp_instance_regread` 读取加密密钥）。
---

## 注意事项
- 仅限授权环境测试