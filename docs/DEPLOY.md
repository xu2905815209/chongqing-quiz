# 部署说明

服务端是零依赖 Python 标准库程序，监听本机端口，由 Caddy/Nginx 反代并提供 HTTPS。

## 服务器上

```bash
mkdir -p /opt/quiz
cp app/server.py app/index.html /opt/quiz/
cp data/questions.json /opt/quiz/questions.json   # 或占位题
# systemd 服务 quiz，环境变量 QUIZ_PORT=8090 QUIZ_PASSWORD=<访问密码>
systemctl enable --now quiz
```

Caddy 配置：

```
quiz.example.com {
	reverse_proxy 127.0.0.1:8090
}
```

## 一键部署（维护者本机）

```bash
cp deploy.local.env.example deploy.local.env  # 填服务器与密码，此文件不进仓库
./deploy.sh
```

`deploy.sh` 会：优先用 `data/questions.json`（校验通过才用），否则用占位题；
上传 app 与题库到服务器并重启服务，做健康检查。
