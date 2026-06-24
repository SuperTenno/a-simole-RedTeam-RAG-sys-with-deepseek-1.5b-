# NTDLL Unhooking

## 原理
EDR 常 Hook NTDLL API，通过重新映射原始 ntdll.dll 可绕过。

## 技术要点
- 使用 `NtMapViewOfSection`
- 恢复 `.text` 段