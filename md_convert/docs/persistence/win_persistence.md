# Win Persistence

## 基本信息
- 分类：权限维持
- 风险等级：未评估
- 适用场景：红队授权测试

## 技术说明
## ### 一、Windows 持久化方法
1.**注册表自启动项**
- 路 径 示 例 ： `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` 、
`HKLM\Software\Microsoft\Windows\CurrentVersion\Run` 、 `RunOnce` 、
`RunServices` 等。
- 也可修改 `Winlogon\Shell`、`Winlogon\Userinit`、`AppInit_DLLs` 等实现加
载。
2.**启动文件夹**
- 当 前 用 户 ：
`C:\Users\<username>\AppData\Roaming\Microsoft\Windows\Start
Menu\Programs\Startup`
- 所 有 用 户 ： `C:\ProgramData\Microsoft\Windows\Start
Menu\Programs\Startup`
3.**计划任务 (ScheduledTasks)**
- 使用 `schtasks` 创建系统启动、用户登录或特定时间触发的任务，可配合
COM 对象、脚本执行。
4.**Windows 服务 (Services)**
- 通过 `sccreate` 注册服务并设为自启动，或替换已有服务 binPath。
5.**WMI 事件订阅 (WMIEventSubscription)**
- 创建永久的事件过滤器、消费者和绑定，在系统启动、进程创建等事件时
触发脚本或 payload，属于典型的无文件持久化。
6.**DLL 劫持与侧加载**
- 利用系统或合法程序的 DLL 搜索顺序，将恶意 DLL 放置于优先加载的目
录，常见于桌面应用或杀软白利用。
7.**COM 对象劫持**
- 替换掉高权限进程会调用的 COMCLSID 指向的 DLL，当该 COM 被激活时
自动执行。
8.**镜像劫持 (IFEO)**
- 在注册表 `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image
FileExecutionOptions` 下通过 `Debugger` 键劫持特定进程启动。
9.**快捷方式修改 /LNK 文件后门**
- 修改桌面或开始菜单的快捷方式，在目标路径后再附加执行命令。
10.**BITS 任务**
- 使用 `bitsadmin` 创建后台智能传输服务作业，长期维持下载或执行。
11.**辅助功能后门 (如粘滞键)**
- 将 `sethc.exe`、`utilman.exe` 等替换为 cmd.exe，从登录屏幕触发 SYSTEM
权限 shell（常配合 RDP）。
12.**屏幕保护程序**
- 修改注册表 `HKCU\ControlPanel\Desktop\SCRNSAVE.EXE` 指向恶意程序。
13.**MSI 包 /WMI 脚本组件**
- 构造自启动 MSI 文件或注册永久的脚本组件实现代码执行。

## 注意事项
- 仅限授权环境测试