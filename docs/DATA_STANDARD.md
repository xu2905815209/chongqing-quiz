# 题库数据标准

文件：`data/questions.json`，UTF-8，JSON 数组，按年份升序、题号升序排列。

## 每题字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| year | int | 是 | 真题年份，如 2024 |
| number | int | 是 | 该年卷内选择题题号，从 1 开始 |
| stem | string | 是 | 题干。**括号里必须填答案字母**，格式 `（ B ）`（全角括号，字母两侧可有空格） |
| options | object | 是 | `{"A":"...","B":"...","C":"...","D":"..."}`，至少 A–D，有 E 就加 E |
| answer | string | 是 | 正确选项字母，大写，如 `"B"`；多选写 `"AB"` |
| source | string | 是 | 来源，如 `重庆大学2024年专业课真题` |
| id | string | 否 | 稳定唯一 ID，缺省用 `year-number`；改题干不要改 id（生题标记靠它） |
| explanation | string | 否 | 解析（有才填，不要编造） |

## 硬性规则

1. stem 括号内的字母必须与 answer 完全一致（校验脚本会查）。
2. answer 必须是 options 里存在的键。
3. 同一年份 number 不重复。
4. 选项文本不要带 `A.` 前缀（前端自动加），不要带首尾空格。
5. 题干/选项里的公式、符号尽量用 Unicode 文本表达（如 ²、√、≤、π），不要贴图片链接。
6. 原卷题干括号原本是空的（`（ ）`），填入答案后变成 `（ B ）`；原卷没有括号的，在题干末尾加 `（ B ）`。
7. 答案不确定的题：answer 留空字符串、stem 括号留空，并在 Issue 里列出年份+题号报告，不要猜。

## 示例

```json
[{"year":2024,"number":1,"stem":"下列说法正确的是（ B ）。",
  "options":{"A":"...","B":"...","C":"...","D":"..."},
  "answer":"B","source":"重庆大学2024年专业课真题"}]
```

## 提交前校验

```bash
python3 scripts/validate_questions.py data/questions.json
```
