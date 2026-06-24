# Redis Soft Vuls

## 基本信息
- 分类：漏洞和技术概念
- 风险等级：高
- 适用场景：红队授权测试

## 技术说明
### redis软件安全漏洞（CVE）
#### 📦 Redis 核心漏洞
*   **RCE (远程代码执行)**：例如 `CVE-2025-49844` (RediShell)，Lua脚本沙盒逃逸；`CVE-2024-46981`，Lua垃圾回收器UAF漏洞；`CVE-2025-62507`，`XACKDEL`命令栈溢出；`CVE-2026-25243`，`RESTORE`命令内存非法访问。
*   **DoS (拒绝服务)**：例如 `CVE-2025-21605`，输出缓冲区内存耗尽；`CVE-2025-48367`，IP协议错误导致DoS。
*   **权限提升**：例如 `CVE-2025-46818`，跨用户Lua脚本执行。
#### 🧩 模块漏洞
*   **RedisBloom**：例如 `CVE-2024-55656` (`CMS.INITBYDIM` 整数溢出)、`CVE-2026-25589` (`RESTORE` 命令输入验证不足)。
*   **RediSearch**：例如 `CVE-2024-51737` (`FT.SEARCH` 等命令整数溢出)。
*   **RedisTimeSeries**：例如 `CVE-2024-51480` (`TS.QUERYINDEX` 等命令整数溢出)、`CVE-2026-25588` (`RESTORE` 命令内存非法访问)。

## 注意事项
- 仅限授权环境测试