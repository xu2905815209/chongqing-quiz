# 重庆大学真题选择题速刷 · 考前急救包

2013–2025 重庆大学专业课真题选择题速刷站。**考前突击、只记忆不做题**：
每道题题干括号里直接给出答案字母，正确选项标红加粗，打开就能背。

线上地址：https://quiz.castillo.cc.cd/（访问密码由站长分发，不写在仓库里）

题库：`data/questions.json`，300 题（2013–2025，重庆大学825机械设计基础），
由原始合订本逐题提取、答案逐题求解并复核。
原始 PDF（83MB 合订本）在 Release 附件里：
[v0.1-source](https://github.com/xu2905815209/chongqing-quiz/releases/tag/v0.1-source)

## 功能

- 列表速刷：按年份筛选（带题量）、全文搜索、顺序浏览
- 单题突击：一题一屏，键盘 ← → 切换
- 只看生题：标记「☆ 生题 / ✓ 已掌握」，进度保存在本机浏览器，考前只看生题
- 隐藏答案自测开关（默认显示答案）、随机顺序、字号调节、深色模式、移动端优先
- 服务端密码门禁：未登录拿不到题库数据（不是前端藏答案）

## 结构

```
app/server.py                 服务端（Python 标准库，零依赖）
app/index.html                前端页面（单文件）
app/questions.placeholder.json 占位测试题（真实题库到位前用）
data/questions.json           真实题库（格式见 docs/DATA_STANDARD.md）
scripts/validate_questions.py 题库校验（提交数据前必须跑）
scripts/deploy.sh             部署脚本（配置走环境变量，见 docs/DEPLOY.md）
docs/DATA_STANDARD.md         题库数据标准
docs/COLLABORATION.md         协作规范（Muse / Codex / 人）
docs/DEPLOY.md                部署说明
AGENTS.md                     AI 协作者入口（先读这个）
```

## 本地运行

```bash
QUIZ_PASSWORD=your-password QUIZ_PORT=8090 python3 app/server.py
# 打开 http://127.0.0.1:8090/ （本地 http 下 cookie 的 Secure 属性会导致登录态不保存，
# 仅验证页面可用；正式环境走 HTTPS 反代）
```

## 协作

本仓库由 Muse（部署/运维/题库同步）与用户电脑上的 Codex（复杂功能/数据审计）协同维护，
任务走 GitHub Issues，规范见 [docs/COLLABORATION.md](docs/COLLABORATION.md) 与 [AGENTS.md](AGENTS.md)。
