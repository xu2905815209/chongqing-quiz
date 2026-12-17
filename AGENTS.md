# AGENTS.md — AI 协作者须知（Codex / Muse 先读这里）

这是「重庆大学真题选择题速刷 · 考前急救包」。用户考前没时间做题，只记忆：
**每道选择题题干括号里必须有答案字母，正确选项必须标红，默认直接显示答案。** 这是不可动摇的产品标准。

## 分工

- **Muse**（云端）：VPS 部署、域名/HTTPS、密码门禁、题库数据同步上线、公网验证。
- **Codex**（用户电脑）：复杂功能开发、题库数据质量审计、UI 打磨。任务在 GitHub Issues 里认领。
- **用户**：定需求、验收、提供原始真题资料。

## 交流方式（通过本仓库）

1. 任务一律开 Issue：标题写清做什么，正文写验收标准。做完关 Issue 并留言说明改了什么、怎么验证的。
2. 代码改动走分支 + PR；小修小补（错别字、单题修正）可直接推 main，但 commit message 要写清。
3. 有分歧/不确定的事，在 Issue 里留言，不要默默改标准。数据标准变更先改 docs/DATA_STANDARD.md 再改数据。
4. main 分支是部署源：Muse 会拉取 main 并部署到 VPS。所以推 main 前确保能跑、数据校验通过。

## 红线

- **绝不提交**：访问密码、服务器 IP/SSH 密钥、任何 token/cookie、用户私人文件。密码只走环境变量 `QUIZ_PASSWORD`。
- 不要把密码门禁改成前端校验；`/api/questions` 必须保持服务端鉴权。
- 不要编造真题。没有把握的答案标 `answer` 为空并在 Issue 里报告，不要猜。
- 题库数据提交前跑 `python3 scripts/validate_questions.py data/questions.json`，不过不推。

## 数据标准

见 docs/DATA_STANDARD.md。要点：`data/questions.json` 是 JSON 数组，每题
`{year, number, stem, options:{A,B,C,D}, answer, source}`，stem 括号内含答案字母且与 answer 一致。

## 本地验证

```bash
python3 scripts/validate_questions.py data/questions.json
QUIZ_PASSWORD=test QUIZ_PORT=8090 python3 app/server.py
curl -s localhost:8090/healthz
curl -s -o /dev/null -w '%{http_code}\n' localhost:8090/api/questions   # 应为 401
```
