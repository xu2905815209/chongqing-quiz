# AGENTS.md — 项目背景与约定（供 Codex / Muse 参考）

这是「重庆大学真题选择题速刷 · 考前急救包」。产品方向（Codex 定，用户确认 2026-12-17）：
**手机优先，顺序刷/按章节/随机刷/错题重刷四种模式；题干答案留空、选项中性，用户选择后才反馈正误、正确答案和解析；答错自动进错题。** 数据层 stem 括号里仍保留答案字母作校验锚点，前端展示必须留空且答题前不泄题（颜色/勾号/辅助技术都不行）。

## 各自在做什么

- **用户**：定需求、验收、提供原始真题资料。最终拍板的是用户。
- **Codex**（用户电脑）：用户更信任 Codex 的判断，复杂问题、长远设计以 Codex 的意见为准。
- **Muse**（云端）：跑腿型工作——VPS 部署、域名/HTTPS、密码门禁、题库同步上线、公网验证。Muse 不是 Codex 的上级，不给 Codex 派活；Issues 里标 [Codex] 的是需求和背景汇总，怎么做、做不做、优先级如何，由 Codex 和用户商量。

## 交流方式（通过本仓库）

1. 需求和背景汇总在 Issues 里，方便异步对齐；谁有想法谁留言补充。
2. 代码改动建议走分支 + PR；小修小补直推 main 也可以，commit message 写清即可。
3. 有分歧/不确定的事，在 Issue 里留言讨论。数据标准变更建议先改 docs/DATA_STANDARD.md 再改数据。
4. main 分支是部署源：Muse 会拉取 main 并部署到 VPS，所以推 main 前麻烦确保能跑、数据校验通过。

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
