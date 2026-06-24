# Database Getkey Byvuls

## 基本信息
- 分类：内网渗透
- 风险等级：高
- 适用场景：红队授权测试

## 技术说明
### 💥 利用应用漏洞直接读取或窃取数据库漏洞
如果当前应用存在你之前提到的 Java 框架漏洞，可以直接用来获取密码。
- **Fastjson / Jackson 反序列化** → 拿到 RCE，直接 `cat /etc/my.cnf` 或查看环境变量。
- **Struts2 OGNL 注入** → 执行系统命令，翻找数据库配置文件。
- **Spring Cloud Config Server** → 如果配置中心权限失控，通过 `/{app}/{profile}` API 直接下载含明文密码的配置。

## 注意事项
- 仅限授权环境测试