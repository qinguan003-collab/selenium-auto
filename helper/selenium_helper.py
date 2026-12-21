"""selenium-auto 公共辅助库

生成的脚本统一用这里的东西：
- Page：开浏览器、开网页、找元素、点击/填写/下拉、切 iframe、处理原生弹窗、断言、保存失败现场
- run_script：统一的入口包装，成功打印 [RESULT] PASS，失败自动存截图+HTML 再退出码 1

定位器写法（传多个候选，按顺序兜底）：
    "id:user-name"      -> By.ID
    "name:password"     -> By.NAME
    "css:#login-button" -> By.CSS_SELECTOR
    "xpath://button"    -> By.XPATH
    "class:btn-primary" -> By.CLASS_NAME
    "link:Sign in"      -> By.LINK_TEXT
    "text:登录"         -> 按钮/链接/提交按钮的可见文字精确匹配
    "text*:登录"        -> 可见文字包含匹配
    "label:用户名"      -> label 文字 / aria-label / placeholder 匹配到的输入控件
    "aria:Username" / "aria-label:Username" -> 按 aria-label 匹配
    "placeholder:请输入" -> 按 placeholder 匹配
    (By.ID, "user-name") -> 也可以直接传 selenium 的 (By, value) 元组
"""
from __future__ import annotations

import json
import os
import sys
import time
import traceback
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_PROFILE_DIR = Path(
    os.environ.get("SELENIUM_AUTO_PROFILE")
    or (Path.home() / ".workbuddy" / "selenium-auto" / "chrome-profile")
)

__all__ = [
    "By",
    "Keys",
    "Page",
    "LocatorError",
    "start_browser",
    "run_script",
    "artifact_dir",
    "SKILL_DIR",
]


class LocatorError(AssertionError):
    """所有候选定位器都找不到元素。"""


def artifact_dir() -> Path:
    """失败现场 / 截图 / HTML 的存放目录（默认：当前工作目录下 artifacts/）。"""
    d = Path(
        os.environ.get("SELENIUM_AUTO_ARTIFACTS")
        or (Path.cwd() / "artifacts")
    )
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------------------------------------------------------------- 浏览器

def start_browser(
    headless=None,
    profile_dir=None,
    timeout=30,
    download_dir=None,
    extra_args=None,
    no_proxy=None,
):
    """启动本机 Chrome。

    - 有界面运行（headless=False），用固定的 user-data-dir 保存登录态：
      第一次你手动登录一次，之后脚本直接复用这个登录态。
    - 环境变量 SELENIUM_AUTO_HEADLESS=1 可切换无头模式。
    - 驱动由 Selenium 4 自带的管理器自动处理，不用手装 chromedriver。
    - no_proxy=True（或环境变量 SELENIUM_AUTO_NO_PROXY=1）时加 --no-proxy-server：
      无人值守回归只访问 sites.csv 里的直连站点，不能继承 Windows 系统代理
      （系统代理常是失效的本地端口，Chrome 继承后所有页面报 ERR_PROXY_CONNECTION_FAILED）。
    """
    if headless is None:
        headless = os.environ.get("SELENIUM_AUTO_HEADLESS", "0") == "1"
    if no_proxy is None:
        no_proxy = os.environ.get("SELENIUM_AUTO_NO_PROXY", "0") == "1"
    profile = Path(profile_dir) if profile_dir else DEFAULT_PROFILE_DIR
    profile.mkdir(parents=True, exist_ok=True)

    options = Options()
    options.add_argument(f"--user-data-dir={profile}")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--lang=zh-CN")
    if no_proxy:
        # Chrome 默认继承系统代理（WinINET）；系统代理失效时所有请求都会
        # net::ERR_PROXY_CONNECTION_FAILED，而 curl 不走 WinINET 所以正常——据此可区分。
        options.add_argument("--no-proxy-server")
        options.add_argument("--proxy-bypass-list=*")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])

    prefs = {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
    }
    if download_dir:
        dl = Path(download_dir)
        dl.mkdir(parents=True, exist_ok=True)
        prefs["download.default_directory"] = str(dl)
        prefs["download.prompt_for_download"] = False
    options.add_experimental_option("prefs", prefs)

    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,1000")
        options.add_argument("--disable-gpu")
    else:
        options.add_argument("--start-maximized")

    for arg in extra_args or []:
        options.add_argument(arg)

    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(timeout)
    driver.implicitly_wait(0)
    try:
        driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
    except Exception:
        pass
    return driver


# ---------------------------------------------------------------- 定位器解析

_BY_MAP = {
    "id": By.ID,
    "name": By.NAME,
    "css": By.CSS_SELECTOR,
    "class": By.CLASS_NAME,
    "xpath": By.XPATH,
    "link": By.LINK_TEXT,
}


def _xpath_literal(s: str) -> str:
    if "'" not in s:
        return f"'{s}'"
    if '"' not in s:
        return f'"{s}"'
    parts = s.split("'")
    return "concat(" + ', "\'", '.join(f"'{p}'" for p in parts) + ")"


_TEXT_TARGET = (
    "self::button or self::a or self::summary or @role='button' or @role='link' "
    "or @role='tab' or @role='menuitem' "
    "or (self::input and (@type='submit' or @type='button' or @type='reset'))"
)


def _parse_candidate(c):
    """把 'id:xxx' / 'text:提交' 这类简写解析成 (By, value)。"""
    if isinstance(c, (tuple, list)) and len(c) == 2:
        return c[0], c[1]
    if not isinstance(c, str):
        raise ValueError(f"不认识的定位器: {c!r}")

    prefix, sep, rest = c.partition(":")
    if not sep:
        raise ValueError(
            f"定位器 {c!r} 缺少前缀，示例: 'id:user-name' / 'css:#login' / 'text:登录'"
        )
    prefix = prefix.strip().lower()
    rest = rest.strip()

    if prefix in _BY_MAP:
        return _BY_MAP[prefix], rest

    lit = _xpath_literal(rest)
    if prefix == "text":
        xp = (
            f"//*[({_TEXT_TARGET}) and "
            f"(normalize-space(.)={lit} or normalize-space(text())={lit} or @value={lit})]"
        )
        return By.XPATH, xp
    if prefix == "text*":
        xp = (
            f"//*[({_TEXT_TARGET}) and "
            f"(contains(normalize-space(.), {lit}) or contains(normalize-space(text()), {lit}) "
            f"or contains(@value, {lit}))]"
        )
        return By.XPATH, xp
    if prefix in ("aria", "aria-label"):
        return By.XPATH, f"//*[@aria-label={lit}]"
    if prefix == "placeholder":
        return By.XPATH, f"//*[@placeholder={lit}]"
    if prefix == "label":
        xp = (
            f"(//label[normalize-space(.)={lit}]//*[self::input or self::textarea or self::select])"
            f" | (//*[@aria-label={lit}])"
            f" | (//*[@placeholder={lit}])"
        )
        return By.XPATH, xp
    raise ValueError(
        f"未知的定位器前缀 {prefix!r}；可用: id/name/css/xpath/class/link/text/text*/label"
    )


def _short(c) -> str:
    return str(c)


def _locate_once(driver, by, value, visible=True, scope=None):
    root = scope if scope is not None else driver
    try:
        node = root.find_element(by, value)
    except (NoSuchElementException, StaleElementReferenceException):
        return False
    except WebDriverException:
        return False
    if visible:
        try:
            return node if node.is_displayed() else False
        except StaleElementReferenceException:
            return False
    return node


# ---------------------------------------------------------------- Page

class Page:
    """开浏览器 + 常用动作。脚本里 p = Page() 然后逐行写步骤。"""

    def __init__(self, driver=None, timeout=10, headless=None):
        self.driver = driver or start_browser(headless=headless)
        self.timeout = timeout
        self.last_candidate = None

    # ---- 进入/退出 ----

    def open(self, url, settle=0.4, tolerate_load_timeout=True, wait_render=True, render_timeout=6.0):
        """打开网页并等 document.readyState 变成 complete。

        tolerate_load_timeout=True（默认）：页面 load 事件被外部挂起资源（外链统计脚本、
        外链图片/iframe）拖到 page_load_timeout 时，`driver.get()` 会抛
        TimeoutException（消息形如 "Timed out receiving message from renderer"），
        但 DOM 往往早已可用。此时打印 [WARN]、执行 window.stop() 中止剩余加载并继续，
        交给后面的显式等待/断言判断页面真实状态；要严格按加载失败处理就传 False。

        wait_render=True（默认，v1.3.14 新增）：DOM ready 后再确认页面真的「渲染出来了」。
        Angular 站点（如 body 带 ng-cloak）在 JS 未完成 bootstrap 时会整页白屏：
        DOM 里元素都在（visible=False 能查到）、但 is_displayed() 全是 False，后续
        fill/click 会白等十几秒再报 LocatorError。这里检测到「未渲染态」提示 [INFO] 并
        自动重载重试 1 次（不改变页面内容，等同用户按 F5）；仍不行打 [WARN] 交给断言判定。
        """
        try:
            self.driver.get(url)
        except TimeoutException:
            if not tolerate_load_timeout:
                raise
            print(
                f"[WARN] 页面 load 事件超时（外部资源挂起）：{url}，已中止剩余加载继续",
                flush=True,
            )
            try:
                self.driver.execute_script("window.stop();")
            except Exception:
                pass
            if settle:
                time.sleep(settle)
            if wait_render and not self.wait_rendered(timeout=render_timeout):
                print(f"[WARN] 页面持续处于未渲染态（ng-cloak/白屏）：{url}，继续交给断言判定", flush=True)
            return self
        try:
            self.wait_ready()
        except TimeoutException:
            if not tolerate_load_timeout:
                raise
            print(f"[WARN] readyState 未到 complete（外部资源挂起）：{url}，继续", flush=True)
        if settle:
            time.sleep(settle)
        if wait_render and not self.wait_rendered(timeout=render_timeout):
            print(f"[WARN] 页面持续处于未渲染态（ng-cloak/白屏）：{url}，继续交给断言判定", flush=True)
        return self

    def _is_unrendered(self) -> bool:
        """页面是否处于「DOM 有了但没渲染」的白屏态（Angular ng-cloak 未移除 / body 隐藏 / 无高度）。"""
        try:
            return bool(self.driver.execute_script(
                "var b=document.body; if(!b) return true;"
                "if(b.hasAttribute('ng-cloak') || b.classList.contains('ng-cloak')) return true;"
                "var s=getComputedStyle(b);"
                "if(s.display==='none' || s.visibility==='hidden') return true;"
                "return b.offsetHeight === 0;"
            ))
        except Exception:
            return False

    def wait_rendered(self, timeout=6.0, retry_reload=True, poll=0.25) -> bool:
        """等页面真正渲染出来；若是白屏未渲染态，最多自动重载重试 1 次。返回最终是否已渲染。"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            if not self._is_unrendered():
                return True
            time.sleep(poll)
        if not retry_reload:
            return not self._is_unrendered()
        try:
            cur = self.driver.current_url
        except Exception:
            cur = ""
        print(f"[INFO] 页面 DOM 就绪但处于未渲染态（如 ng-cloak 未移除/白屏），已自动重载重试 1 次：{cur}", flush=True)
        old_t = None
        try:
            old_t = self.driver.timeouts.page_load
            self.driver.set_page_load_timeout(min(15, old_t or 15))
        except Exception:
            old_t = None
        try:
            self.driver.refresh()
        except TimeoutException:
            try:
                self.driver.execute_script("window.stop();")
            except Exception:
                pass
        except Exception:
            pass
        finally:
            if old_t:
                try:
                    self.driver.set_page_load_timeout(old_t)
                except Exception:
                    pass
        time.sleep(0.3)
        deadline2 = time.time() + timeout
        while time.time() < deadline2:
            if not self._is_unrendered():
                return True
            time.sleep(poll)
        return not self._is_unrendered()

    def wait_ready(self, timeout=None):
        WebDriverWait(self.driver, timeout or self.timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    def _current_url_safe(self, tolerate_load_timeout=True, context=""):
        """读 current_url；点击触发导航后若新页 load 被外链资源拖住，current_url 会撞
        page_load_timeout 抛 TimeoutException（'Timed out receiving message from renderer: 30.000'）。
        默认容忍：打 [WARN] + window.stop() 中止剩余加载后再读一次地址。"""
        try:
            return self.driver.current_url
        except TimeoutException:
            if not tolerate_load_timeout:
                raise
            print(
                f"[WARN] 读取地址时页面 load 超时（外部资源挂起，点击后新页加载未完成）：{context}，已中止剩余加载继续",
                flush=True,
            )
            try:
                self.driver.execute_script("window.stop();")
            except Exception:
                pass
            try:
                return self.driver.current_url
            except Exception:
                return ""

    def url(self, tolerate_load_timeout=True) -> str:
        """安全读当前地址（默认容忍 load 超时并 window.stop()），断言前读地址用它。"""
        return self._current_url_safe(tolerate_load_timeout, "current_url")

    def wait_url(self, part, timeout=6.0, poll=0.2, tolerate_load_timeout=True) -> bool:
        """轮询等地址栏包含 part，返回是否命中；读取地址撞上 load 超时（点击/JS 点击导航到
        外链资源挂起的新页）时默认打 [WARN] + window.stop() 后继续。取代手写
        `while ...: p.driver.current_url`（不捕获 TimeoutException 会直接 FAIL）。"""
        deadline = time.time() + timeout
        while True:
            cur = self._current_url_safe(tolerate_load_timeout, str(part))
            if part in cur:
                return True
            if time.time() >= deadline:
                return False
            time.sleep(poll)

    def js_click(self, el, tolerate_load_timeout=True):
        """对元素执行 JS click（原生 click 被遮挡/hover 换显隐丢点击时兜底）。JS click 触发
        导航后 ChromeDriver 会等新页 load；外链资源挂起时抛 TimeoutException——默认打 [WARN]
        + window.stop() 后继续，交给后续 wait_url/断言判定页面真实状态。"""
        try:
            self.driver.execute_script("arguments[0].click();", el)
        except TimeoutException:
            if not tolerate_load_timeout:
                raise
            print("[WARN] JS click 触发导航后页面 load 超时（外部资源挂起），已中止剩余加载继续", flush=True)
            try:
                self.driver.execute_script("window.stop();")
            except Exception:
                pass

    def quit(self):
        try:
            self.driver.quit()
        except Exception:
            pass

    # ---- 找元素 ----

    def find(self, *candidates, timeout=None, visible=True, scope=None):
        """按候选顺序找元素，谁先出现用谁；全部失败抛 LocatorError。

        - 每个候选分到一段等待时间（总时长 = timeout，默认 self.timeout）
        - visible=True 时只认可见元素
        - scope 传一个元素对象可在它内部找（默认整个页面）
        """
        if not candidates:
            raise ValueError("find() 至少需要一个定位器")
        budget = self.timeout if timeout is None else timeout
        parsed = [_parse_candidate(c) for c in candidates]
        per = max(budget / len(parsed), 0.8)
        deadline = time.time() + budget
        last_err = None

        for (by, value) in parsed:
            if budget <= 0:
                el = _locate_once(self.driver, by, value, visible, scope)
                if el:
                    self.last_candidate = (by, value)
                    return el
                continue
            wait_s = min(per, max(deadline - time.time(), 0))
            try:
                if wait_s > 0:
                    el = WebDriverWait(
                        self.driver, wait_s, poll_frequency=0.2
                    ).until(lambda d, by=by, value=value: _locate_once(d, by, value, visible, scope))
                else:
                    el = _locate_once(self.driver, by, value, visible, scope)
                    if not el:
                        raise TimeoutException("no time left")
                self.last_candidate = (by, value)
                return el
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                continue

        url, title = "", ""
        try:
            url = self.driver.current_url
            title = self.driver.title
        except Exception:
            pass
        raise LocatorError(
            "找不到元素（候选都失败）: "
            f"{[_short(c) for c in candidates]}；"
            f"页面 url={url} title={title}；最后异常={type(last_err).__name__ if last_err else None}"
        )

    def exists(self, *candidates, timeout=0, visible=False):
        """元素在不在（不抛异常）。timeout=0 表示只看眼前一眼。"""
        try:
            self.find(*candidates, timeout=timeout, visible=visible)
            return True
        except Exception:
            return False

    # ---- 动作 ----

    def click(self, *candidates, timeout=None, scroll=True):
        """等元素可点，滚动到中间再点；被遮挡/不可点就重找重试，最后用 JS 点兜底。"""
        el = self.find(*candidates, timeout=timeout)
        last_err = None
        for attempt in range(3):
            try:
                if scroll:
                    self.driver.execute_script(
                        "arguments[0].scrollIntoView({block:'center', inline:'center'});", el
                    )
                    time.sleep(0.15)
                el.click()
                return el
            except (ElementClickInterceptedException, ElementNotInteractableException,
                    StaleElementReferenceException) as exc:
                last_err = exc
                time.sleep(0.3)
                try:
                    el = self.find(*candidates, timeout=timeout)
                except LocatorError:
                    break
        try:
            self.driver.execute_script("arguments[0].click();", el)
            return el
        except Exception:
            raise last_err or LocatorError(f"点击失败: {[_short(c) for c in candidates]}")

    def fill(self, *candidates, text, timeout=None, clear=True, submit=False):
        """往输入框/文本域填内容。clear=True 先清空（clear 清不干净会兜底全选删除）。"""
        value = "" if text is None else str(text)
        el = self.find(*candidates, timeout=timeout)
        try:
            if clear:
                el.clear()
                try:
                    if el.get_attribute("value"):
                        el.send_keys(Keys.CONTROL, "a")
                        el.send_keys(Keys.DELETE)
                except WebDriverException:
                    pass
            el.send_keys(value)
        except (ElementNotInteractableException, StaleElementReferenceException):
            el = self.find(*candidates, timeout=timeout)
            el.click()
            el.clear()
            el.send_keys(value)
        if submit:
            el.send_keys(Keys.ENTER)
        return el

    def select(self, *candidates, label=None, value=None, index=None, timeout=None):
        """原生 <select> 下拉框：按可见文字 / value / 序号选。"""
        el = self.find(*candidates, timeout=timeout)
        s = Select(el)
        if label is not None:
            s.select_by_visible_text(label)
        elif value is not None:
            s.select_by_value(value)
        elif index is not None:
            s.select_by_index(index)
        else:
            raise ValueError("select() 需要 label / value / index 之一")
        return el

    def text(self, *candidates, timeout=None):
        """取元素当前显示的文字（去首尾空白）。"""
        return self.find(*candidates, timeout=timeout).text.strip()

    # ---- iframe ----

    @contextmanager
    def frame(self, *candidates, timeout=None):
        """进入 iframe：with p.frame('id:payFrame'): ... 退出时回到主页面。"""
        el = self.find(*candidates, timeout=timeout, visible=False)
        self.driver.switch_to.frame(el)
        try:
            yield self
        finally:
            try:
                self.driver.switch_to.default_content()
            except Exception:
                pass

    def switch_default(self):
        """回到最外层页面上下文。"""
        self.driver.switch_to.default_content()

    # ---- 浏览器原生弹窗（alert / confirm / prompt）----

    def accept_alert(self, timeout=5):
        """等弹窗出现 -> 点“确定” -> 返回弹窗文字。没出现抛 AssertionError。"""
        try:
            alert = WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
        except TimeoutException:
            raise AssertionError(f"等了 {timeout}s 没有出现浏览器原生弹窗 (alert/confirm)")
        text = alert.text
        alert.accept()
        return text

    def dismiss_alert(self, timeout=5):
        """等弹窗出现 -> 点“取消” -> 返回弹窗文字。"""
        try:
            alert = WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
        except TimeoutException:
            raise AssertionError(f"等了 {timeout}s 没有出现浏览器原生弹窗 (alert/confirm)")
        text = alert.text
        alert.dismiss()
        return text

    # ---- 断言 ----

    def assert_text(self, expected, timeout=None, contains=True):
        """等页面正文里出现 expected（默认包含匹配），超时抛 AssertionError 并给出正文片段。"""
        timeout = self.timeout if timeout is None else timeout
        deadline = time.time() + timeout
        body = ""
        while True:
            try:
                body = self.driver.find_element(By.TAG_NAME, "body").text
            except WebDriverException:
                body = ""
            ok = (expected in body) if contains else (expected == body.strip())
            if ok:
                # v1.3.26：断言成功也打 [ASSERT] PASS，runner 才能核查「至少 1 条断言」并把它收进结果证据
                print(f"[ASSERT] PASS - assert_text 页面出现文字 {expected!r}", flush=True)
                return True
            if time.time() >= deadline:
                snippet = body[:500].replace("\n", " | ")
                raise AssertionError(
                    f"断言失败：等了 {timeout}s 页面里没出现文字 {expected!r}；"
                    f"url={self.driver.current_url}；当前正文开头: {snippet}"
                )
            time.sleep(0.25)

    def assert_url(self, part, timeout=None):
        """等当前地址栏里出现 part。"""
        timeout = self.timeout if timeout is None else timeout
        deadline = time.time() + timeout
        while True:
            url = self.driver.current_url
            if part in url:
                print(f"[ASSERT] PASS - assert_url 地址含 {part!r}（url={url}）", flush=True)
                return True
            if time.time() >= deadline:
                raise AssertionError(f"断言失败：等了 {timeout}s 地址里没出现 {part!r}；当前 url={url}")
            time.sleep(0.25)

    def assert_exists(self, *candidates, timeout=None):
        """等元素出现；没出现抛 LocatorError。"""
        self.find(*candidates, timeout=timeout)
        print(f"[ASSERT] PASS - assert_exists 元素存在 {list(candidates)}", flush=True)
        return True

    # ---- 失败现场 ----

    def dump_failure(self, tag="failure"):
        """保存截图 + 页面 HTML + 当前 url/title 到 artifacts/，打印路径。"""
        d = artifact_dir()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe = "".join(ch if (ch.isalnum() or ch in "-_") else "_" for ch in str(tag))[:40] or "failure"
        info = {"tag": safe, "time": ts, "url": None, "title": None,
                "screenshot": None, "html": None, "alert_text": None}
        try:
            info["url"] = self.driver.current_url
        except Exception:
            pass
        try:
            info["title"] = self.driver.title
        except Exception:
            pass
        # 原生弹窗挡住时会拿不到截图和 DOM，先记录并关掉
        try:
            alert = self.driver.switch_to.alert
            info["alert_text"] = alert.text
            alert.dismiss()
        except Exception:
            pass
        try:
            shot = d / f"{safe}_{ts}.png"
            self.driver.save_screenshot(str(shot))
            info["screenshot"] = str(shot)
        except Exception as exc:  # noqa: BLE001
            info["screenshot_error"] = str(exc)
        try:
            html = d / f"{safe}_{ts}.html"
            html.write_text(self.driver.page_source, encoding="utf-8")
            info["html"] = str(html)
        except Exception as exc:  # noqa: BLE001
            info["html_error"] = str(exc)
        print("[FAILURE-ARTIFACTS]", json.dumps(info, ensure_ascii=False), file=sys.stderr)
        return info


# ---------------------------------------------------------------- 统一入口

def run_script(main, tag=None):
    """生成的脚本统一入口：

        def main(p):
            ...
        if __name__ == "__main__":
            run_script(main, "脚本名")

    成功打印 [RESULT] PASS（退出码 0）；
    失败自动存截图+HTML，打印 [RESULT] FAIL 和堆栈（退出码 1）。
    """
    tag = tag or Path(sys.argv[0]).stem
    page = None
    try:
        page = Page()
        main(page)
        print("[RESULT] PASS")
        return 0
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        if page is not None:
            try:
                page.dump_failure(tag)
            except Exception:
                pass
        print(f"[RESULT] FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
    finally:
        if page is not None:
            page.quit()
