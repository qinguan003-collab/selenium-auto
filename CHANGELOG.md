# selenium-auto 变更日志（v1.1.0 起）

> 自 v2.0.0（2026-12-19）起从 SKILL.md 迁出到本文件；最新条目在最上。

### v2.0.1 — 2026-12-20（回归复盘 · 日志标记采集统一 strip 行首空白，消除双闸误判 FAIL 隐患）

- **改了哪些文件**：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`_extract_output_evidence()` 收集 `[ASSERT]`/`[INFO]`/`[WARN]` 三行由 `ln.startswith()` 改为 `ln.strip().startswith()`；改前备份 `artifacts\run_cases.py.bak_v2.0.0`）。`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 2.0.0 → 2.0.1；「实战经验（通用规则）· 回归系统」节追加 1 条「日志标记采集先 strip 行首空白」；改前备份 `artifacts\SKILL.md.bak_v2.0.0`）。本变更日志。新增探针 `probes\probe_v2001_output_strip.py`。
- **改前 → 改后**：改前 `_extract_output_evidence()` 里结果行判定（FAIL/BLOCKED/PASS）用 `ln.strip().startswith()`，但 `[ASSERT]`/`[INFO]`/`[WARN]` 三行采集用 `ln.startswith()`——口径不一致。若 worker 输出带前导空白/制表符（缩进 print、异常回显、被包装输出），三类标记全丢：① v1.3.26 的 PASS 双闸因 0 条 `[ASSERT] PASS` 把合法 PASS 误判成 FAIL；② helper 的容错 `[WARN]` 静默丢失，报告无法记观察项。探针构造 4 行带前导空白的合法标记，改前实测 `asserts=0/notes=0/warnings=0`（`PROBE_RESULT: FAIL`），改后 `asserts=2/notes=1/warnings=1`（`PROBE_RESULT: PASS`），与结果行判定口径一致。
- **为什么改**：本轮初跑 5 条（BIZ-02、EXC-01、ACC-02、AUTH-02、BIZ-01，四层齐全）**5/5 PASS**、0 失败 0 阻塞 0 dump_failure，无页面级失败可修；按「无失败轮也要主动反思找加固点」的闭环约定，审查输出解析层时发现这是所有用例结果正确性的最后一道parse闸——一旦 worker 输出格式微变，双闸会误杀合法用例并污染题库轮换，属必须堵住的健壮性缺口，且与 v1.3.33（结果行精确匹配）、v1.3.26（PASS 双闸）同一类「无人值守误判」防护。
- **版本号**：2.0.0 → **2.0.1**。
- **回归验证**：① 探针 `probes\probe_v2001_output_strip.py` 改前 `PROBE_RESULT: FAIL` → 改后 `PROBE_RESULT: PASS`；② `py_compile` 语法检查通过；③ 改后整批 `--ids BIZ-02,EXC-01,ACC-02,AUTH-02,BIZ-01 --tag reverify_v2001` 见 `reports\report_20261220_200000.md`（同 5 条回归确认等价）。

### v2.0.0 — 2026-12-19（文档结构重构：变更日志迁出 + 经验分层 + 通用规则晋升）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.34 → 2.0.0；删除 245-777 行的「实战经验」明细与「变更日志」，替换为精简的「实战经验（通用规则）」+ 指向本文件与 `references/experience-archive.md` 的指针；旧版快照 `SKILL.md.bak_v1.3.34`）。新增 `CHANGELOG.md`（本文件，含 v1.1.0–v1.3.34 全部历史条目）与 `references/experience-archive.md`（站点档案、历次轮换进度、一次性实测数据的原文归档）。35 个历史 `SKILL.md.bak_*` 移入 `archive/`，根目录只留最近 3 个备份。
- **为什么改**：从 v1.1.0 到 v1.3.34 三天内 SKILL.md 从 17KB 涨到 203KB / 777 行——每小时一轮回归每轮追加一条「本轮实测」，变更日志占了后半本（419-777 行），还出现两份重复的「第一版边界（MVP）」。主文档读取成本膨胀，一次性实测数据淹没通用规则。本次按自动化工作流复盘结论做结构治理：主文档只留跨站点通用规则，历史与站点明细归档到 references/，变更记录迁到 CHANGELOG.md。
- **经验晋升规则（写回时遵守）**：一次性实测数据 / 站点特定定位器 / 轮换进度 → 追加到 `references/experience-archive.md`；跨站点通用规则（≥2 次复现或明确通用）→ 更新 SKILL.md 的「实战经验（通用规则）」节，改前先查重；每次改动写进本文件顶部并升 version。
- **调度同步**：定时任务「selenium-auto 回归复盘」由每小时一次改为每日一次（20:00）；prompt 修正输入文件名 `feed.md` → `sites.csv`。

---

## 变更日志

### v1.3.34 — 2026-12-19（回归复盘 · 系统代理失效 ERR_PROXY_CONNECTION_FAILED：Chrome 绕过代理 + 网络级失败归 ENVFAIL）

- **改了哪些文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.33 → 1.3.34；新增「实战经验（2026-12-19 · 系统代理失效）」4 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.33`）。`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\helper\selenium_helper.py`（`start_browser()` 新增 `no_proxy` 形参 + 环境变量 `SELENIUM_AUTO_NO_PROXY`，为真时加 `--no-proxy-server`/`--proxy-bypass-list=*`；备份 `artifacts\selenium_helper.py.bak_v1.3.33`）。`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`make_env()` 注入 `SELENIUM_AUTO_NO_PROXY=1`；新增 `_NETWORK_ERR_RE` 并在 `_is_env_failure()` 里把「网络错误 + 0 断言」归 ENVFAIL、ENVFAIL detail 取网络错误行；备份 `artifacts\run_cases.py.bak_v1.3.33`）。新增探针 `probes\probe_v1334_proxy_bypass.py`。
- **改前 → 改后**：改前——Windows 系统代理 `127.0.0.1:7890` 启用但无监听，Chrome 继承后 5 条用例全部 `main=0.2s`、0 断言、`ERR_PROXY_CONNECTION_FAILED`，被 runner 写成普通 FAIL 写回 cases.json（run_count+1、last_status=FAIL）；curl 直连同站 200 证明站点正常。改后——① helper 让无人值守 Chrome 显式绕过系统代理，站点正常打开；② 即便网络级失败再发生，「0 断言 + `net::ERR_*`」归 ENVFAIL、不写回题库、整轮中止退 3；③ 被污染的 5 条按 run_history 回滚。
- **为什么改**：本轮初跑 5 条（AUTH-02、BIZ-01、EXC-02、ACC-01、AUTH-01，四层齐全）**0/5 PASS、5 条同因 FAIL**，是典型的「环境级失败被误判成用例失败」——若放任，下一轮换会把假 FAIL 当历史、无人值守汇总会误报站点回归劣化；且系统代理不受 app 控制、无人值守不能弹窗改设置，只能从「Chrome 不继承代理」和「正确归类」两头堵。
- **版本号**：1.3.33 → **1.3.34**。
- **回归验证**：探针 `probes\probe_v1334_proxy_bypass.py` 三路分类 + make_env 注入全 PASS；helper `no_proxy=True` 打开站点 `title='传智播客'`、`#keywords` 存在；改后整批 `--ids <本轮5条> --tag reverify_v1334` → 5/5 PASS（43.0s，skill_version=1.3.34），结果见 `reports\report_20261219_220421.md`。

### v1.3.33 — 2026-12-18（回归复盘 · 结果判定只认独立结果行，BLOCKED/FAIL 优先于 PASS 子串）

- **改了哪些文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.32 → 1.3.33；「实战经验（2026-12-18 回归复盘）」追加 3 条：独立结果行判定、结论/论据口诀、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.32`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（改前备份 `artifacts\run_cases.py.bak_v1.3.32`）——`run_case()` 结果判定由 `if "[RESULT] PASS" in out`（子串）改为三类结果行行首 `startswith` 精确匹配，判定顺序 BLOCKED → FAIL → PASS（v1.3.26 双闸保留）→ 无结果行记 FAIL。新增探针 `probes\probe_v1333_result_line.py`（临时目录 + 桩 worker，不访问站点）。
- **改前 → 改后**：改前 ① worker 打印 `[RESULT] BLOCKED: 遇到人机验证`（rc=2）+ 同屏 `[INFO]` 含 `[RESULT] PASS` 子串 → 误判成 **FAIL**（detail「[RESULT] PASS 但进程退出码=2」），BLOCKED 语义丢失、不会被写 blocked 退出轮换；② 明确 `[RESULT] FAIL` 时 detail 被 PASS 分支的「退出码=N」覆盖，真实失败原因丢失。改后：结果行按行首精确匹配、BLOCKED/FAIL 结果行优先 → 探针四路 A=FAIL(真实原因)、B=BLOCKED、C=PASS、D=FAIL 全对。
- **为什么改**：本轮初跑 5 条（AUTH-01、ACC-01、BIZ-02、EXC-01、ACC-02，四层齐全）**5/5 PASS**（11.7/7.9/7.8/8.1/7.1s；`browser_start` 0.7–1.2s；`main` 3.3–7.7s；`warmup_s=2.4`；`elapsed_s=48.5 / 540`；`warnings_total=0`；notes 仅 AUTH-01 `captcha_present=False`），0 失败 0 阻塞 0 dump_failure，无页面级失败可修；复盘「无人值守如何避免误判全绿」时发现：判断 PASS 用的是子串包含，而 BLOCKED/FAIL 结果行在 PASS 分支被忽略——这是所有用例结果正确性的最后一道闸，一旦误判会污染题库状态（凭据阻塞被反复提交）并让汇总失真，属必须堵住的健壮性缺口。
- **版本号**：1.3.32 → **1.3.33**。
- **回归验证**：① 探针 `probes\probe_v1333_result_line.py` 改前 `RESULT_MAP={A:FAIL,B:FAIL,C:PASS,D:FAIL}`、`PROBE_RESULT: FAIL`（B 被误判）→ 改后 `RESULT_MAP={A:FAIL,B:BLOCKED,C:PASS,D:FAIL}`、`PROBE_RESULT: PASS`；② 改后整批 `--ids AUTH-01,ACC-01,BIZ-02,EXC-01,ACC-02 --tag reverify_v1333` → 见 `reports\report_20261218_232200.md`。

### v1.3.32 — 2026-12-18（回归复盘 · 预算/单条超时环境变量预检退出码 2 + 预热超时纳入整轮预算）

- **改了哪些文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.31 → 1.3.32；「实战经验（2026-12-18 回归复盘）」追加 2 条：环境变量脏值预检、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.31`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（旧版备份 `artifacts\run_cases.py.bak_v1.3.31`）——新增 `parse_env_int(name, default, lo=1, hi=ENV_INT_MAX=600)`；模块级 `CASE_TIMEOUT = 150` / `TOTAL_BUDGET = 540` 改为默认值；`main()` 开头校验 `REGRESSION_CASE_TIMEOUT` / `REGRESSION_TOTAL_BUDGET`，非法即打印错误并 `return 2`（不跑用例、不改题库）；`warm_timeout = max(1, min(120, int(TOTAL_BUDGET - 已用)))`。新增探针 `probes\probe_v1332_env_int.py`（临时沙箱 + 桩 worker，不访问站点）。
- **改前 → 改后**：改前 ① `REGRESSION_TOTAL_BUDGET=abc` → 导入阶段 `ValueError` traceback、rc=1；② `REGRESSION_CASE_TIMEOUT=0` → 静默接受（`max(1, 0)` 钳成 1s）并跑用例、写回 `cases.json`；③ `REGRESSION_TOTAL_BUDGET=99999` → 静默接受，突破 10 分钟约束 → 改后三种取值全部 `rc=2`、无 traceback、沙箱题库未动、无 history；合法对照 `25/3` 仍 `rc=0`。
- **为什么改**：本轮初跑 5 条（EXC-01、ACC-02、AUTH-02、BIZ-01、EXC-02，四层齐全）**5/5 PASS**（8.0/8.2/9.4/12.0/7.3s；`browser_start` 0.7/0.7/2.1/0.7/0.7s；`main` 4.5/4.7/4.5/8.5/3.8s；`warmup_s=1.4`；`elapsed_s=49.8 / 540`；`warnings_total=0`；`notes` 仅 BIZ-01 已有的 JS click 兜底 INFO），0 失败 0 阻塞 0 dump_failure，无定位器/断言可修；复盘「退出码 2 覆盖哪些输入错误」时发现 v1.3.29（`--tag`/`--pick`）、v1.3.30（sites.csv 字段）都做了参数预检，但同属 runner 输入的两个环境变量仍在模块导入时裸 `int()`，属预检盲区，且与「退出码 0/1/2/3 语义」不一致（traceback 退 1 会被误读成「有未通过」）。
- **版本号**：1.3.31 → **1.3.32**。
- **回归验证**：① 探针 `probes\probe_v1332_env_int.py` 改前 `A/B/C ok=False、PROBE_RESULT: FAIL` → 改后 A/B/C 全 `rc=2 traceback=False cases_changed=False history=0`、D `rc=0`，`PROBE_RESULT: PASS`；② 改后整批复验 `--ids EXC-01,ACC-02,AUTH-02,BIZ-01,EXC-02 --tag reverify_v1332` → 见 `reports\report_20261218_220500.md`。

### v1.3.31 — 2026-12-18（回归复盘 · 点击/JS 点击触发导航的 load 超时容忍：helper wait_url/js_click/url + BIZ-01 改用）

- **改了哪些文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.30 → 1.3.31；「实战经验（2026-12-18 回归复盘）」追加 2 条：点击导航 load 超时容忍、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.30`）。`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\helper\selenium_helper.py`（`Page` 新增 `_current_url_safe()` / `url()` / `wait_url()` / `js_click()`；改前备份 `artifacts\selenium_helper.py.bak_v1.3.30`）。`D:\work\2026-12-16-09-09-39\scripts\regression\workers\biz01_home_list.py`（删手写 `_wait_url` + `import time`，改走 `p.wait_url`/`p.js_click`/`p.url`；备份 `artifacts\biz01_home_list.py.bak_v1.3.30`）；`cases.json` 的 BIZ-01 `steps`/`five.异常路径` 同步 hover 换显隐 + 详情页外链 load 超时容忍说明。新增探针 `probes\probe_v1331_wait_url.py`。
- **改前 → 改后**：改前 BIZ-01 原生 click 丢点击后走 `p.driver.execute_script("arguments[0].click();", target)` 触发导航，紧随的手写 `_wait_url` 直接读 `p.driver.current_url`，新详情页被 `http://wpa.b.qq.com/cgi/wpa.php`、`http://s4.cnzz.com/z_stat.php` 等外链拖住 load，撞 `page_load_timeout=30s` 抛 `TimeoutException: Timed out receiving message from renderer: 30.000` → 用例 FAIL（`main=45.6s`）；改后 `wait_url()`/`js_click()` 捕获 TimeoutException → 打 `[WARN] …已中止剩余加载继续` + `window.stop()` 后按 URL/断言判页面（`url()` 同容忍），探针假 driver 首读抛 30s 超时 → `wait_url_ok=True stops=1`、`js_click_stops=1`。
- **为什么改**：本轮初跑 5 条（BIZ-01、EXC-02、AUTH-01、ACC-01、BIZ-02，四层齐全）**4/5 PASS / 1 FAIL（BIZ-01）**；BIZ-01 现场 `artifacts\BIZ-01_20261218_205819.png` 详情页已完整渲染、URL 已到 `/common/loan/loaninfoview#?id=6766`、HTML 有 `<a class="logo mar-15" href="/">`、同脚本单跑 PASS（main 10.2s）→ 属等待健壮性缺口（helper 只对 `Page.open()` 容忍 load 超时，点击触发导航未覆盖），非定位失效 / 功能 bug / 站点改版。
- **版本号**：1.3.30 → **1.3.31**。
- **回归验证**：① 探针 `probes\probe_v1331_wait_url.py` → `PROBE_RESULT: PASS`；② 单例 `--ids BIZ-01 --tag reverify_v1331_biz01` → PASS（11.8s，main 8.3s，9 断言，`notes` 记 JS click 兜底、`warnings` 空）；③ 整批 `--ids BIZ-01,EXC-02,AUTH-01,ACC-01,BIZ-02 --tag reverify_v1331` → **5/5 PASS**（11.4/6.8/11.0/6.9/6.7s；skill_version=1.3.31；elapsed 47.1s；warnings_total=0；退出码 0）；详见 `reports\report_20261218_210600.md`。

### v1.3.30 — 2026-12-18（回归复盘 · sites.csv 必填字段/表头/重复站点ID 预检退出码 2）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.29 → 1.3.30；「实战经验（2026-12-18 回归复盘）」追加 2 条：sites.csv 必填字段预检、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.29`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（改前备份 `artifacts\run_cases.py.bak_v1.3.29`）——新增 `SitesConfigError` 与 `REQUIRED_SITE_FIELDS=("网址","账号","密码")`；`load_sites()` 校验表头必含三列、逐行校验网址/账号/密码非空（全空行跳过）、站点ID 重复报错（只报行号/字段名，不打印字段值）；`main()` 捕获 `SitesConfigError` → 打印「预检失败：…未改动 cases.json（退出码 2）」并 `return 2`。新增探针 `probes\probe_v1330_sites_fields.py`（桩 worker + 临时目录，不访问站点）。
- **改前 → 改后**：改前密码整格留空 → worker 抛 `RuntimeError 缺少环境变量` → `rc=1 / run_count=1 / last_status=FAIL`（假失败写回题库）；表头缺「密码」列 → `KeyError:'密码'` 未捕获 traceback；重复站点ID → 后行静默覆盖前行 → 改后三路全 `rc=2`、题库未动、输出不含账密，合法行对照仍 `rc=0 / run_count=1 / PASS`。
- **为什么改**：本轮 `sites.csv` 19:49 被更新为 4 行（新增第 4 个站点），输入表由人手工维护；初跑 5 条（ACC-01、BIZ-02、EXC-01、AUTH-02、ACC-02，四层齐全）**5/5 PASS**（6.2/6.4/7.6/7.7/7.7s；`browser_start` 全 0.6s；`main` 2.8/3.0/4.1/4.3/4.3s；`warmup_s=1.1s`；`elapsed_s=40.1 / 540`；`warnings_total=0`；notes 全空），0 失败 0 阻塞 0 dump_failure，无定位器/断言可修；复盘「输入表字段缺失时会怎样」时发现旧 `load_sites()` 只查网址，其余必填格缺失会让 runner 把配置错误写成用例 FAIL 或崩溃退出 1。
- **版本号**：1.3.29 → **1.3.30**。
- **回归验证**：① 探针 `probes\probe_v1330_sites_fields.py` 改前 A `rc=1/run_count=1/FAIL`、B `EXC:KeyError:'密码'`、`PROBE_RESULT: FAIL` → 改后 A/B/D 全 `rc=2`、题库未动、无泄露，C 合法对照 `rc=0/PASS`，`PROBE_RESULT: PASS`；② 整批 `--ids ACC-01,BIZ-02,EXC-01,AUTH-02,ACC-02 --tag reverify_v1330` → 见 `reports\report_20261218_200000.md`。

### v1.3.29 — 2026-12-18（回归复盘 · `--tag`/`--pick` 参数预检退出码 2 + 结果文件原子写盘）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.28 → 1.3.29；「实战经验（2026-12-18 回归复盘）」追加 4 条：`--tag` 文件名白名单、`--pick` 范围校验、结果原子写盘、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.28`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（改前备份 `artifacts\run_cases.py.bak_v1.3.28`）——新增 `_atomic_write_text(path, text)` 供 `save_cases` / `run_last.json` / `run_history` 三处共用；`main()` 在 `parse_args()` 后立即校验 `--tag`（须匹配 `[A-Za-z0-9_.-]{1,40}`）与 `--pick`（1–5），不通过打印原因并 `return 2`；`pick_cases(..., limit=args.pick)` 去掉 `max(1, min(5, …))` 静默钳制。新增探针 `probes\probe_v1329_bad_tag.py`（临时目录 + 桩替换 `resolve_python/warmup/run_case`，不访问站点）。
- **改前 → 改后**：改前 `--tag ../escape` / `a/b` → 用例已跑完、`cases.json` 已写回后写 history 抛 `FileNotFoundError`（退出码 1 撞车、history 丢失），`--tag reverify:v2` → 生成无 `.json` 后缀的 NTFS 数据流文件，`--tag ""` → 写 `..._.json`；`--pick 0` / `--pick 9` 静默按 1 / 5 执行并回写题库（探针 `PROBE_RESULT: FAIL`）→ 改后四个坏 tag、两个越界 pick 全 `rc=2`、0 条执行、题库未动、无 `run_last.json`/`run_history` 产物；合法 `--tag reverify_v1329 --pick 5` 仍 `rc=0` 正常产出结果。
- **为什么改**：本轮初跑 5 条（ACC-02、BIZ-01、EXC-02、AUTH-02、AUTH-01，四层齐全）**5/5 PASS**（7.3/6.7/7.3/8.0/9.9s；`browser_start` 全 0.6s；`main` 3.9/3.4/3.9/4.6/6.4s；`warmup_s=0.6s`；`elapsed_s=43.3 / 540`；`warnings_total=0`；notes 仅 AUTH-01 `captcha_present=False`），0 失败 0 阻塞 0 dump_failure，无定位器/断言可修；复盘「参数入口还有哪些没预检」时发现 v1.3.22/24/27/28 已把 `--ids`/`--site`/`sites.csv`/`cases.json` 都归到退出码 2，唯独 `--tag`（进入文件名）与 `--pick`（被静默改值）没有校验。
- **版本号**：1.3.28 → **1.3.29**。
- **回归验证**：① 探针 `probes\probe_v1329_bad_tag.py` 改前 `PROBE_RESULT: FAIL` → 改后 `PROBE_RESULT: PASS`；② 整批 `--ids ACC-02,BIZ-01,EXC-02,AUTH-02,AUTH-01 --tag reverify_v1329` → **5/5 PASS**（6.6/6.8/6.7/8.1/9.9s；`skill_version=1.3.29`；`elapsed_s=128.2`；退出码 0）；复验轮 `warmup_s=86.8s`（预热历史新高）但 `warmup_ok=true`、5 条 `browser_start` 全 0.6s、`main` 3.2/3.4/3.2/4.7/6.5s 正常，`se-metadata.json` mtime=19:00:56 落在预热窗口（driver_version=159.0.8154.112）→ 预热吸收 Selenium Manager 元数据刷新，按 v1.3.18 判据不改代码；详见 `reports\report_20261218_190000.md`。

### v1.3.28 — 2026-12-18（回归复盘 · cases.json 读取/解析失败 → 预检退出码 2；save_cases 原子写盘）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.27 → 1.3.28；「实战经验（2026-12-18 回归复盘）」追加 2 条：题库预检 + 原子写盘、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.27`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（改前备份 `artifacts\run_cases.py.bak_v1.3.27`）——新增 `CaseFileError`；`load_cases()` 包 `try/except OSError` + `json.JSONDecodeError` 并做最小结构校验（顶层对象 / `cases` 为数组 / 每条为对象且 `id` 非空不重复），问题抛 `CaseFileError`；`main()` 在 `load_sites` 后 `try: data = load_cases() except CaseFileError` → 打印预检失败并 `return 2`；`save_cases()` 改写同目录 `cases.json.tmp` + `os.replace` 原子替换。新增探针 `probes\probe_v1328_cases_corrupt.py`（临时目录 + 桩替换，不访问站点）。
- **改前 → 改后**：改前 cases.json 被截断 → `JSONDecodeError` 未捕获；文件缺失 → `FileNotFoundError`；`cases` 非数组 → `AttributeError`——三者都让进程 traceback、退出码 **1**（与「跑了且有未通过」撞车），探针实测 `truncated_json → EXC:JSONDecodeError`、`missing_file → EXC:FileNotFoundError`、`cases_not_list → EXC:AttributeError`、`PROBE_RESULT: FAIL` → 改后同一输入全部 `rc=2`、`cases_untouched=True`、`history_files=0`、`run_last_exists=False`，控制组合法题库仍 `rc=0 / run_count=1 / last_status='PASS'`，`PROBE_RESULT: PASS`。
- **为什么改**：本轮初跑 5 条（EXC-02、AUTH-01、ACC-01、BIZ-02、EXC-01，四层齐全）**5/5 PASS**（7.0/9.9/6.7/6.7/7.1s；`browser_start` 全 0.6s；`main` 3.6/6.4/3.3/3.3/3.7s；`warmup_s=0.9s`；`elapsed_s=42.9 / 540`；`warnings_total=0`；notes 仅 AUTH-01 `captcha_present=False`），0 失败 0 阻塞 0 dump_failure，无定位器/断言可修；复盘「runner 预检覆盖到哪了」时发现 v1.3.24 只补了 `sites.csv` 读取，而**题库文件本身**的读取/解析/结构从未保护，且 `save_cases` 非原子写盘正是制造半截 JSON 的来源。
- **版本号**：1.3.27 → **1.3.28**。
- **回归验证**：① 探针 `probes\probe_v1328_cases_corrupt.py` 改前 4 个坏输入中 3 个以未捕获异常退出、`PROBE_RESULT: FAIL` → 改后全部 `rc=2` 且产物未变、控制组 rc=0、`PROBE_RESULT: PASS`；② 整批 `--ids EXC-02,AUTH-01,ACC-01,BIZ-02,EXC-01 --tag reverify_v1328` → **5/5 PASS**（7.2/10.6/7.2/7.5/7.3s；`skill_version=1.3.28`；`elapsed 48.4s`；退出码 0；`cases.json.tmp` 无残留）；详见 `reports\report_20261218_180200.md`。

### v1.3.27 — 2026-12-18（回归复盘 · 选中用例的 worker 脚本缺失 → 预检失败退出码 2，不写回 cases.json）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.26 → 1.3.27；「实战经验（2026-12-18 回归复盘）」追加 3 条：worker 缺失预检、`warmup_s` 29.1s 判据、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.26`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`main()` 在 `make_env` 前新增 `missing_scripts` 预检：任一选中用例的 `WORKERS_DIR / script` 不是文件 → 打印缺失项 + `workers/` 现有脚本 + 「本轮不执行任何用例、未改动 cases.json（退出码 2）」并 `return 2`；`run_case()` 初始化 `duration_s` 由 `None` 改 `0.0`，防止防御分支打印 `Nones`）；新增探针 `probes\probe_v1327_missing_script.py`（临时目录 + 桩 sites/cases/workers，不访问站点）。
- **改前 → 改后**：改前 `cases.json` 引用不存在的 worker 脚本 → 不预检，预热照跑、`run_case` 记 `FAIL 脚本不存在`、`update_case_state` 把 `run_count=1 / last_status=FAIL` 写回题库、生成 `run_history`、退出码 **1**（探针实测 `rc=1 cases_untouched=False run_count=1 history_files=1`）→ 改后同一输入 **rc=2**、不预热不跑用例、`cases.json` 字节不变、`run_history` 不新增、控制台列出缺失脚本与现有 workers（探针 `rc=2 cases_untouched=True run_count=0 history_files=0`）。
- **为什么改**：本轮初跑 5 条（BIZ-02、EXC-01、ACC-02、AUTH-02、BIZ-01，四层齐全）**5/5 PASS**（7.5/8.0/7.3/8.5/8.3s；`browser_start` 全 0.6–0.8s；`main` 3.8–4.8s；`warmup_s=29.1s` 为预热吸收元数据刷新，`se-metadata.json` mtime 16:57:45 落在预热窗口；`warnings_total=0`、`notes` 全空、`elapsed_s=71.8 / 540`），0 失败 0 阻塞 0 dump_failure，无定位器/断言可修；复盘「runner 已有哪些预检、还漏什么」时发现它校验了解释器/站点/`--site`/`--ids`，却没校验 worker 脚本存在——与 v1.3.16/17（环境级失败不写回题库）、v1.3.22/24/25（参数/预检错误退 2）同一类缺口：配置错误被记成用例 FAIL 并污染轮换。
- **版本号**：1.3.26 → **1.3.27**。
- **回归验证**：① 探针 `probes\probe_v1327_missing_script.py` 改前 `rc=1 cases_untouched=False run_count=1 last_status='FAIL' history_files=1`、`PROBE_RESULT: FAIL` → 改后 `rc=2 cases_untouched=True run_count=0 last_status='' history_files=0`、`PROBE_RESULT: PASS`；② 整批 `--ids BIZ-02,EXC-01,ACC-02,AUTH-02,BIZ-01 --tag reverify_v1327` → 见 `reports\report_20261218_170200.md`。

### v1.3.26 — 2026-12-18（回归复盘 · PASS 判定双闸「退出码=0 + 至少 1 条断言」+ helper assert_* 成功打 [ASSERT] PASS）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.25 → 1.3.26；「实战经验（2026-12-18 回归复盘）」追加 3 条：PASS 双闸、helper `[ASSERT]` 标记、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.25`）。`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\helper\selenium_helper.py`（`assert_text` / `assert_url` / `assert_exists` 成功时打印 `[ASSERT] PASS - …`；改前备份 `artifacts\selenium_helper.py.bak_v1.3.25`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`run_case` 的 `[RESULT] PASS` 分支加两道闸：`proc.returncode != 0` → FAIL；`[ASSERT] PASS` 条数 0 → FAIL）。新增探针 `probes\probe_v1326_pass_guard.py`、`probes\probe_v1326_assert_markers.py`。
- **改前 → 改后**：
  1. PASS 判定：改前 `if "[RESULT] PASS" in out: status="PASS"`，不查退出码、不查断言数 → 改后必须 `returncode == 0` 且有 ≥1 条 `[ASSERT] PASS`，否则记 FAIL 并在 detail 写明原因（「0 条 [ASSERT] PASS 断言（SKILL 第 3 步：没有断言不算跑通）」/「进程退出码=N（疑退出/清理阶段异常）」），`detail` 只拼通过的断言。
  2. helper 断言可见性：改前 `assert_text/assert_url/assert_exists` 成功时静默 `return True`、stdout 0 行 `[ASSERT]` → 改后成功也打 `[ASSERT] PASS - assert_text 页面出现文字 …` 等，runner 能计进 `asserts` 与 `detail`，照 SKILL 第 2 步模板（只用 `p.assert_text` 的脚本）不会再被「缺断言」闸误杀。
- **为什么改**：本轮初跑 5 条（BIZ-01、EXC-02、AUTH-02、ACC-01、AUTH-01）**5/5 PASS**、0 失败 0 阻塞，无定位器可修；复盘时发现 SKILL 写死的铁律「没有断言、只是没报错，不算跑通」在 runner 里没有任何程序化闸门，探针实测 0 断言的桩 worker 和 `sys.exit(1)` 的桩 worker 都被记成 PASS 并会写回 `last_status=PASS`；同时发现 helper 的 `assert_*` 成功时不打任何断言标记，导致新闸门会误杀用 helper 断言的合法脚本，两处一并补齐。
- **版本号**：1.3.25 → **1.3.26**。
- **回归验证**：① `probes\probe_v1326_pass_guard.py` 改前 `noassert→PASS、rcerr→PASS、ok→PASS`（`PROBE_RESULT: FAIL`）→ 改后 `noassert→FAIL、rcerr→FAIL、ok→PASS`（`PROBE_RESULT: PASS`）；② `probes\probe_v1326_assert_markers.py` 改前 `[ASSERT]` 行数=0（FAIL）→ 改后 3 行全中（`PROBE_RESULT: PASS`）；③ 整批 `--ids BIZ-01,EXC-02,AUTH-02,ACC-01,AUTH-01 --tag reverify_v1326` → **5/5 PASS**（7.3/6.9/8.7/6.9/10.9s；skill_version=1.3.26；elapsed 44.6s；退出码 0；BIZ-01 asserts 7→9、ACC-01 6→7，新增的正是 helper 的 `[ASSERT] PASS` 行；AUTH-02 main 回到 5.2s，9.1s 未复现）。详见 `reports\report_20261218_160000.md`。

### v1.3.25 — 2026-12-18（回归复盘 · --site 与题库 site_id 不一致 → 拒绝执行退出码 2）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.24 → 1.3.25；「实战经验（2026-12-18 回归复盘）」追加 3 条：跨站守卫、warmup_s 50.3s 判据、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.24`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`main()` 在 `load_cases()` 后读题库顶层 `site_id`，若 `args.site != site_id` 且未设 `REGRESSION_ALLOW_SITE_OVERRIDE=1` → 打印错误（列出 `--site`、题库 `site_id`、现有站点、覆盖方法）并 `return 2`，不跑用例、不改 `cases.json`）；新增探针 `probes\probe_v1325_site_mismatch.py`（桩替换 `run_case`/`warmup`，不访问站点）。
- **改前 → 改后**：改前 `--site site-b` → 程序放行，拿 site-a 的题库/workers/定位器去访问 `http://121.43.169.97:8082/`，探针实测 rc=0、桩被调用、临时 `cases.json` 的 ACC-01 的 `run_count/last_run/last_status` 被改写 → 改后同输入 **rc=2**、桩未被调用、题库状态不变；`--site site-a` 仍 rc=0 正常执行；`REGRESSION_ALLOW_SITE_OVERRIDE=1 --site site-b` 可显式放行。
- **为什么改**：本轮初跑 5/5 PASS、0 失败 0 阻塞（`warmup_s=50.3s` 按既定判据属预热吸收元数据刷新）；复盘输入契约「sites.csv 每行一个网站 + 只访问指定站」时发现 `cases.json` 早已有 `site_id: site-a` 却从未被 runner 校验，而 `sites.csv` 现为 3 行站点——一旦参数误写 `--site site-b`，会把整批「找不到元素」当真实 FAIL 写回题库并污染轮换排序，属无人值守误判/污染缺口。
- **版本号**：1.3.24 → **1.3.25**。
- **回归验证**：① 探针 `probes\probe_v1325_site_mismatch.py` 改前 `错站 rc=0 桩被调用=True 触发URL=…:8082/ 题库状态被改=['ACC-01']` → `PROBE_RESULT: FAIL`；改后 → `错站 rc=2 桩被调用=False 题库状态被改=False`、`正确站 rc=0`、`逃生口 rc=0`，`PROBE_RESULT: PASS`；② 整批 `--ids AUTH-01,ACC-01,BIZ-02,EXC-01,ACC-02 --tag reverify_v1325` → 见 `reports\report_20261218_150600.md`。

### v1.3.24 — 2026-12-18（回归复盘 · --site 未知 / sites.csv 读不到或为空 → 参数/预检错误退出码 2）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.23 → 1.3.24；「实战经验（2026-12-18 回归复盘）」追加 3 条：`--site` 参数错误退出码 2、Selenium Manager 元数据 TTL 轮中刷新落到 EXC-02 的实测判据、轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.23`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`main()` 中 `load_sites()` 包 `try/except OSError` → 打印预检失败并 `return 2`；`not sites` → 打印无站点行并 `return 2`；`args.site not in sites` 由 `raise SystemExit(...)` 改为打印 `[REGRESSION] 错误：--site=… 不在 sites.csv 中；现有站点: …（退出码 2）` 并 `return 2`）；新增探针 `probes\probe_v1324_unknown_site.py`。
- **改前 → 改后**：改前 `--site site-z` → stderr 仅「sites.csv 里没有站点ID=site-z」、**退出码 1**（与「有未通过/全 blocked」撞车）、不列可用站点；`sites.csv` 仅表头 → `SystemExit` 退出码 1 → 改后两者均 **退出码 2**，输出现有站点列表（site-a, site-b, site-c）与「本轮不执行任何用例、未改动 cases.json（退出码 2）」，`cases.json`/`run_history` 不变。
- **为什么改**：本轮初跑 5/5 PASS 无失败；仅观察项 EXC-02 `browser_start=34.8s`（se-metadata.json mtime 13:58:29 落在其窗口，Selenium Manager 元数据轮中刷新，非用例问题，已写入判据）。复盘「退出码 1/2 语义」时发现 v1.3.22 只堵了 `--ids`，`--site` 写错这条参数入口仍以 1 退出，调度方会误判为「用例跑了且有未通过」。
- **版本号**：1.3.23 → **1.3.24**。
- **回归验证**：① 改前探针 `probes\probe_v1324_unknown_site.py` → `[PROBE] 未知 --site: rc=1 列出可用站点=False 产物未变=True`、`[PROBE] 空 sites.csv: rc=SystemExit(sites.csv 里没有站点ID=site-a) 产物未变=True`、`PROBE_RESULT: FAIL`（退出码 1）；改后同探针 → `rc=2 列出可用站点=True 产物未变=True`、`空 sites.csv: rc=2 产物未变=True`、`PROBE_RESULT: PASS`（退出码 0）；② 整批 `--ids AUTH-01,ACC-02,BIZ-01,EXC-02,AUTH-02 --tag reverify_v1324` → 结果见 `reports\report_20261218_140100.md`。

### v1.3.23 — 2026-12-18（回归复盘 · 全部 blocked 时退出码 1 并列出阻塞项）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.22 → 1.3.23；「实战经验（2026-12-18 回归复盘）」追加 2 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.22`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`main()` 的 `if not chosen:` 分支：题库为空 → 打印「题库为空，没有可跑的用例」返回 0；题库非空但全 blocked → 打印总数/退出码 1、逐条列出 `- <ID>：[类型] 原因；解除：…` 并 `return 1`）；新增探针 `probes\probe_v1323_all_blocked.py`。
- **改前 → 改后**：改前全部 blocked 只打印「[REGRESSION] 没有可执行的用例」且退出码 **0**，与题库为空无法区分、看不到阻塞原因 → 改后退出码 **1**，输出「题库 2 条全部处于 blocked（阻塞/待人工）…（退出码 1）」并列出每条 ID/原因/解除命令，临时 `cases.json` 不被写回。
- **为什么改**：本轮初跑 5/5 PASS 无失败；复盘退出码语义时发现 v1.3.22 只堵了 `--ids` 写错，`chosen` 为空的另一入口（全 blocked）仍会退 0——与 v1.3.18 定下的「0 全部通过 / 1 有未通过」不一致，且全站失效时最需要告警却看起来全绿。
- **版本号**：1.3.22 → **1.3.23**。
- **回归验证**：① 改前探针 `probes\probe_v1323_all_blocked.py` → `rc=0 退出码非0=False 列出阻塞项=False`、`PROBE_RESULT: FAIL`；改后同探针 → `rc=1 退出码非0=True 列出阻塞项=True 未改题库=True`、`PROBE_RESULT: PASS`；② 整批 `--ids EXC-02,AUTH-02,ACC-01,BIZ-02,EXC-01 --tag reverify_v1323` → 结果见 `reports\report_20261218_130700.md`。

### v1.3.22 — 2026-12-18（回归复盘 · --ids 未知用例 ID 显式拒绝）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.21 → 1.3.22；「实战经验（2026-12-18 回归复盘）」追加 3 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.21`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`main()` 解析 `ids` 后新增未知 ID 校验：有未知 ID → 打印 `[REGRESSION] 错误：--ids 含未知用例 ID …` 并 `return 2`，不执行、不改 `cases.json`；合法 ID 去重保序）；新增探针 `probes\probe_v1322_unknown_ids.py`。
- **改前 → 改后**：改前 `--ids NOPE-99` 打印「[REGRESSION] 没有可执行的用例」退出码 **0**；`--ids ACC-01,NOPE-99` 静默忽略 NOPE-99、照常跑 ACC-01 并返回 0（实测 13:01:50 还回写了 ACC-01 的 run_count）→ 改后两种输入都返回退出码 **2**、打印未知 ID 与题库现有 ID 列表，`cases.json` / `run_last.json` / `run_history` 均不变。
- **为什么改**：本轮初跑 5/5 PASS 无失败用例；复盘「何时退 0 可被信任」时发现 `--ids` 是唯一显式点名入口，打错一个字符（如 `AUTH-O1`）会被静默吞掉且退出码 0，无人值守会把「没有复验任何东西」记成复验通过；与 v1.3.18 定下的退出码语义（0 全部通过 / 2 预检失败）不一致。
- **版本号**：1.3.21 → **1.3.22**。
- **回归验证**：① 探针 `probes\probe_v1322_unknown_ids.py` → 全未知与混合两路均 `rc=2`、明确报错、产物未变 → `PROBE_RESULT: PASS`；② 整批 `--ids EXC-02,AUTH-02,ACC-01,BIZ-02,EXC-01 --tag reverify_v1322` → 结果见 `reports\report_20261218_130700.md`。

### v1.3.21 — 2026-12-18（回归复盘 · 结果落盘前账密自动脱敏）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.20 → 1.3.21；「实战经验（2026-12-18 回归复盘）」追加 2 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.20`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（新增 `_secret_map(env)` / `_scrub_text(text, secrets)`；`run_case` 在正常路径与超时路径拿到 `out/err` 后先脱敏再交给 `_extract_output_evidence`）；新增探针 `probes\probe_v1321_redact.py`。
- **改前 → 改后**：改前 worker 输出里的 `SITE_USER`/`SITE_PASS` 原值会原样进入 `rec.detail/asserts/notes`，并被写进 `run_last.json`、`run_history/*.json`、`cases.json.last_detail`（超时还会写进 `TIMEOUT_*.log`）→ 改后这些位置统一为 `138****4322` / `***`。
- **为什么改**：任务硬约束「账密用环境变量传给子进程，绝不写进脚本、报告、邮件」靠的是 worker 自觉不打日志，runner 侧没有任何校验；当前 5 条用例没触发，但断言/异常文案一旦带入输入值就会泄漏。这是针对硬约束的兜底，与是否已出故障无关。
- **版本号**：1.3.20 → **1.3.21**。
- **回归验证**：① 改前探针 `probes\probe_v1321_redact.py` → FAIL/PASS 两路均 `hits=['PLAINTEXT_PASS','PLAINTEXT_USER']`；改后同探针 → 两路 `hits=[]`，`detail/notes/asserts` 中账号为 `138****4322`、密码为 `***`，`PROBE_RESULT: PASS`；② 整批 `--ids BIZ-02,EXC-01,AUTH-01,ACC-02,BIZ-01 --tag reverify_v1321` → 结果见 `reports\report_20261218_120600.md`。

### v1.3.20 — 2026-12-18（回归复盘 · 采集 helper 的 [WARN] 到 warnings 字段）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.19 → 1.3.20；「实战经验（2026-12-18 回归复盘）」追加 2 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.19`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`_extract_output_evidence` 收集 `[WARN]` 到 `rec["warnings"]`；`run_case`/SKIPPED 记录初始化 `warnings: []`；`[CASE]` 行有 WARN 时追加 `[WARN×N]`；summary 新增 `warnings_total`，末尾汇总行追加「WARN N 条」）；新增探针 `probes\probe_v1320_warn.py`。
- **改前 → 改后**：改前 `_extract_output_evidence` 只收 `[INFO]`，helper `Page.open()` 的三类容错/恢复（load 超时 `window.stop()`、白屏自动 reload、readyState 未 complete）打的 `[WARN]` 全部丢弃，结果 JSON 无任何字段记录 → 改后新增 `warnings` 字段收集 `[WARN]` 行，`warnings_total` 汇总，控制台 `[CASE]` 行与末尾汇总行可见。
- **为什么改**：本轮 5/5 PASS 无失败；复盘时检查结果 JSON 的 notes，发现历史上所有 run_history 里 WARN 记录为 0，但 helper 确有 3 条 `[WARN]` 打印路径——说明不是没发生，而是没采集。探针实测改前 `WARN_CAPTURED=False`、改后 `True`。
- **版本号**：1.3.19 → **1.3.20**。
- **回归验证**：① 改前探针 `probes\probe_v1320_warn.py` → `WARN_CAPTURED=False`、无 `warnings` 字段；改后同探针 → `warnings` 1 条、`INFO_CAPTURED=True WARN_CAPTURED=True`，`PROBE_RESULT: PASS`；② 整批 `--ids BIZ-02,EXC-01,AUTH-01,ACC-02,BIZ-01 --tag reverify_v1320` → 结果见 `reports\report_20261218_120600.md`。

### v1.3.19 — 2026-12-18（回归复盘 · SITE_CAPTCHA 归一化 + 非数字验证码走阻塞）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.18 → 1.3.19；「固定路径」上方环境行修正为「以能 import selenium 的解释器为准 + 无人值守 headless」；「实战经验（2026-12-18 回归复盘）」追加 2 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.18`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（新增 `resolve_captcha(row)`；`make_env` 的 `SITE_CAPTCHA` 由原文改为归一化结果）；`workers\auth01_login_ok.py`（验证码分支：`s["captcha"].isdigit()` 才填，否则 `blocked(...)`）；新增探针 `probes\probe_captcha_v1319.py`。
- **改前 → 改后**：
  1. `SITE_CAPTCHA` 来源：改前 `make_env` 直接传 `site["验证码情况"]` 原文——site-a 实测为整句 `图片验证码为8888,短信验证码为666666`，AUTH-01 的验证码分支会把整句填进 `#verifycode` → 改后 `resolve_captcha` 归一化：纯数字原样、空/`无` → `''`、`动态-*`/`dynamic`/随机类型 → `DYNAMIC`、说明句只提取「图片验证码/图片码+4–8位数字」→ site-a=`8888`、site-b=`8888`、site-c=`DYNAMIC`。
  2. 验证码分支处置：改前 `expect(bool(s["captcha"]))` 后直接 fill（`DYNAMIC` 也会被当值填入）→ 改后仅当 `isdigit()` 才填，否则 `blocked("登录页出现验证码但无固定数字码可填…需人工处理")`，符合无人值守「遇验证码不等待、不枚举、记阻塞」。
- **为什么改**：本轮 5/5 PASS 无失败可修；复盘输入契约「按验证码情况处理：纯数字=固定码直接填；无=没有验证码；动态-* = 按对应策略」时发现 runner 未做归一化，`sites.csv` 第一行实际是说明句而非纯数字（当前有效账密不触发验证码所以潜伏未爆），一旦站点要求验证码就会把整句填进输入框导致失败甚至触发账号锁定。
- **版本号**：1.3.18 → **1.3.19**。
- **回归验证**：① 探针 `probes\probe_captcha_v1319.py` → 8 个样例全部 OK（纯数字/无/空/动态-短信/动态-滑块/随机类型/仅短信文案均符合预期；`sites.csv` 三行归一化 `8888/8888/DYNAMIC`；AUTH-01 非数字码 blocked 分支存在）→ `RESULT: PASS`；② 整批 `--ids BIZ-01,ACC-02,EXC-02,AUTH-02,ACC-01 --tag reverify_v1319` → 结果见 `reports\report_20261218_110300.md`。

### v1.3.18 — 2026-12-18（回归复盘 · 预热耗时判据修正 + warmup_ok 显式信号 + 退出码区分未通过）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.17 → 1.3.18；「实战经验（2026-12-18 回归复盘 · 运行环境 python 漂移）」追加 3 条并修正 v1.3.9 的 warmup 2s 判据；本变更日志；旧版备份 `SKILL.md.bak_v1.3.17`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（summary 新增 `warmup_ok`；预热未成功时打印 `[REGRESSION] 警告：预热未成功…`；`main()` 退出码：`envfail>0` 返回 3、`not_passed>0` 返回 1、全通过返回 0）。
- **改前 → 改后**：
  1. 预热判据：改前（v1.3.9）写「`warmup_s` 在 2s 内都算正常」→ 本轮实测 `warmup_s=5.1s`（历史另有 6.9s）但 5 条用例 `browser_start` 全 0.6–0.7s、全部 PASS，说明预热自身偶发 5–7s 属正常（它吸收了首启冷启动）→ 改后判据改为「看 `warmup_ok` + 用例 `browser_start`，不看 `warmup_s` 绝对值」。
  2. 预热失败信号：改前预热返回 None 时 summary 仅 `warmup_s: null`、无显式字段 → 改后 summary 增加 `warmup_ok: true/false`，失败时打印 `[REGRESSION] 警告：预热未成功…`。
  3. 退出码：改前只有 ENVFAIL 返回 3，FAIL/BLOCKED/SKIPPED 都返回 0（只看退出码会误判全绿）→ 改后 0 全通过 / 1 有未通过 / 2 预检失败 / 3 ENVFAIL，并在注释与文档写明。
- **为什么改**：本轮初跑 5/5 PASS、0 失败 0 阻塞，无定位器可修；复盘唯一异常 `warmup_s=5.1s` 时发现 v1.3.9 判据过窄（会把正常的预热慢判成环境异常），同时检查 runner 发现预热失败无显式信号、退出码不反映用例未通过，属无人值守可观测性缺口，一并补齐。
- **版本号**：1.3.17 → **1.3.18**。
- **回归验证**：① 探针（monkeypatch 预热返回 None + 假 PASS/FAIL 结果，输出到临时 artifacts，不动 cases.json）→ `warmup_ok=false` 且日志出现警告行；假 FAIL 时退出码 1、假 PASS 时 0；② 真实预算演练 `REGRESSION_TOTAL_BUDGET=6 --ids ACC-01 --tag probe_v1318_skipped_exit` → ACC-01 `SKIPPED`、退出码 1、cases.json 未改动；③ 整批 `--ids ACC-01,BIZ-02,EXC-01,AUTH-02,AUTH-01 --tag reverify_v1318` → **5/5 PASS**，`skill_version=1.3.18`、`warmup_ok=true`、退出码 0（详见 `reports/report_20261218_100600.md`）。

### v1.3.17 — 2026-12-18（回归复盘 · ENVFAIL 环境级失败归类 + 整轮中止 + 退出码）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.16 → 1.3.17；「实战经验（2026-12-18 回归复盘 · 运行环境 python 漂移）」追加 1 条；本变更日志）；配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（新增 `_is_env_failure(rec, err)`；`run_case` 在依赖缺失时返回 `status=ENVFAIL` 而不是 FAIL；主循环遇 ENVFAIL 打日志并 `break`、不调 `update_case_state`；summary 增 `envfail` 字段、`failed` 不含 ENVFAIL；末尾汇总行加「环境失败 E」；`main()` 有 envfail 时返回 3）。
- **改前 → 改后**：改前只要 worker 子进程缺包（如 `ModuleNotFoundError`），runner 当成普通 FAIL → 写回 `last_status=FAIL` 并 `run_count+1`、继续跑完剩余用例（09:01 轮 5 条全被污染）→ 改后有 `timing/artifacts` 为空的 `ModuleNotFoundError/ImportError` 判为 `ENVFAIL`，不写回任何用例状态、立即中止本轮、退出码 3；预检全失败仍退出码 2。
- **为什么改**：v1.3.16 的预检+自动切换解决了「selenium 缺失」这一具体触发，但没解决「环境级失败被记成用例失败」这一类问题（换任何其他缺包或 `REGRESSION_PYTHON` 指错都会重演）；补第二道闸让环境故障与用例失败在结果 JSON 与 cases.json 两层都隔离。
- **版本号**：1.3.16 → **1.3.17**。
- **回归验证**：① 探针：临时 worker `import nonexistent_mod_xyz` 走 `run_case` → `status=ENVFAIL / 0.2s / timing=None / artifacts=None / cases.json untouched=True`、`%TEMP%` 无 `sel_PROBE-ENV_*`；② 改后整批 `--ids AUTH-02,BIZ-01,ACC-02,EXC-02,AUTH-01 --tag reverify_v1317` → 5/5 PASS，`skill_version=1.3.17`、`envfail=0`、退出码 0（详见 `reports/report_20261218_090600.md`）。

### v1.3.16 — 2026-12-18（回归复盘 · 解释器自动解析：选「真能 import selenium 的 python」+ 预检失败不动题库）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.15 → 1.3.16；新增「实战经验（2026-12-18 回归复盘 · 运行环境 python 漂移）」4 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.15`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（模块级 `PYTHON`；新增 `_probe_selenium(exe)` / `_python_candidates()` / `resolve_python()`；`run_case` 与 `warmup` 的 `Popen` 由 `sys.executable` 改 `PYTHON`；`main()` 开头预检：全部候选缺 selenium 打 `[REGRESSION] 预检失败…` 并 `return 2`（不写 cases.json），切换解释器时打 `[REGRESSION] 当前 python(...) 缺 selenium，已自动切换到 …`；`REGRESSION_PYTHON` 可强制指定）。
- **改前 → 改后**：改前 `run_cases.py` 用 `sys.executable` 起 worker/预热 → PATH `python` 换成 WorkBuddy 托管 3.13（site-packages 仅剩 pip）后 5 条 0.3s 全 `ModuleNotFoundError: No module named 'selenium'` 并写 FAIL 进 cases.json → 改后按 `REGRESSION_PYTHON → sys.executable → py -0p 全部解释器 → PATH python/python3` 逐个试 `import selenium`，选中 `D:\Astudy\soft\Python\python.exe`（selenium 4.54.0）；全找不到时在动题库前退出（返回 2）。
- **为什么改**：本轮初跑（skill_version=1.3.15）0/5，全部 `ModuleNotFoundError: No module named 'selenium'`、无 timing/现场；实测 3.13 解释器 `pip show selenium` 无、3.12 解释器 `import selenium` 4.54.0 且无头 `start_browser(profile_dir=临时)` 7.6s 可起；属解释器漂移而非定位器/站点问题。
- **版本号**：1.3.15 → **1.3.16**。
- **回归验证**：修复后整批 `--ids AUTH-02,BIZ-01,ACC-02,EXC-02,AUTH-01 --tag reverify_v1316` → **5/5 PASS**（8.5/7.4/6.9/7.7/10.6s；browser_start 全 0.6s，warmup 0.6s，elapsed 45.0s，`skill_version=1.3.16`）；启动日志确认 PATH python 缺 selenium 时自动切换成功。

### v1.3.15 — 2026-12-17（回归复盘 · 预热改用一次性临时 profile + 超时用例保存强杀前部分输出）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.14 → 1.3.15；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 4 条并更新轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.14`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（`_WARMUP_CODE` 改 `tempfile.mkdtemp(prefix="sel_warmup_")` + `start_browser(profile_dir=profile)` + `finally` 关浏览器并 rmtree；`warmup()` 超时分支调 `_sweep_round_profiles(["warmup"])`；新增 `_extract_output_evidence(rec, out, err)` 供正常/超时两路共用，超时分支保存 `artifacts/TIMEOUT_<ID>_<时间>.log`、结果新增 `partial_output{path, tail}` 与 `detail` 摘要；结果初始记录/SKIPPED 记录补 `partial_output: None`）。
- **改前 → 改后**：
  1. 预热 profile 隔离：改前 `_WARMUP_CODE` 调 `start_browser()` 不传 `profile_dir` → 落到持久登录档案 `~/.workbuddy/selenium-auto/chrome-profile`（探针实测预热后该目录最新 mtime 变新、`Default/Preferences` 等被改写）→ 改后用一次性 `sel_warmup_*` 临时 profile，`finally` 删除，超时强杀也由主进程兜底清；改后探针 `default_profile_touched: False`、无 `sel_warmup_*` 残留。
  2. 超时证据保留：改前 `run_case` 超时分支丢弃 partial `out/err`，`asserts/notes/artifacts` 全空 → 改后共用解析函数提取，落盘 `TIMEOUT_<ID>_<时间>.log` 并记 `partial_output{path, tail}`，`detail` 写明「已保留超时前部分输出：asserts N 条 / notes N 条 / artifacts 有|无」；改后探针 `TIMEOUT 3.3s` 拿到 `asserts` 1 条、`notes` 1 条、日志内容完整、无 `sel_PROBE-01_*` 残留。
  3. 统计与判据：`browser_start>2s` 更新为 40 份 `run_history`/150 条中 6 次（新增 EXC-01 #4 `3.4s`），位置分散且均 `main` 正常 + PASS，仍判本机抖动；新增规则「任何自动起的 Chrome 都必须显式传一次性 `profile_dir`」与「TIMEOUT 先看 asserts/notes/partial_output」。
- **为什么改**：本轮初跑 5 条（AUTH-02、ACC-01、BIZ-02、EXC-01、AUTH-01）5/5 PASS、0 失败 0 阻塞，无定位器可修；复盘 runner 时发现两处无人值守缺口：① 预热每轮都在改写人工登录用的持久 profile 目录（实测 mtime 被刷新），既违反登录态隔离，也可能与用户手动会话抢锁；② 超时分支丢弃 worker 已输出的断言/INFO/现场，事后无法定位卡点。
- **版本号**：1.3.14 → **1.3.15**。
- **回归验证**：① 改后探针 `probes/probe_v1315.py`（临时 worker 打印 `[ASSERT]`+`[INFO]` 后 sleep，`run_case(timeout=3)`）→ `TIMEOUT 3.3s`、`asserts` 1 条、`notes` 1 条、`partial_output.path` 存在且内容完整、`%TEMP%` 无 `sel_PROBE-01_*`；同探针里 `warmup()` → `warmup_s=1.7`、`default_profile_touched: False`、无 `sel_warmup_*`/`sel_*` 残留（探针脚本与临时 worker、探针日志用完已删/留档于 `probes/`）；② 整批 `--ids AUTH-02,ACC-01,BIZ-02,EXC-01,AUTH-01 --tag reverify_v1315` → 结果见报告第六节，`run_last.json` 记 `skill_version=1.3.15`。

### v1.3.14 — 2026-12-17（回归复盘 · Angular 白屏未渲染态检测 + Page.open 自动重载重试 + L1 要求可见）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\helper\selenium_helper.py`（`Page.open()` 新增 `wait_render=True, render_timeout=6.0`；新增 `Page._is_unrendered()` 与 `Page.wait_rendered()`：检测 `body[ng-cloak]` / display:none / visibility:hidden / offsetHeight==0 → 打印 `[INFO]` 自动 `refresh()` 重试 1 次 → 仍白屏打 `[WARN]` 不抛异常）；`SKILL.md`（frontmatter `version` 1.3.13 → 1.3.14；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 1 条并更新轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.13`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\workers\exc01_login_reject.py`（L1 改 `p.exists("id:keywords", timeout=10, visible=True)`，描述改「登录页加载完成（#keywords 可见）」）。
- **改前 → 改后**：
  1. 页面渲染等待：改前 `Page.open()` 只等 `readyState=complete`+`settle`，Angular 站点 bootstrap 未完成时 `body` 带 `ng-cloak` 整页隐藏（DOM 在、全不可见），后续 `fill()` 的 `find(visible=True)` 白等 12s 抛 `LocatorError ... 最后异常=TimeoutException` → 改后 DOM ready 后调用 `wait_rendered()`：检测未渲染态（`ng-cloak`/display:none/visibility:hidden/offsetHeight==0）→ 打 `[INFO]` 并 `refresh()` 重试 1 次（15s 页加载超时保护，超时 `window.stop()`）→ 仍不行打 `[WARN]` 交断言；正常页面零额外等待。
  2. L1 断言：改前 EXC-01 用默认 `visible=False` 的 `exists()`，白屏时假通过、失败位置漂到 fill → 改后 `visible=True`，白屏会明确失败在 L1「登录页加载完成（#keywords 可见）」。
- **为什么改**：`reverify_v1313`（v1.3.13）中 EXC-01 FAIL：现场 `artifacts/EXC-01_20261217_210146.png` 整张白屏、`.html` 里 `<body ng-cloak class="ng-cloak">` 且 `ng-scope=0`、`#keywords/#password` 都在 DOM 里；单独重跑 EXC-01 2 次均 PASS（3.9/4.4s），证明是站点 AngularJS 偶发 bootstrap 失败叠加 helper 缺少「渲染态」等待，而非定位器或功能 bug；同时 EXC-01 L1 的 `visible=False` 掩盖了白屏信号。
- **版本号**：1.3.13 → **1.3.14**。
- **回归验证**：① 白屏探针（data URL `body[ng-cloak] style=display:none`，`render_timeout=2`）→ 日志出现 `[INFO] 页面 DOM 就绪但处于未渲染态…已自动重载重试 1 次` 与 `[WARN] 页面持续处于未渲染态…`，4.8s 返回；② EXC-01 单例连跑 2 次 PASS（3.9/4.4s，L1 均「#keywords 可见」，无 `[INFO]/[WARN]`）；③ 整批 `--ids AUTH-01,BIZ-02,EXC-01,ACC-02,EXC-02 --tag reverify_v1314` → **5/5 PASS**，`skill_version=1.3.14`。

### v1.3.13 — 2026-12-17（回归复盘 · EXC-02 负向断言加固：等按钮从『发送中』瞬态落定 + 正则判倒计时）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.12 → 1.3.13；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 1 条并更新轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.12`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\workers\exc02_wrong_captcha.py`（L3 轮询 ≤3s 等按钮 value 不含「发送中」后，断言 `not re.search(r"\d+\s*秒", value) and "获取" in value`，新增 `import re`）、`...\regression\cases.json`（EXC-02 `steps` 与 `assert_layers` 同步）。
- **改前 → 改后**：
  1. 负向断言时机：改前错误提示一出现就读按钮 `value` 并断言 `"60" not in value`——v1.3.12 复验实测读到瞬态 `'发送中...'`（初跑读 `'重新获取验证码'`），断言因读到瞬态而 PASS、不具代表性 → 改后先轮询（≤3s、0.2s 间隔）等 `value` 不含「发送中」再断言，并单独打印落定值。
  2. 倒计时判定：改前只查固定子串 `"60"`，倒计时过 60s 后文案如「59秒后重新发送」会漏判 → 改后正则 `\d+\s*秒` + 要求仍含「获取」。
- **为什么改**：本轮初跑 5/5 PASS，复验 `reverify_v1312` 也 5/5 PASS，但对比两次 EXC-02 的断言明细发现同一断言读到不同阶段的按钮文案（`重新获取验证码` vs `发送中...`），属于「PASS 但证据不稳」的潜在误判（假绿）风险，按「负向稳定窗口短轮询」规则补齐。
- **版本号**：1.3.12 → **1.3.13**。
- **回归验证**：改后 EXC-02 单例连跑 2 次均 PASS（5 条断言，均读到落定值 `'重新获取验证码'`，`browser_start` 0.6/0.7s、`main` 8.9/5.0s）；整批 `--ids AUTH-01,BIZ-02,EXC-01,ACC-02,EXC-02 --tag reverify_v1313` → **5/5 PASS**，`skill_version=1.3.13`。

### v1.3.12 — 2026-12-17（回归复盘 · 超时强杀后临时 profile 轮内精确清理 + browser_start 抖动统计更新 + AUTH-01 main 波动区间）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.11 → 1.3.12；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 4 条并更新轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.11`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（新增 `_sweep_round_profiles(case_ids)`；TIMEOUT 后立即清理并打印日志；主循环包 `try/finally` 轮末兜底清理）。
- **改前 → 改后**：
  1. 超时残留 profile：改前用例超时被 `_kill_tree` 强杀后，worker 的 `finally` 无法执行，`%TEMP%\sel_<CASE-ID>_*` 残留，且 `_sweep_stale_profiles()` 只在下一轮启动时清 >1h 的目录（同轮/1 小时内不会清）→ 改后新增 `_sweep_round_profiles(case_ids)` 按 `sel_<CASE-ID>_*` 精确清理，每条 `TIMEOUT` 返回后立刻清一次并打印 `[REGRESSION] 超时用例 <ID> 的临时 profile 已清理 N 个`，主循环 `try/finally` 轮末再兜底一次。
  2. 耗时判据：改前统计为 22 份 `run_history` 单条 `browser_start>2s` 3 次（2 次在第 2 条）→ 改后更新为 25 轮 87 条中 4 次（EXC-02 #2 5.3s、BIZ-01 #3 2.8s、BIZ-02 #2 4.1s、EXC-02 #5 2.6s），位置分散 #2/#2/#3/#5、无位置偏差，仍判本机瞬时抖动。
  3. AUTH-01 `main`：改前上轮判「登录接口变慢（9.0–10.8s）」→ 改后本轮回落 6.7s（10 轮范围 6.2–10.8、中位 7.9），改写为「6–11s 属该用例正常波动区间」，只在超时/断言失败时才查。
- **为什么改**：本轮初跑 5/5 PASS（AUTH-01、BIZ-02、EXC-01、ACC-02、EXC-02）、0 失败 0 阻塞，无定位器可修；复盘时读 runner 的超时分支发现「强杀子进程 → 被杀的 worker 无法执行 `finally` 的 rmtree → 残留 `%TEMP%\sel_*` 至少 1 小时」，用 `run_case(ACC-01, timeout=3)` 探针复现出 `sel_ACC-01_jbtpzdlh` 残留，属无人值守稳定性缺口，故加轮内精确清理；同时把本轮 `EXC-02 browser_start=2.6s` 与 `AUTH-01 main=6.7s` 两处观察沉淀为判据（修正上轮 AUTH-01 趋势判断）。
- **版本号**：1.3.11 → **1.3.12**。
- **回归验证**：① 超时清理探针 `REGRESSION_CASE_TIMEOUT=2 --ids ACC-01 --tag probe_timeout_profile` → `ACC-01 TIMEOUT 2.2s`、日志出现「超时用例 ACC-01 的临时 profile 已清理 1 个」、`%TEMP%` 无 `sel_*` 残留、无残留 chrome 进程（探针后已还原 cases.json 中 ACC-01 状态，不计入轮换）；② 改后整批 `--ids AUTH-01,BIZ-02,EXC-01,ACC-02,EXC-02 --tag reverify_v1312` → **5/5 PASS**，`skill_version=1.3.12`。

### v1.3.11 — 2026-12-17（回归复盘 · 整轮 10 分钟预算硬约束 + SKIPPED 状态 + 单条 browser_start 抖动/AUTH-01 main 趋势判据）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.10 → 1.3.11；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 4 条并更新轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.10`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（新增 `TOTAL_BUDGET`/`MIN_CASE_S`、`run_case(..., timeout=)` 实际超时写 `timeout_s`、预算耗尽记 `SKIPPED`、summary 加 `budget_s/elapsed_s/skipped`、汇总行加「跳过 S」）。
- **改前 → 改后**：
  1. 整轮预算：改前只有单条 `CASE_TIMEOUT=150s` 和 `warmup(120s)`，5 条全卡死最坏 120+150×5=870s，超过无人值守「单次 ≤10 分钟」上限且无任何代码约束 → 改后新增 `REGRESSION_TOTAL_BUDGET`（默认 540s）：启动前 `remaining = 预算 − 已用`，`remaining < 20s` 的用例记 `status=SKIPPED`（不启动、**不写回** `cases.json` 的 run_count/last_run），否则 `timeout = min(150, remaining)` 写进结果 `timeout_s`；`summary` 加 `budget_s / elapsed_s / skipped`，末尾汇总行变成「通过 P，失败 F，阻塞 B，跳过 S（未通过合计 U）；耗时 Xs / 预算 Ys」。
  2. 耗时判据：改前「单条 `browser_start` 5s 级 → 本机抖动」只记了单例 → 改后补 22 份 `run_history` 统计（3 次单条 >2s：EXC-02 #2 5.3s、BIZ-01 #3 2.8s、BIZ-02 #2 4.1s，2 次落在第 2 条，复验均回 0.6–0.7s）与「AUTH-01 唯一真实登录用例 main 从 6.2–7.2s 抬到 9.0–10.8s 且全 PASS = 登录接口慢」两条判据，明确不改 `Page(timeout)`/不加 sleep/不换定位器。
- **为什么改**：本轮初跑 5/5 PASS（AUTH-01、BIZ-02、EXC-01、ACC-01、AUTH-02）、0 失败 0 阻塞，无定位器可修；复盘时对照任务硬约束「单次运行控制在 10 分钟内」发现 runner 最坏耗时 870s 无整轮上限，属无人值守稳定性缺口（卡死的用例虽会按 150s 杀进程，但 5 条叠加即超时，且整轮被拖住后没有「剩余预算不足就跳过」的机制）；同时把本轮两处耗时观察沉淀成判据，防止下一轮误判成脚本问题。
- **版本号**：1.3.10 → **1.3.11**。
- **回归验证**：① 预算演练 `REGRESSION_TOTAL_BUDGET=25 --ids ACC-01,ACC-02 --tag probe_budget` → ACC-01 PASS（`timeout_s=21`、6.9s）、ACC-02 `SKIPPED`（已用 10.2s 剩余 14.8s<20s）、`elapsed_s=10.2 ≤ 25s`、`skipped=1`、cases.json 中 ACC-02 状态未被改动；② 改后整批 `--ids AUTH-01,BIZ-02,EXC-01,ACC-01,AUTH-02 --tag reverify_v1311` → **5/5 PASS**，`skill_version=1.3.11`、`budget_s=540`、`elapsed_s` 落盘。

### v1.3.10 — 2026-12-17（回归复盘 · 兜底分支打日志 + 同轮多条 main 偏高判据）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.9 → 1.3.10；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 3 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.9`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\workers\biz01_home_list.py`（L4 JS 兜底分支前打印 `[INFO] BIZ-01 L4 原生 click 4s 未跳转（hover 换显隐竞争），改走 JS click 兜底`）；`...\regression\run_cases.py`（`run_case` 结果新增 `notes` 字段，采集 stdout 的 `[INFO]` 行）。
- **改前 → 改后**：
  1. 兜底可观测：改前 BIZ-01 的 JS click 兜底静默执行，且 `run_cases.py` 只采集 `[ASSERT]`/`[RESULT]`，复验 `main=14.9s`（基线 3.5–4.8s）只能靠耗时差猜走了兜底 → 改后 worker 兜底时打印 `[INFO]` 标记，runner 收进结果 JSON 的 `notes`，日志/结果可直接区分「站点慢」和「走了兜底」。
  2. 耗时判据：新增「`browser_start` 正常 + 同轮多条 `main` 同时偏高 + 断言全过 → 站点/网络瞬时延迟，不改 Page(timeout)/不加 sleep；某条固定步骤反复超时才查定位器」。
  3. 通用规则：脚本里任何重试/兜底/降级分支都要打 `[INFO]` 日志，供下一轮归因。
- **为什么改**：v1.3.9 复验时 BIZ-01 `main=14.9s`、AUTH-01 `main=10.2s` 偏高但均 PASS，BIZ-01 的耗时差指向 hover 兜底被触发，可旧脚本静默兜底、runner 也不收 `[INFO]`，没有证据可写进报告/经验，属可观测性缺口。
- **版本号**：1.3.9 → **1.3.10**。
- **回归验证**：用改后 v1.3.10 重跑 BIZ-01 两次（`probe_note_check`，`notes` 均出现兜底 `[INFO]`、两次 PASS）→ 整批 5 条 `--tag reverify_v1310` **5/5 PASS**，`run_last.json` 的 `skill_version=1.3.10`。

### v1.3.9 — 2026-12-17（回归复盘 · 结果可追溯 skill 版本 + warmup 漂移判据）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.8 → 1.3.9；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 3 条并更新轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.8`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（新增 `skill_version()`，summary 增加 `skill_version` 字段，首行日志打印 `[REGRESSION] skill_version=…`）。
- **改前 → 改后**：
  1. 版本可追溯：改前 `run_last.json` / `run_history/*.json` 只记 `time/tag/site_id/warmup_s/...`，没有 skill 版本，无法证明「复验用的是改后版本」→ 改后 summary 增加 `skill_version`（读 SKILL.md frontmatter 的 `version`），首行日志同步打印 `[REGRESSION] skill_version=1.3.9 tag=… site=… 本轮 N 条: …`。
  2. 耗时判据：改前只写「预热正常 + 仅单条 browser_start 5s 级 → 本机抖动」→ 改后补「`warmup_s` 0.6→1.3s 这类 2 倍级漂移仍属正常，不据此判环境异常；只有同轮连续多条 `browser_start` >2s 才排查残留进程/磁盘」，判定仍以「仅单条偏高 + main 正常 + 用例 PASS」三条件为准。
  3. 轮换进度：记录本轮 5 条（AUTH-01/ACC-01/BIZ-01/EXC-02/ACC-02）5/5 PASS。
- **为什么改**：本轮初跑 5/5 PASS、0 失败 0 阻塞，无定位器可修；复盘时两处发现：① 任务要求「用改后的 skill 重跑确认修复」，但结果文件里没有任何字段标明所用 skill 版本，事后无法自证，属可追溯性缺口；② 本轮 `warmup_s=1.3s`（历史 0.6–0.7s）且 BIZ-01 `browser_start=2.8s`（main 4.3s 正常、PASS），需把「warmup 漂移不算异常」写进判据，防止下一轮误查环境。
- **版本号**：1.3.8 → **1.3.9**。
- **回归验证**：用改后 v1.3.9 复验本轮 5 条（`--ids AUTH-01,ACC-01,BIZ-01,EXC-02,ACC-02 --tag reverify_v139`）→ **5/5 PASS**，日志首行 `skill_version=1.3.9`，`run_last.json` 的 `skill_version` 为 `1.3.9`；BIZ-01 `browser_start` 回到 0.6s，抖动未复现。

### v1.3.8 — 2026-12-17（回归复盘 · 控制台汇总补阻塞计数 + 预热后单条 browser_start 抖动判据）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.7 → 1.3.8；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 4 条并更新轮换进度；本变更日志；旧版备份 `SKILL.md.bak_v1.3.7`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（末尾汇总行补打印「失败 / 阻塞 / 未通过合计」）。
- **改前 → 改后**：
  1. 汇总行：改前 `共 N 条，通过 P，未通过 {failed}`（`failed` 不含 BLOCKED，有阻塞时会显示「未通过 0」）→ 改后 `共 N 条，通过 P，失败 F，阻塞 B（未通过合计 U）`，与 `run_last.json` 的 `passed/blocked/failed/not_passed` 四字段一一对应。
  2. 耗时判据：改前只有「首条冷启动 → 预热」和「`main` 大 = 页面/等待问题」→ 改后补「预热正常、仅单条 `browser_start` 偶发 5s 级、`main` 正常且 PASS → 本机瞬时抖动，不改脚本/helper」的判据与反例边界（连续多条都高才查残留 chrome/进程占用）。
  3. 汇总口径：写明判定全绿以 `run_last.json` 四字段为准，控制台行只作速览。
- **为什么改**：本轮初跑 5/5 PASS（AUTH-01/EXC-02/ACC-02/BIZ-02/EXC-01），无失败可修；复盘时两处发现：① EXC-02 单条 `browser_start=5.3s`（预热 0.7s、其余 0.6–0.7s、`main=4.3s` 正常），属本机瞬时抖动，需要把「预热后仍偶发单条偏高」写进判据，防止下一轮误改定位器/等待；② 读 runner 末尾汇总行发现 `未通过 {failed}` 漏了 BLOCKED 计数，无人值守只看尾部日志会把阻塞误当全绿，属告警可观测性缺口，一并修正。
- **版本号**：1.3.7 → **1.3.8**。
- **回归验证**：用改后 v1.3.8 的 skill 重跑本轮 5 条（`--ids AUTH-01,EXC-02,ACC-02,BIZ-02,EXC-01 --tag reverify_v138`）→ **5/5 PASS**，控制台汇总行显示 `通过 5，失败 0，阻塞 0（未通过合计 0）`；`run_last.json` 四字段一致。

### v1.3.7 — 2026-12-17（回归复盘 · sites.csv 站点ID 留空容错 + 多行站点 + 人工 blocked 显式复验解除）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.6 → 1.3.7；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 3 条并更新工作区约定里 `sites.csv` 的说明；本变更日志；旧版备份 `SKILL.md.bak_v1.3.6`）。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`。
- **改前 → 改后**：
  1. 输入解析：改前 `load_sites()` 只收 `站点ID` 非空的行，CSV 站点ID 列留空时 `--site site-a` 直接 `SystemExit("sites.csv 里没有站点ID=site-a")`，启动即失败 → 改后按行序给空 ID 回退 `site-a/site-b/site-c…`、跳过无网址空行；`--site` 默认 `site-a` 仍指向第一行。
  2. 人工阻塞解除：改前 `update_case_state` 只在 `blocked.auto` 时 PASS 自动解除，人工登记的 blocked（AUTH-01）在 `--ids AUTH-01` 显式复验 PASS 后仍残留、继续被轮换跳过 → 改后新增 `explicit` 参数：任意 PASS 解除 auto 阻塞，`--ids` 显式运行的 PASS 同时解除人工 blocked（轮换自动选中 PASS 不动人工标记）。
  3. 多站点行与 URL 形态：写明 `sites.csv` 可能一次给多行站点（本轮 3 行）时 `--site` 只选与题库/档案匹配的行（默认第一行 site-a），第一行网址可以是完整登录页 URL，`base_url()` 仍取 scheme+netloc 拼路径。
- **为什么改**：本轮 `sites.csv` 更新为 3 行、站点ID 全空、8081 账号换新、网址改为完整登录页；首跑因旧解析器直接退出（无任何用例执行、无现场可 dump）。修复后初跑 5 条（EXC-01/BIZ-02/ACC-01/AUTH-02/BIZ-01）5/5 PASS；再按 blocked.unblock 对新账号显式复验 AUTH-01 → PASS（10.9s，5 条断言含刷新后 `.logout` 仍可见），但旧逻辑未解除其人工 blocked，故一并补齐解除规则。8 条题库至此全部可运行、无 blocked。
- **版本号**：1.3.6 → **1.3.7**。
- **回归验证**：`load_sites()` 对 3 行空 ID 的 sites.csv 返回 `site-a/site-b/site-c`（site-a=8081）；改后 `--ids AUTH-01 --tag reverify_v137` 复验 PASS 且 cases.json 自动清除 `blocked`；`--ids EXC-01,BIZ-02,ACC-01,AUTH-02,BIZ-01 --tag reverify_v137` 整批 5/5 PASS；`pick_cases()` 预览下一轮不含 blocked。

### v1.3.6 — 2026-12-17（回归复盘 · 外部资源拖垮页面 load 超时容忍 + 无人值守 BLOCKED 协议 + teardown 计时）

- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.5 → 1.3.6；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 6 条；本变更日志；旧版备份 `SKILL.md.bak_v1.3.5`）。`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\helper\selenium_helper.py`（`Page.open()` 新增 `tolerate_load_timeout=True` 容忍分支）。配套工作区改动：`D:\work\2026-12-16-09-09-39\scripts\regression\workers\common.py`（新增 `BlockedError`/`blocked()`，`run_case` 捕获 BlockedError 打印 `[RESULT] BLOCKED:` 并返回 2，`[TIMING]` 增加 `teardown`，`total` 含 quit+rmtree）、`...\regression\run_cases.py`（解析 `[RESULT] BLOCKED` → `status=BLOCKED`；`update_case_state` 自动写 `blocked{auto:true}` 退出轮换、PASS 自动解除 auto blocked；summary 新增 `blocked`/`not_passed`，`failed` 只计 FAIL/TIMEOUT）。
- **改前 → 改后**：
  1. 页面加载超时：改前 `Page.open()` 直接 `driver.get()`，被外链统计/外链图/外链 iframe 拖住 load 事件时撞 30s `page_load_timeout` 抛 `TimeoutException`，用例直接判 FAIL（本轮 EXC-02 即如此，其实 DOM 早已渲染）→ 改后捕获 `TimeoutException` 打印 `[WARN] 页面 load 事件超时（外部资源挂起）`、`window.stop()` 中止剩余加载并继续，交后续显式等待/断言判定；`tolerate_load_timeout=False` 可恢复严格失败。
  2. 阻塞协议：改前无人值守遇验证码/人机验证/凭据无效只能人工在 `cases.json` 补 `blocked` 字段，runner 不识别，`status` 只能是 PASS/FAIL → 改后 worker `common.blocked("原因")` → `[RESULT] BLOCKED:` → runner 记 `status=BLOCKED`、自动写 `blocked{auto:true}` 退出轮换、summary 单独统计，继续跑下一条，不等待、不重试。
  3. 耗时口径：改前 `[TIMING] total` 不含 quit+rmtree，`duration_s` 比 `timing.total` 恒定多 ~2.8s 无法解释 → 改后新增 `teardown≈2.3s` 且 `total` 含 teardown，差值只剩 python 启动+import ≈0.5–0.9s。
- **为什么改**：本轮初跑 5/5 PASS；改后复验（`reverify_v136`）EXC-02 真实失败——现场截图/HTML 证明注册页已渲染，失败在 `Page.open()` 等 load 事件被外链资源（cnzz/外链图/外链 iframe）拖到 30s 超时，属通用等待健壮性缺口；同时复盘「无人值守遇验证码要记阻塞并跳过」的约束发现 runner 缺 BLOCKED 状态与自动退出轮换，一并补齐。
- **版本号**：1.3.5 → **1.3.6**。
- **回归验证**：自测桩验证 BLOCKED 链路（`status=BLOCKED`、自动写 `blocked` 并被 `pick_cases` 跳过、PASS 自动解除 auto blocked、人工 blocked 保留）；强制 `page_load_timeout=0.4` 验证 `Page.open()` 走 `[WARN]` 容忍分支不抛异常；修后 EXC-02 单例 `--tag reverify_v136_exc02_r1` PASS（6.8s），整批 `--tag reverify_v136` → **5/5 PASS**。

### v1.3.5 — 2026-12-17（回归复盘 · 悬浮换显隐锚点丢点击：轮询 URL + JS 兜底）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.4 → 1.3.5；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 4 条并修正 v1.3.1 对 `.hide-btn` 的旧认知；本变更日志）。旧版备份 `SKILL.md.bak_v1.3.4`。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\workers\biz01_home_list.py`（L4 改 `_wait_url` 轮询 4s + JS click 兜底 + 再等 6s）、`...\regression\cases.json`（BIZ-01 的 `steps` / `five.异常路径` 补 hover 换显隐说明）。
- **改前 → 改后**：
  1. 交互写法：改前 BIZ-01 用 `visible[0].click()` 后 `time.sleep(1.2)` 只读一次 `current_url` → 改后 `_wait_url()` 轮询最多 4s；未跳转对同一锚点 `execute_script("arguments[0].click();", target)` 兜底一次再等 6s；`steps` 同步。
  2. 经验认知：改前把 `.btn.hide-btn` 当静态隐藏副本 → 改后写明它是 hover 时替换 `a.buy-btn`（`display:none`）的交互锚点，原生 click 移鼠标触发 hover 会丢点击；给出判据（截图橙色悬浮态、HTML 里被点 buy-btn 带 `display:none`、相邻 `.hide-con` 为 block、URL 仍是 `/`）与处理（轮询 URL + JS click，不当作功能 bug、不改站点）。
- **为什么改**：`reverify_v134` 复验 5 条中 BIZ-01 L4 失败（初跑同脚本 PASS、`timing.main=4.8s` 正常），现场证据指向 hover 换显隐与原生 click 的竞争，属脚本交互不稳；同时原脚本的固定 `sleep(1.2)` + 单次读 URL 违反 skill 自己的等待规则。
- **版本号**：1.3.4 → **1.3.5**。
- **回归验证**：改后 BIZ-01 连跑 3 次均 PASS；同批 5 条 `--tag reverify_v135` → 5/5 PASS。

### v1.3.4 — 2026-12-17（回归复盘 · 首条冷启动归因修正 + 预热可观测）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.3 → 1.3.4；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 3 条并修正 13:59 轮「53.2s 属页面加载抖动」的误判；本变更日志）。旧版备份 `SKILL.md.bak_v1.3.3`。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\run_cases.py`（新增 `warmup()` 预热并打印 `[WARMUP]`、summary 加 `warmup_s`、每条结果加 `first_in_round`）。
- **改前 → 改后**：
  1. 冷启动归属：改前（v1.3.3 实战经验）把 13:59 轮首条 ACC-02 53.2s 记成「瞬时页面加载抖动」→ 改后由 timing 证伪：15:06 轮首条 ACC-01 `browser_start=55.5s`、`main=4.1s`，`se-metadata.json` mtime 15:07:54 落在该窗口内，同轮第 2–5 条 `browser_start=0.6s`，定性为「轮次首条 webdriver 启动时 Selenium Manager 在线查/刷新驱动」，写明判法（只慢首条 + browser_start 大 + main 正常 → 别改 Page(timeout)/定位器/加 sleep）。
  2. 可观测性：改前首条用例的 `duration_s` 混入环境冷启动，跨轮不可比 → 改后 `run_cases.py` 挑完用例先做 `[WARMUP]`（起一次 headless Chrome 再 quit，不访问站点，120s 超时清进程树），耗时写入 summary `warmup_s`；每条结果记 `first_in_round`。
- **为什么改**：本轮 5/5 PASS 无失败；唯一异常 62.3s 被 timing 准确拆成 browser_start 55.5s + main 4.1s，既纠正上轮错误归因，也把冷启动成本从用例结果中剥离，防止下一轮再把环境耗时误判成站点/脚本问题。
- **版本号**：1.3.3 → **1.3.4**。
- **回归验证**：改后重跑同批 5 条（`--tag reverify_v134`）→ 5/5 PASS；`run_last.json` 含 `warmup_s`，用例 `timing.browser_start≈0.6s`。

### v1.3.3 — 2026-12-17（回归复盘 · 耗时可观测 + 超时清整棵进程树）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.2 → 1.3.3；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 4 条并更新轮换进度；本变更日志）。旧版备份 `SKILL.md.bak_v1.3.2`。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\workers\common.py`（`run_case` 打印 `[TIMING] browser_start/main/total`）、`...\regression\run_cases.py`（`Popen + communicate(timeout)` 超时 `taskkill /F /T` 杀进程树、`_sweep_stale_profiles()` 清 >1h 残留临时 profile、解析 `[TIMING]` 入结果 `timing`、记录 `started_at`、`REGRESSION_CASE_TIMEOUT` 可覆盖超时）。
- **改前 → 改后**：
  1. 耗时定位：改前结果里只有总 `duration_s`，ACC-02 53.2s 这种异常无法判断慢在浏览器启动还是页面加载 → 改后每条用例输出 `[TIMING] browser_start=…s main=…s total=…s` 并写入结果 JSON 的 `timing`。
  2. 超时清理：改前 `subprocess.run(timeout=…)` 只杀 python 子进程，chrome/chromedriver 可能成孤儿，且被杀用例的临时 profile 无法 `rmtree` → 改后 `Popen + communicate` 超时走 `taskkill /F /T` 杀整棵进程树、启动前清 >1h 的 `sel_*` 残留；实测 2s 超时演练：2.1s 记 `TIMEOUT`、无残留 chrome。
  3. 记录项：结果 JSON 增加 `started_at` 与 `timing`，便于跨轮次比对。
- **为什么改**：本轮 5/5 PASS 无失败；复盘时唯一异常是 ACC-02 53.2s（历史 5.8s/8.3s），现有 runner 只有总耗时、分不清浏览器启动与页面等待，无法给下一轮留可诊断证据；同时读 runner 代码发现超时分支存在进程树孤儿与临时目录泄漏风险（与 22:09 轮 `Chrome instance exited` 现象呼应），属无人值守稳定性缺口，一并加固。
- **版本号**：1.3.2 → **1.3.3**。
- **回归验证**：用改后 v1.3.3 重跑本轮 5 条（`--tag reverify_v133`）→ 5/5 PASS，结果 JSON 含 `timing` 字段。

### v1.3.2 — 2026-12-17（回归复盘 · 阻塞用例退出轮换 + 选例规则写实）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.1 → 1.3.2；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 4 条并更新轮换进度；本变更日志）。旧版备份 `SKILL.md.bak_v1.3.1`。配套改动：`D:\work\2026-12-16-09-09-39\scripts\regression\cases.json`（AUTH-01 加 `blocked` 对象）、`...\regression\run_cases.py`（`pick_cases()` 默认跳过 `blocked` 用例）。
- **改前 → 改后**：
  1. 阻塞用例轮换：改前只按 run_count/last_run 轮换，AUTH-01 下一轮会被重新选中再次提交无效账号 → 改后 `pick_cases()` 默认过滤 `blocked`，仅 `--ids` 可显式复跑；AUTH-01 写入 `blocked{type,reason,since,evidence,unblock}`。
  2. 选例规则：改前实战经验里给了不准确的"下次会轮换到某几条" → 改后写明精确排序（run_count 升序→last_run 升序→原序，层优先两轮）并附一行预览命令。
  3. 等待写法：改前只有「不用 time.sleep 等元素」 → 改后区分正向等待（显式等待/轮询）与负向稳定窗口（≤1.5s 短轮询）。
- **为什么改**：本轮 5/5 PASS 无失败可修；复盘轮换机制时用 `pick_cases()` 实测下一轮会选中 `AUTH-01`（阻塞：站点回「用户不存在」），与「阻塞只提交 1 次、不重复重试」的规则冲突，属流程缺陷；同时上一轮对轮换范围的预测与实测不符，需把规则写实。
- **版本号**：1.3.1 → **1.3.2**。
- **回归验证**：用改后 v1.3.2 的 skill 重跑本轮 5 条（`--tag reverify_v132`）→ 5/5 PASS；`pick_cases()` 预览下一轮不再包含 AUTH-01 且四层仍覆盖。

### v1.3.1 — 2026-12-17（回归复盘 · 轮换到未跑用例：5/5 PASS，补首页隐藏入口与站外链经验）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.3.0 → 1.3.1；「实战经验（2026-12-17 回归复盘 · 传智播客）」追加 5 条；本变更日志）。旧版备份 `SKILL.md.bak_v1.3.0`。
- **改前 → 改后**：
  1. 首页投资入口：改前只知道 `a.buy-btn` 可点 → 改后写明每个标的同时存在隐藏 `.btn.hide-btn`（同文字「立即投资」同 href），`text:立即投资` 会先命中隐藏节点点不动；改用 `css:a.buy-btn` + `is_displayed()` 过滤后再计数/点击（实测 6 个可见）。
  2. 站内/站外链接：改前未区分 → 改后写明首页 `a.help-center` 指向站外 `user-p2p-test.itheima.net`，站内 `/help` 是 `.helps`；无人值守只访问 `sites.csv` 站，导航元素只断言属性不点击。
  3. 新增本轮实测基线：`/help` 未登录重定向登录页（ACC-02）；登录页初始 `#verifycode` count=0、空表单点 `#login-btn` 停留登录页不进入登录态（AUTH-02）。
  4. 轮换进度：记录 8 条题库的覆盖次数与下次轮换范围。
- **为什么改**：本轮按「未跑过/最久未复跑 + 四层覆盖」轮换 5 条（BIZ-01、ACC-02、AUTH-02 首次 + EXC-02、ACC-01 复跑）**全部 PASS，0 失败、0 阻塞**；无失败可修，但对首次执行的 BIZ-01 做复盘时发现「同文案隐藏副本」和「站外 href」两个会让下一个新脚本踩坑的点（档案 `profiles/home.json` 里同时存在 6 个可见 `a.buy-btn` 与 6 个隐藏 `.btn.hide-btn`），因此沉淀进实战经验；AUTH-01 仍是 `sites.csv` 账号无效（阻塞需人工），本轮未被选中、未重复提交登录。
- **版本号**：1.3.0 → **1.3.1**。
- **回归验证**：用改后 v1.3.1 重跑 BIZ-01 / ACC-02 / AUTH-02（`--tag reverify_v131`）确认 3/3 PASS，BIZ-01 连跑两遍结果一致（可复跑）。

### v1.3.0 — 2026-12-17（测试模式 + 大型复杂网站专项：从「能跑」到「测得好、扛得大」）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.2.1 → 1.3.0；description 增加测试类触发词；新增「测试模式」与「大型复杂网站专项」两章；更新「第一版边界」；本变更日志）。
- **改前 → 改后**：
  1. 测试能力：改前 SKILL.md 只讲「探查 → 写脚本 → 试跑 → 自愈」，用例设计与断言只有零散经验 → 改后新增「测试模式」：页面/板块清单 → 五要素分析 → 正向/边界/异常用例 → 跨页面串联；断言按维度选择（存在/文字/URL/输入约束/跨页一致/非法输入/访问控制/登录成功判定）；失败四分类；用例独立、可复跑、留证据三条铁律；报告模板；POM 规范。
  2. 复杂站点能力：改前 MVP 写明「不支持多标签页、文件上传、日期控件、纯下载」→ 改后新增「大型复杂网站专项」：多窗口切换、Shadow DOM、非原生下拉/日期控件、文件上传、遮罩/弹窗清理、慢页面超时、多步骤流程；边界章节同步更新（仅剩动态验证码/人机验证/纯下载/扩展不支持）。
  3. 触发词：改前只覆盖「自动操作网站/写脚本」→ 改后补「自动化测试、测试用例、回归测试、断言」。
- **为什么改**：用户要做「高质量高效率、能扛大型复杂网站的 Selenium 自动化测试」，而原 v1.2.x 的定位是「自动操作 + 脚本生成」，测试方法论只散落在实战经验里、复杂站点能力还被列在明确不支持里；按 skill-creator 的升级流程把这两块沉进正文，以后新站点照此执行。
- **版本号**：1.2.1 → **1.3.0**。
- **验证题**（用 skill-creator 的评测思路，拿一个真实复杂站跑）：
  - 题 1：「用 selenium 对这个站点做一次自动化测试，覆盖主要页面」→ 期望：先列页面清单 + 五要素分析，再出正向/边界/异常用例，有报告。
  - 题 2：「这个页面有个新窗口打开的链接，测它」→ 期望：用 window_handles 切换并断言，失败有截图。
  - 题 3：「帮我回归测一下登录功能」→ 期望：走登录页档案，断言「已登录标志/未登录提示消失」，错密码用例有负向断言。

### v1.2.1 — 2026-12-17（回归复盘第二轮：工作区约定 + 表述修正）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（`version` 1.2.0 → 1.2.1；实战经验新增「回归复盘工作区约定」；修正错密码用例固定号/提示语义的表述；本变更日志）。
- **改前 → 改后**：
  1. 工作区约定：改前只有零散路径 → 改后集中列出 `sites.csv / cases.json / profiles / workers(common.py) / run_cases.py / artifacts / reports / probes` 的职责、字段与 `--tag initial` / `--ids ... --tag reverify_rN` 命令。
  2. 错密码提示认知：改前误写「18800000000 站内存在」→ 改后实测修正为「未知账号可能回『用户不存在』（如 site-a 账号），也可能回『密码错误1次,达到3次将锁定账户』（随机号码），两种都是被拒语义；固定号每次只出『密码错误1次』，重复跑可能累计计数，改用每次随机号（199 + 时分秒 8 位）+ 只提交 1 次」。
- **为什么改**：用 v1.2.0 重跑 AUTH-01 仍同因失败（`AUTH-01_20261217_110813.png/.html` #err 仍「用户不存在」，接口仍 `status:100 用户不存在`），确认是外部测试数据无效、按规则终止迭代；复跑 EXC-01 时发现提示语义与 v1.2.0 的描述不一致，需要修正表述并把工作区约定沉淀下来，减少下次无人值守的摸索成本。反思见 `artifacts/reflection_round2.json`。
- **版本号**：1.2.0 → **1.2.1**。

### v1.2.0 — 2026-12-17（回归复盘 · 传智播客：凭据阻塞判定与站点档案）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（frontmatter `version` 1.1.0 → 1.2.0；「停下来找用户的情况」新增「凭据/测试数据无效」条目 + 固定验证码例外；新增「实战经验（2026-12-17 回归复盘 · 传智播客 121.43.169.97:8081）」；本变更日志）。配套产物在 `D:\work\2026-12-16-09-09-39\scripts\regression\`（cases.json、profiles/、workers/、run_cases.py、reports/、artifacts/reflection_round1.json）。
- **改前 → 改后**：
  1. 登录失败处理：改前只有「修定位器/等待/断言，最多 3 轮」→ 改后新增「服务端返回『用户不存在/账号不存在』= 凭据/测试数据无效，判阻塞（需人工）：只提交 1 次 + dump_failure 留证，不改定位器、不重试（防连续 3 次锁号 1 分钟）；无人值守跳过并继续其他用例」。
  2. 验证码分类：改前只笼统「出现验证码就停下找用户」→ 改后写明「固定值已在输入清单（sites.csv 验证码情况）= 按固定值填；动态/短信码 = 转人工、禁止枚举」。
  3. 站点实战经验：改前缺本回归站点档案定位器 → 改后补登录/注册/找回/首页/受保护页的元素、`#err` 错误提示、`#verifycode` 条件渲染、错误图片码弹层与按钮不倒计时、找回页 tab 切换与 `#phone maxlength=11`、首页 `a.buy-btn` 与未登录重定向。
  4. 回归停止条件：改前未说明外部凭据阻塞还要不要跑满 3 轮 → 改后写明「改后重跑 1 次同因即标『待人工处理』，不跑满 3 轮、不反复提交」。
  5. 隔离 profile 的 runner：改前只有 helper `run_script`（共享 profile）→ 改后记录 `run_case` 写法（临时 profile + dump_failure + quit/rmtree）及「别用站内已存在账号做连错用例（18800000000 会累计锁号）」。
- **为什么改**：本轮 AUTH-01 失败，现场截图 `AUTH-01_20261217_110522.png` + HTML `#err` + 抓包 `net_login_result.json`（POST /member/public/login → `{"status":100,"description":"用户不存在"}`）证明是测试数据无效，不是定位/脚本问题；EXC-01 又暴露 18800000000 存在且错一次就计数，需写进 skill 防止后续回归自我锁号。证据与反思见 `artifacts/reflection_round1.json`、`artifacts/run_last.json`。
- **版本号**：1.1.0 → **1.2.0**。

### v1.1.0 — 2026-12-16（传智播客教学站自主回归复盘）
- **改了哪个文件**：`C:\Users\JieZhao\.workbuddy\skills\selenium-auto\SKILL.md`（本文件，frontmatter 加 `version: 1.1.0`；新增「定位器优先级」第 2 条；新增「实战经验（2026-12-16 传智播客教学站）」节）。配套产物在工作区 `D:\work\2026-12-16-21-41-20`（`pages.py` 页面对象、`test_cases.json` 用例清单、`reflection.json` 反思）。
- **改前 → 改后**：
  1. 定位策略：改前「元素默认存在，直接 find」→ 改后「ng-if/v-if 条件元素先 exists() 探测，期望值来自真实探查而非假设」。
  2. 等待方式：改前无 layer 弹窗处理 → 改后「先关 `a.xubox_close` 遮罩，再 click，JS 兜底」。
  3. 断言模板：改前只断言元素存在/文字出现 → 改后新增「输入约束跨页面一致性断言」+「非法输入必须被拒（后端兜底）」两类模板。
  4. 页面对象：改前无 POM 规范 → 改后新增 POM 章节，用例调语义方法、定位器集中管理。
  5. 验证码处理：改前笼统「验证码停下找用户」→ 改后区分图片码（可自动填、先实测备注值）与短信码（需人工、禁止枚举）。
- **为什么改**：本轮 13 条用例跑出 10 PASS / 2 功能 bug / 1 需人工。两条功能 bug（注册页手机号前端无长度约束、后端也不兜底）暴露断言维度缺失；LOGIN-04 验证码假设错误暴露对条件渲染元素无探测规范；短信码枚举失败暴露验证码分类不清。每条反思见 `artifacts/reflection.json`，证据见 `artifacts/run_last.json` + 截图。
- **版本号**：1.0.0（隐含 baseline）→ **1.1.0**。
