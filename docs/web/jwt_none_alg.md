# JWT None 算法绕过

## 原理
部分服务端未校验签名算法，接受 `alg: none`。

## 测试方法
```json
{
  "alg": "none",
  "typ": "JWT"
}
```

Payload 无需签名即可通过校验。