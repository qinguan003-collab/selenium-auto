---
name: selenium-auto
version: 2.0.1
description: 面向真实网站的 Selenium 自动化脚本生成、试跑与自动化测试。当用户要"自动操作某个网站""写一个 Selenium/Python 自动化脚本""自动填表/登录/点击/提交""给这个网站写自动化测试/测试用例/回归测试/断言检查"时使用：先探查真实页面元素并存成元素档案，再生成 .py，再马上试跑，失败按现场自动修复（最多 3 轮），断言通过才交付；测试模式另有「页面板块五要素 → 正向/边界/异常 → 跨页面串联」用例设计与报告规范。触发词：selenium、网页自动化、自动点击、自动填表、自动登录、写自动化脚本、自动化测试、测试用例、回归测试、断言。
---

# selenium-auto：根据真实网站自动写 Selenium 脚本，并自己跑通

## 本质

装在智能体里的「眼 + 手」插件：智能体是大脑，这里只提供两样东西——**探查真实页面**的工具和**公共辅助库**。流程固定为：一句话任务 → 看真实页面**一次并存成元素档案** → 写 `.py` → 马上跑 → 按失败现场**读档案**修 → 断言通过才交付。核心原则：**页面只探一次，之后只读档案，不反复进页面**。

## 固定路径（不要猜，直接用）

| 东西 | 路径 |
|---|---|
| 技能目录 | `C:\Users\<你的用户名>\.workbuddy\skills\selenium-auto` |
| 公共辅助库 | `C:\Users\<你的用户名>\.workbuddy\skills\selenium-auto\helper\selenium_helper.py` |
| 页面探查脚本 | `C:\Users\<你的用户名>\.workbuddy\skills\selenium-auto\scripts\inspect_page.py` |
| 手动登录脚本 | `C:\Users\<你的用户名>\.workbuddy\skills\selenium-auto\scripts\login_session.py` |
| 生成的脚本存放 | 当前工作区 `scripts/<名字>.py` |
| 截图 / 失败现场 | 当前工作区 `artifacts/` |
| 登录态 profile | `C:\Users\<你的用户名>\.workbuddy\selenium-auto\chrome-profile` |

环境：Windows、本机 Chrome、Selenium 4.x（驱动由 Selenium 自带管理器处理，无需手装 chromedriver）。**解释器以「能 `import selenium` 的那个为准」**——本机 PATH 里的 `python` 曾被切到 WorkBuddy 托管 3.13（无 selenium），`run_cases.py` 会自动切换到装有 selenium 的解释器（如 Python 3.12 + selenium 4.54.0），也可用 `REGRESSION_PYTHON` 指定。浏览器默认**有界面**运行，无人值守设 `SELENIUM_AUTO_HEADLESS=1` 全程无头。

## 工作流程（每次照做）

### 第 0 步：确认输入
需要：**网址** + **一句话任务**（要填什么、点什么、最后应该看到什么）。缺账号/数据就问用户要，不要编。

### 第 1 步：探查真实页面，一次抓全存成档案（禁止凭经验盲写定位器）
在工作区执行：
```bash
python "C:\Users\<你的用户名>\.workbuddy\skills\selenium-auto\scripts\inspect_page.py" "<网址>" --max-elements 400 --wait 3 --json "artifacts/<页面名>.json"
```
- 输出 JSON：`title`、`url`、`screenshot` 路径、`frames[]`（主页面和 iframe 内**所有**可交互元素，含隐藏的；每个元素带 `visible`、`hint`（建议定位器，按 id→name→data-testid→class→aria/label→text 排好，可直接用）、`id/name/label/aria_label/placeholder/text/class/data_testid/options/href/rect`）。
- 默认连隐藏元素一起抓（下拉项、弹出层、tab 里的控件第一次就进档案）；只想要看得见的加 `--visible-only`。
- 页面靠 JS 渲染时 `--wait 3`；基本静态页 `--wait 0.5` 更快。`--max-elements` 默认 400；`--frame-depth` 默认钻 3 层 iframe。
- 需要看真实截图就打开 JSON 里的 `screenshot`。
- **只信探查结果里的属性**，不要猜元素存在。

**档案复用（硬规则，必须遵守）：**
1. 这份 `artifacts/<页面名>.json` 就是该页面的**元素档案**。第 2 步写脚本、第 4 步修脚本，**一律读这份档案**，禁止重新进页面探查。
2. 只有档案里**确实找不到**目标元素时，才允许补探查一次。补探查用 `--merge` 把新元素并进同一份档案，不要覆盖：
   ```bash
   python "C:\Users\<你的用户名>\.workbuddy\skills\selenium-auto\scripts\inspect_page.py" "<网址>" --json "artifacts/<页面名>.json" --merge
   ```
   （典型场景：先手工把下拉展开 / 弹窗叫出来，再带 `--merge` 探一次，把弹出态元素并进档案。）
3. 每个页面一份档案；同一页面后续所有任务都复用它，不再重复探查。

### 第 2 步：把脚本写到工作区 `scripts/<名字>.py`
用下面的模板（公共辅助库靠 `sys.path.insert` 引入，路径必须写死成上表里的绝对路径）：

```python
"""<这个脚本干什么> —— 一句话任务：<原话>

运行：python scripts/<名字>.py
"""
import sys

import os
sys.path.insert(0, os.path.join(os.path.expanduser("~"), ".workbuddy", "skills", "selenium-auto", "helper"))
from selenium_helper import Page, run_script


def main(p: Page):
    p.open("<网址>")
    p.fill("id:xxx", "name:xxx", "label:xxx", text="要填的值")
    p.select("id:xxx", "name:xxx", label="选项文字")
    p.click("id:xxx", "text:按钮文字", "css:xxx")
    p.assert_url("<地址里应出现的片段>", timeout=10)
    p.assert_text("<页面上应出现的文字>", timeout=10)


if __name__ == "__main__":
    run_script(main, "<脚本名>")
```

### 第 3 步：马上试跑
在工作区执行：
```bash
python scripts/<名字>.py
```
- 成功标志：stdout 最后是 `[RESULT] PASS`（退出码 0）。
- **没有断言、只是没报错，不算跑通。** 每个脚本至少要有 1 个结果断言（`assert_text` / `assert_url` / `assert_exists`）。

### 第 4 步：失败 → 看现场自愈（最多 3 轮）
失败时 stderr 有两样东西：
- `[FAILURE-ARTIFACTS] {...}`：截图 png、页面 HTML、`url`、`title`、`alert_text`
- `[RESULT] FAIL: 异常类型: 说明` + 堆栈

修复动作：
1. **先读第 1 步存的元素档案**，在里面重新确认元素；只在档案里确实没有时，才按第 1 步的 `--merge` 补探查一次（不要整页重探、更不要反复重探）。
2. 看失败现场的截图/HTML 辅助判断；JS 渲染不全才考虑把 `--wait` 调大后再 `--merge`。
3. 修定位器（优先用档案里的 `hint`；加/换候选、改 `text:` 为 `css:`/`name:`、检查是否在 iframe 里）、修等待（把 `timeout` 调大）、修断言文字。
4. 重跑。共最多 3 轮；**3 轮仍失败就停手**，把已试过什么、卡在哪、截图/HTML 路径讲清楚，问用户。

### 停下来找用户的情况（不要硬刚）
- 出现**验证码、短信验证、扫码登录、人机验证、滑块**：停，告诉用户“需要你在弹出的浏览器里操作一下”。
  - 例外：验证码/图片码的固定值已在输入清单（如 sites.csv 的「验证码情况」列）里明确给出 → 按固定值填；动态/短信验证码无法自动获取 → 仍停下转人工，**禁止枚举候选码**。
- **凭据/测试数据无效**：登录表单已正确填入并提交，但页面或接口明确返回「用户不存在」「账号不存在」等（`#err`/接口响应）→ 这是**凭据或测试数据问题，不是定位失效**：不要改定位器、不要反复重试（同一账号连续错误 3 次会被锁定 1 分钟）。无人值守任务里只提交 1 次并 `dump_failure` 留证，记为**「阻塞（需人工）」**，跳过依赖登录态的用例，继续跑其余用例。
- 需要登录但 profile 里还没登录态：让用户先跑一次
  ```bash
  python "C:\Users\<你的用户名>\.workbuddy\skills\selenium-auto\scripts\login_session.py" "<登录页网址>"
  ```
  用户在弹窗里完成登录后**直接关闭浏览器窗口**，登录态就保存进 profile；之后脚本直接复用，不用再登。
- **禁止绕过或破解验证码/人机验证**，禁止暴力尝试自动化脚本。

### 第 5 步：交付
交付时说明：脚本路径、运行命令、跑通时各步断言了什么、本次修过哪些点（如有）。如果生成的脚本后续还会复用，提醒登录态保存在 profile。

## 生成脚本要遵守的规则

1. **定位器优先级**（身份信息越稳定越靠前）：
   `id` → `name` → `css`（选短而稳的 `[data-testid]` / `#id` / `.class`）→ `label` / `aria` / `placeholder` → `text`（按钮、链接文字）→ 最简 `xpath`。
   每个元素给 **2–3 个候选**，按优先级排。
2. **ng-if / 条件渲染元素必须先探测再操作**：Angular/Vue 的 `ng-if`、`v-if` 元素在条件不满足时**根本不在 DOM 里**，直接 `find`/`send_keys` 会抛 `NoSuchElementException`。这类元素先用 `exists()`（短超时、不抛异常）判断在不在，再决定动作；不要假设「元素一定存在」。例：某站登录页 `#verifycode` 带 `ng-if="verifycode_show"`，初始 count=0，输错 3 次后账户被锁定、验证码始终不出现——期望值必须来自真实探查，不能照搬通用假设。
3. **不用 `time.sleep` 等元素**；用辅助库的显式等待（`fill/click/find` 自带 `timeout`）。
3. **不写坐标、不写“第 3 个 div”** 这类随布局变的定位。
4. **iframe 里的元素**必须用 `with p.frame("id:xxx", "name:xxx", "xpath:(//iframe)[1]"):` 包起来，退出自动回主页面。
5. **浏览器原生弹窗**（alert / confirm / prompt）用 `p.accept_alert()` / `p.dismiss_alert()`，它返回弹窗文字，可以用它做断言。
6. **页面内自定义弹窗/提示**是普通 DOM，正常 `click` / `assert_text` 即可。

## 定位器写法（辅助库 DSL）

| 写法 | 含义 |
|---|---|
| `"id:user-name"` | By.ID |
| `"name:password"` | By.NAME |
| `"css:#login-button"` / `"css:input[name='q']"` | By.CSS_SELECTOR |
| `"xpath://button[@type='submit']"` | By.XPATH |
| `"class:btn-primary"` | By.CLASS_NAME |
| `"link:Sign in"` | By.LINK_TEXT（完整链接文字） |
| `"text:登录"` | 按钮/链接/提交按钮的可见文字**精确**匹配 |
| `"text*:登录"` | 按钮/链接文字**包含**匹配 |
| `"label:用户名"` | label 文字 / aria-label / placeholder 匹配到的输入控件 |
| `"aria:Username"` / `"placeholder:请输入"` | aria-label / placeholder 单独匹配 |
| `(By.ID, "user-name")` | 也接受 Selenium 原生 `(By, value)` 元组 |

## Page 常用方法

```python
p = Page()                      # 启动有界面 Chrome（复用登录态 profile）
p.open(url, settle=0.4)         # 打开网址并等页面 ready
p.find("id:xxx", ...)           # 按候选找元素，返回 WebElement
p.exists("id:xxx", timeout=3)   # 在不在（不抛异常）
p.click("id:xxx", "text:提交")   # 等可点 + 滚动居中 + 重试 + JS 兜底
p.fill("id:xxx", text="abc")    # 清空后输入（submit=True 输入后回车）
p.select("name:xxx", label="选项文字")   # 原生 <select>，也支持 value= / index=
p.text("id:xxx")                # 取元素显示文字
with p.frame("id:xxx"): ...     # 进入 iframe，退出回主页面
p.accept_alert(timeout=5)       # 等原生弹窗 → 点确定 → 返回弹窗文字
p.dismiss_alert(timeout=5)      # 等原生弹窗 → 点取消 → 返回弹窗文字
p.assert_text("成功", timeout=10)      # 等正文出现文字
p.assert_url("submitted", timeout=10)  # 等地址栏出现片段
p.assert_exists("id:xxx", timeout=10)  # 等元素出现
p.dump_failure("标签")          # 存截图 + HTML（run_script 失败时自动调用）
run_script(main, "脚本名")       # 统一入口：PASS / FAIL 退出码 / 自动存现场
```

环境变量：`SELENIUM_AUTO_HEADLESS=1` 切无头；`SELENIUM_AUTO_ARTIFACTS` 改截图目录；`SELENIUM_AUTO_PROFILE` 改 profile 目录。

## 测试模式：从「跑通脚本」升级到「测好一个站点」

用户说「测试这个网站 / 写自动化测试 / 回归测试 / 写测试用例」时进入本模式。**只跑通一个脚本不算测试**——测试要有用例设计、断言、报告。

### 用例设计四步（缺一不可）

1. **列页面/板块清单**：从探查档案和站点导航里，把所有主要页面和功能板块列出来（名称 + 入口 URL），先列清单再写代码。
2. **每块做「五要素」分析**：页面目标 / 主要交互 / 输入约束（长度、类型、必填、格式）/ 状态变化（登录前后、提交前后）/ 异常路径（错输入、未登录、重复提交）。
3. **每块出用例**：正向 + 边界 + 异常，每类至少 1 条：
   - 正向：正常流程走通，断言结果；
   - 边界：卡输入约束（maxlength、必填、格式、上下限），由五要素里的「输入约束」直接推出；
   - 异常：错密码/非法输入必须被拒、未登录直访受保护页必须被拦。
4. **补跨页面串联流程**：一条完整业务链（如 注册 → 登录 → 进个人中心 → 退出），每一步都有断言。

### 断言怎么写（按维度挑，别只会 assert_exists）

| 维度 | 断言做法 |
|---|---|
| 存在性 | `p.assert_exists("id:xxx")` |
| 文字 | 正向用 `p.assert_text("成功")`；负向断言错误提示出现（如「密码错误」「验证码错误」） |
| URL | `p.assert_url("路径片段")` |
| 输入约束 | 字段的 `maxlength` / `type` / `pattern` 与期望一致；同类字段跨页面一致（如手机号在注册页与找回页约束应相同） |
| 非法输入 | 前端不拦时补后端兜底用例：提交超长/非法值，断言被拒（如返回格式错误）|
| 访问控制 | 未登录直访受保护页 → 断言被重定向到登录页 |
| 登录成功 | 「已登录标志出现」或「未登录提示消失」，两者有一即可，别只靠某个头像文字 |

**失败分类只准给四种**：通过 / 疑似定位失效（定位器或等待问题）/ 疑似功能 bug（定位对了但页面行为不符预期，留证据）/ 阻塞（需人工，如动态验证码、账号不存在）。

### 用例三条铁律

- **独立**：每条用例自己登录、自己准备数据、跑完清理；登录态用临时 profile（`start_browser(profile_dir=tempfile.mkdtemp())`），一条挂了不影响后面的。
- **可复跑**：连跑两遍结果应一致；不能用「上次残留的数据」当依赖，造数据用时间戳/随机号。
- **留证据**：失败必调 `p.dump_failure("标签")` 存截图 + HTML + url，报告里写路径。

### 报告格式（Markdown）

```markdown
## 测试报告 · <站点> · <时间>
| 用例ID | 层面 | 名称 | 结果 | 说明 |
|---|---|---|---|---|
| TC-01 | 正向 | 正常登录 | 通过 | — |
| TC-02 | 边界 | 手机号超长输入 | 失败 | 疑似功能 bug，见 artifacts/TC-02.png |

汇总：共 X 条 / 通过 Y / 失败 Z / 需人工 N
失败详情：<用例> — 分类 + 证据路径 + 复现步骤
```

### POM（大站必做）

一个页面一个 Page Object 类（如 `LoginPage`），类里放该页的定位器和语义方法（`login(user, pwd)`）；用例只调语义方法不写裸定位器。定位器改动集中在类里一处，失败也容易判「定位失效」还是「功能 bug」。

## 大型复杂网站专项

总原则：**先分模块建档，再写用例**。每页一份元素档案（`--json artifacts/<页面>.json`，下同页复用），按页面/模块拆 POM 文件；别把整站塞进一个脚本。

- **多标签页 / 新窗口切换**（helper 未封装，直接用 `p.driver`）：
  ```python
  from selenium.webdriver.support.ui import WebDriverWait
  before = set(p.driver.window_handles)
  p.click("text:新窗口打开")
  WebDriverWait(p.driver, 10).until(lambda d: len(d.window_handles) > len(before))
  new = (set(p.driver.window_handles) - before).pop()
  p.driver.switch_to.window(new)   # 进新窗口
  # ...操作...
  p.driver.close()                  # 关掉，回原窗口
  p.driver.switch_to.window(list(before)[0])
  ```
- **Shadow DOM**（组件化站点常见）：
  ```python
  from selenium.webdriver.common.by import By
  host = p.driver.find_element(By.CSS_SELECTOR, "my-widget")
  host.shadow_root.find_element(By.CSS_SELECTOR, "button.submit").click()
  ```
- **非原生下拉 / 日期控件**：原生 `<select>` 用 `p.select(...)`；非原生下拉先 `click` 展开 → 等选项出现（`p.find`）→ `click` 选项 → 确认收起；`<input type="date">` 直接 `send_keys("2026-12-17")` 或 JS 设 value。
- **文件上传**：直接对 `input[type=file]` 调 `send_keys(绝对路径)`，不用点"选择文件"按钮：
  ```python
  p.driver.find_element(By.CSS_SELECTOR, "input[type=file]").send_keys(r"D:\path\a.png")
  ```
- **弹窗 / 遮罩 / cookie 横幅**：进页面前先做统一清理——先找常见的同意/关闭按钮（`text:同意`、`text:接受`、`css:.close` 等）点掉；被遮罩挡点击报 `ElementClickInterceptedException` 时用 JS 兜底 `p.driver.execute_script("arguments[0].click();", el)`。
- **慢页面 / 长页面**：探查时 `--wait` 调大（3–5s）并配合 `--frame-depth`；脚本里 `Page(timeout=20)` 拉长超时；单步失败靠显式等待重试，**不用 time.sleep 硬等**；`click` 会滚动居中。
- **多步骤流程**：有先后依赖的写成顺序用例或 fixture（写明前置条件），别让用例碰运气。

## 实战经验（通用规则 · 2026-12-19 提炼）

> 站点档案、历次轮换进度、单次实测数据见 `references/experience-archive.md`；变更记录见 `CHANGELOG.md`。
> 维护规则：一次性/站点特定 → 追加到 experience-archive.md；**跨站点复现 ≥2 次或明确通用 → 提炼到本节**（先查重）；每次改动写 CHANGELOG.md 并升 version。

### 定位与交互
- **条件渲染元素（ng-if / v-if）先 `exists()` 短超时探测再操作**，不要假设元素一定在 DOM 里。
- **同一文案的重复入口要筛可见的**：列表/卡片里的重复控件常同时有可见节点和隐藏节点（如首页「立即投资」= 可见的 `a.buy-btn` + 隐藏的 `.hide-btn`），用稳定 class + `is_displayed()` 过滤后再计数/点击；`text:` 可能先命中隐藏节点导致点不动。
- **hover 换显隐的锚点**：鼠标移到卡片上按钮会被替换（`display:none` ↔ 换一个显出来），原生 `click()` 先移鼠标 → 触发 hover → 点击落空。点后**轮询等 URL/目标元素出现**（不要 sleep 后读一次），4s 未跳转用 `js_click()` 兜底；修完连跑 3 次确认稳定。
- **弹窗/遮罩拦截点击**：先关弹窗（如 `a.xubox_close` / `.close`），残留遮罩再用 JS 兜底点击。
- **登录弹窗常是多层 iframe**：先外层壳再内层表单；同页多个 tab 共用一个 iframe id 时，用 `[src*='关键字']` 区分，不能用 `id:`。
- **站外链接不要在无人值守脚本里点**；只访问 sites.csv 指定站点，导航类断言只看「可见 + 文字/href 属性」。
- **非原生下拉/日期/上传**：下拉先 click 展开 → 等选项 → click 选项 → 确认收起；`<input type="date">` 直接 `send_keys("YYYY-MM-DD")`；上传对 `input[type=file]` 直接 `send_keys(绝对路径)`。
- **多标签页/新窗口**用 `p.driver.window_handles` 切换；**Shadow DOM** 用 `host.shadow_root`。

### 等待与容错
- **不用 `time.sleep` 等元素**：等出现/消失/跳转用显式等待；只有负向断言（没跳转/没进倒计时）才在动作后等一个 ≤1.5s 的短窗口（窗口内可轮询提前结束）。
- **负向断言前先确认字段已离开「发送中/加载中」瞬态**；数量/时间/倒计时类文案用正则匹配，别用固定数字子串（如倒计时过了 60 秒文案就变了）。
- **页面 load 超时容忍**：`Page.open()` 已内置（抛 TimeoutException → 打 `[WARN]` + `window.stop()` 继续）；点击/JS 点击触发导航用 `wait_url()` / `js_click()` / `url()` 同样容忍。判据：`main≈30s` + 0 条断言 + 截图已渲染/URL 已变 → 先怀疑外链资源拖住 load 事件，不改定位器、不加 sleep。
- **Angular 白屏**：DOM 在但 body 带 `ng-cloak`（整页隐藏）→ `Page.open()` 自动重载重试 1 次；L1 断言写 `visible=True`，让白屏在 L1 就明确报错而不是拖到 fill 报模糊的 LocatorError。
- **预热/首条慢是环境冷启动**：只慢在每轮第一条 + `browser_start` 大 + `main` 正常 → Selenium Manager 刷新/Chrome 冷启动，别改 Page(timeout)/加 sleep/换定位器；`warmup_s` 自身 5–50s 都可能是吸收冷启动，**看 `warmup_ok` + 用例 `browser_start`，不看 `warmup_s` 绝对值**。
- **超时用例必须杀整棵进程树 + 轮内清理临时 profile**（被强杀的进程不会执行 finally）；任何自动起的 Chrome 都显式传一次性 `profile_dir`（不要落到持久登录档案）。

### 数据与凭据
- **每条用例独立临时 profile 隔离登录态**：`Page(driver=start_browser(profile_dir=tempfile.mkdtemp()))`，`finally` 里 `quit()` + `rmtree`。
- **账号密码只从环境变量读**；结果/日志写盘前自动脱敏（只出现打码形式）；脚本、报告、邮件不出现明文。
- **凭据/测试数据无效 → 阻塞（需人工）**：登录表单正确提交但返回「用户不存在/密码错误」→ 只提交 1 次、`dump_failure` 留证、`blocked()` 退出轮换；不要改定位器、不要反复重试（连续错 3 次锁 1 分钟）。
- **动态/短信/扫码/人机验证码一律阻塞（需人工），禁止枚举**；只有 sites.csv 的纯数字固定码可直接填；`SITE_CAPTCHA` 须归一化（纯数字 / 空 / DYNAMIC），非数字码遇到验证码框直接 `blocked()`。
- **无人值守不碰系统代理**：回归固定 `SELENIUM_AUTO_NO_PROXY=1` 让 Chrome 绕过系统代理；`net::ERR_*` 网络级错误且 0 条断言 → 归 ENVFAIL，不写回题库。

### 断言与流程
- **每个脚本至少 1 个结果断言**（`assert_text`/`assert_url`/`assert_exists`），没有断言不算跑通；PASS 双闸 = 退出码 0 + ≥1 条 `[ASSERT] PASS`。
- **判登录成功靠「未登录提示消失」**（`wait_text_gone`）比断言某段文字稳，能避开 JS 异步渲染的时间差。
- **输入约束做跨页面一致性断言**（maxlength/type/pattern）；非法输入必须被拒（前端不拦就补后端兜底用例）。
- **未登录直访受保护页 → 断言被重定向到登录页**。
- **结果判定只认独立结果行**（行首 `[RESULT] PASS` / `[RESULT] BLOCKED:` / `[RESULT] FAIL:` 精确匹配，别用 `in` 子串）；顺序 BLOCKED → FAIL → PASS。失败分类只给四种：通过 / 疑似定位失效 / 疑似功能 bug / 阻塞（需人工）。

### 回归系统（runner / helper）
- **退出码语义固定**：0 全部通过 / 1 有未通过（失败·阻塞·跳过或全 blocked）/ 2 预检或参数错误（一条没跑）/ 3 ENVFAIL（环境级失败、整轮中止）。
- **输入预检先行**：sites.csv（必填/表头/重复ID）、cases.json（缺失/损坏）、`--tag`/`--pick`/`--ids`/`--site`、`REGRESSION_*` 环境变量、worker 脚本存在性——全在跑第一条用例前校验，问题归退出码 2，不能流进 worker 变成假 FAIL。
- **环境级失败污染题库要按 `run_history` 回滚**；只在 runner 自身/依赖/网络等启动前故障时回滚，用例真跑出 FAIL 不许回滚。
- **兜底/重试分支必须打 `[INFO]`**（runner 采集进 `notes`）；`[WARN]` 进 `warnings`；PASS 不等于没出事，报告记观察项。
- **日志标记采集先 `strip()` 行首空白**：`[ASSERT]`/`[INFO]`/`[WARN]` 与结果行 `[RESULT]` 的匹配口径必须一致，都用 `ln.strip().startswith()`；否则 worker 输出带缩进/制表符时标记全丢，双闸因 0 条 `[ASSERT] PASS` 误判 FAIL、`[WARN]` 静默丢失。
- **耗时异常先看 `[TIMING]`**（`browser_start`/`main`/`teardown`/`total`），再看 `notes`/`warnings`，别先改定位器。

## 第一版边界（MVP）

- ✅ 支持：单标签页；输入框、文本域、原生下拉、checkbox/radio、按钮/链接、提交；常见账号密码登录（靠 profile 保持登录态）；原生弹窗 alert/confirm；iframe 内元素（多层）；页面内自定义弹窗（当普通 DOM 处理）；多标签页/新窗口切换、Shadow DOM、非原生下拉、日期控件、文件上传（见「大型复杂网站专项」，以 `p.driver` 原生 API 实现）；固定值验证码可直接填。
- ❌ 暂不支持（遇到就说明并停下，或列为第二期）：动态验证码/人机验证/扫码登录（转人工，禁止枚举破解）、纯下载流程、浏览器扩展。
- 不修改系统设置、不装浏览器扩展、不碰用户的默认 Chrome profile。

## 参考文件

| 文件 | 内容 |
|---|---|
| `CHANGELOG.md` | 历次版本变更记录（v1.1.0 起） |
| `references/experience-archive.md` | 站点档案、历次轮换进度、一次性实测数据 |

## 变更日志

见 `CHANGELOG.md`。
