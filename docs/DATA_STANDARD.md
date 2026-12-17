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
| id | string | 是 | 稳定唯一 ID，格式 `cqu825-年份-题号`（如 `cqu825-2024-01`）；改题干不要改 id（错题/进度记录靠它） |
| module | string | 是 | 原卷模块：`mechanism` 机械原理 / `design` 机械设计，由 source 建立；2024/2025 卷 1–10 原理、11–25 设计 |
| chapter_id | string | 是 | 章节 ID，见下方章节目录，稳定不变 |
| chapter | string | 是 | 中文章节名，必须与 chapter_id 对应 |
| explanation | string | 否 | 解析（有才填，不要编造） |

## 硬性规则

1. stem 括号内的字母必须与 answer 完全一致（校验脚本会查）。这是数据层校验锚点；前端展示时把括号答案留空，用户作答后才反馈，答题前 DOM/辅助技术都读不到答案。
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

## 带图题

- 题图放 `data/images/`，命名 `年份-题号.png`（如 `2022-3.png`），题目加 `"image": "images/2022-3.png"`，前端在题干下方显示、可点开看大图。
- 选项是图的题加 `"option_images": {"A":"images/2019-5-A.png", ...}`，图片显示在对应选项旁。
- 图片从原卷裁切，保留清晰度、去掉无关题干；服务端登录后才提供图片，未登录拿不到。

## 章节目录（18 章）

| module | string | 是 | 原卷模块：`mechanism` 机械原理 / `design` 机械设计，由 source 建立；2024/2025 卷 1–10 原理、11–25 设计 |
| chapter_id | 章节 |
|---|---|
| mech-structure | 机构组成与自由度 |
| linkage | 平面连杆机构 |
| cam | 凸轮机构 |
| gear-geometry | 齿轮啮合原理与几何 |
| gear-train | 轮系 |
| intermittent | 其他常用机构（间歇/螺旋等） |
| dynamics-balance | 机械运转、调速与平衡 |
| design-basics | 机械设计总论（强度/摩擦磨损润滑/材料） |
| threaded-joint | 螺纹连接 |
| key-pin-joint | 键、花键与销连接 |
| belt-drive | 带传动 |
| chain-drive | 链传动 |
| gear-design | 齿轮传动设计与强度 |
| worm-drive | 蜗杆传动 |
| shaft | 轴 |
| rolling-bearing | 滚动轴承 |
| sliding-bearing | 滑动轴承 |
| coupling-spring | 联轴器、离合器与弹簧 |

口径：齿轮几何（渐开线/模数/变位/重合度/中心距）归 gear-geometry；齿轮受力/强度/失效/材料归 gear-design。跨章题按最主要考点归一章。跨年重现题保留各年原题，不去重。
