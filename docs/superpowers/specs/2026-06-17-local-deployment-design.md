# Local Deployment Design — Windows Docker Desktop

## 目标

在 Windows 上通过 Docker Desktop 启动 QAD-MultiGuard 完整开发栈（API + PostgreSQL + Redis + Nginx）。

## 范围

- Docker Compose 完整栈启动（CPU 模式，不含 GPU LLM 服务）
- 自签名 SSL 证书生成
- 数据库 Schema 初始化
- 健康验证 & Android Studio 调试接入

## 不在范围

- LLM 推理服务（需要 GPU）
- 生产级 SSL 证书配置
- FCM/SMS 外部服务配置
- Android APK 构建

## 架构

```
Docker (campus_safety_net)
├── nginx (80, 443) → proxy → api:8000
├── api (8000) → db:5432, redis:6379
├── db (5432) — PostgreSQL 15-alpine
└── redis (6379) — Redis 7-alpine
```

## 步骤

1. 验证 Docker Desktop 运行状态
2. 生成自签名 SSL 证书（Docker openssl 临时容器）
3. 创建持久化目录
4. docker compose up -d 启动全部服务
5. 初始化 PostgreSQL schema
6. 健康检查 & API 文档可访问性验证

## 验证标准

- `curl http://localhost:8000/health` 返回 `{"status":"healthy"}`
- 浏览器可访问 `http://localhost:8000/docs`
- Android Studio 可通过 `http://10.0.2.2:8000` 连接 API
