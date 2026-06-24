# Database Getkey Fromconfig

## 基本信息
- 分类：内网渗透
- 风险等级：未评估
- 适用场景：红队授权测试

## 技术说明
### 🔍 从数据库配置文件和代码中被动收集密码
这是最常用且相对隐蔽的方式，因为你只需要读取文件，无需直接攻击数据库。
- **Web 应用配置文件**
- **Java 应用**：`application.properties`、`application.yml` 中的 `spring.datasource.password`。
- **.NET 应用**：`web.config`、`app.config` 中的 `<connectionStrings>` 节点。
- **PHP 应用**：`config.php`、`.env` 文件。
- **搜索命令**（Windows 举例）：
```cmd
findstr /s /i "password=" C:\inetpub\*.config
findstr /s /i "jdbc:" C:\apps\*.properties
```
- **第三方组件配置**
很多连接池（如 Tomcat 的 `server.xml` 中的 `<Resource>`、Proxool、Druid）的配置文件里直接存有明文密码。
- **数据库连接工具**（如 Navicat、DBeaver）
- Navicat 的连接信息存储在注册表或导出的 `.ncx` 文件中，密码可逆。
- 工具：**NavicatCrypto**、**navicat_password_decrypt**（GitHub有开源脚本）。
- **备份文件与源码泄露**
`.git` 目录泄露、`.svn`、`www.zip` 等可能包含完整的数据库配置文件。
---

## 注意事项
- 仅限授权环境测试