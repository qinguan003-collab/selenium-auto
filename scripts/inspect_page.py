"""探查真实网页：列出页面上所有可交互元素（含 iframe），并截图。

第一次就把元素档案抓全并存成 JSON；后续写脚本 / 修脚本只读档案，不再重复进页面。

用法:
    python inspect_page.py <url> [--wait 1.5] [--max-elements 400] [--json out.json]
    python inspect_page.py <url> --json 同一份.json --merge    # 交互后第二次抓，合并进档案

可选:
    --visible-only      只抓可见元素（默认连隐藏元素一起抓，并标 visible）
    --frame-depth N     iframe 最多钻几层（默认 3）
    --headless          无界面运行

输出: JSON（stdout，同时打印截图路径）。
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helper"))

from selenium.webdriver.common.by import By  # noqa: E402

from selenium_helper import Page, artifact_dir  # noqa: E402

JS_ELEMENTS = r"""
const includeHidden = arguments[0] === true;
const selectors = 'input, textarea, select, button, a[href], [role="button"], [role="link"], ' +
  '[role="textbox"], [role="checkbox"], [role="radio"], [role="combobox"], [role="tab"], ' +
  '[role="menuitem"], [role="switch"], [contenteditable="true"], [onclick], summary';
const out = [];
for (const el of document.querySelectorAll(selectors)) {
  const r = el.getBoundingClientRect();
  const st = window.getComputedStyle(el);
  const visible = r.width > 1 && r.height > 1 &&
    st.visibility !== 'hidden' && st.display !== 'none' && parseFloat(st.opacity) !== 0;
  if (!includeHidden && !visible) continue;
  const item = { tag: el.tagName.toLowerCase(), visible: visible };
  if (el.type) item.type = el.type;
  if (el.id) item.id = el.id;
  if (el.name) item.name = el.name;
  const role = el.getAttribute('role');
  if (role) item.role = role;
  const ph = el.getAttribute('placeholder');
  if (ph) item.placeholder = ph;
  const al = el.getAttribute('aria-label');
  if (al) item.aria_label = al;
  const ti = el.getAttribute('title');
  if (ti) item.title = ti;
  const tid = el.getAttribute('data-testid');
  if (tid) item.data_testid = tid;
  if (el.tagName === 'A' && el.getAttribute('href')) item.href = el.getAttribute('href').slice(0, 120);
  if (typeof el.className === 'string' && el.className.trim()) {
    item.class = el.className.trim().split(/\s+/).slice(0, 4).join(' ').slice(0, 80);
  }
  if (el.labels && el.labels.length) {
    item.label = Array.from(el.labels)
      .map(l => (l.innerText || l.textContent || '').trim()).filter(Boolean).join(' ').slice(0, 60);
  }
  const isBtnInput = el.tagName === 'INPUT' && ['submit', 'button', 'reset'].includes(el.type);
  if (isBtnInput) {
    if (el.value) item.text = el.value.slice(0, 60);
  } else if (el.tagName === 'SELECT') {
    item.options = Array.from(el.options).slice(0, 12)
      .map(o => ({ value: o.value, text: (o.text || '').trim().slice(0, 40) }));
    item.selected = el.value;
  } else {
    let txt = (el.innerText || '').trim().replace(/\s+/g, ' ');
    if (!txt && !visible) txt = (el.textContent || '').trim().replace(/\s+/g, ' ');
    if (el.tagName === 'INPUT' && (el.type === 'password' || el.type === 'hidden')) txt = '';
    if (txt) item.text = txt.slice(0, 60);
  }
  if (el.disabled) item.disabled = true;
  item.rect = [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)];
  let hint = '';
  if (item.id) hint = 'id:' + item.id;
  else if (item.name) hint = 'name:' + item.name;
  else if (item.data_testid) hint = 'css:[data-testid="' + item.data_testid + '"]';
  else if (item.class) hint = 'css:.' + item.class.split(' ')[0];
  else if (item.aria_label) hint = 'aria:' + item.aria_label;
  else if (item.placeholder) hint = 'placeholder:' + item.placeholder;
  else if (item.label) hint = 'label:' + item.label;
  else if (item.text && (el.tagName === 'BUTTON' || el.tagName === 'A' || el.type === 'submit')) {
    hint = 'text:' + item.text;
  } else hint = 'css:' + el.tagName.toLowerCase();
  item.hint = hint;
  out.push(item);
}
return out;
"""

JS_IFRAMES = r"""
return Array.from(document.querySelectorAll('iframe, frame')).map((f, i) => {
  const r = f.getBoundingClientRect();
  return {
    index: i,
    id: f.id || '',
    name: f.name || '',
    title: f.title || '',
    src: (f.getAttribute('src') || '').slice(0, 120),
    visible: r.width > 1 && r.height > 1
  };
});
"""


def _frame_hint(info: dict) -> str:
    if info.get("id"):
        return f"id:{info['id']}"
    if info.get("name"):
        return f"name:{info['name']}"
    if info.get("title"):
        return f"css:iframe[title=\"{info['title']}\"]"
    return f"xpath:(//iframe)[{info['index'] + 1}]"


def _frame_label(path: list[str]) -> str:
    return " > ".join(path) if path else "主页面"


def collect(page: Page, frame_path: list[str], depth: int, max_depth: int,
            budget: dict, frames_out: list, include_hidden: bool):
    """收集当前 frame 的元素；再深入 iframe（最多 max_depth 层）。"""
    try:
        elements = page.driver.execute_script(JS_ELEMENTS, include_hidden) or []
    except Exception as exc:  # noqa: BLE001
        elements = []
        print(f"[warn] 收集 {_frame_label(frame_path)} 元素失败: {exc}", file=sys.stderr)

    if frame_path:
        frames_out.append({
            "frame": _frame_label(frame_path),
            "frame_hint": frame_path[-1],
            "elements": [],
        })
        cur = frames_out[-1]
    else:
        cur = {"frame": "主页面", "frame_hint": None, "elements": []}
        frames_out.insert(0, cur)

    for el in elements:
        if budget["left"] <= 0:
            break
        cur["elements"].append(el)
        budget["left"] -= 1

    if depth >= max_depth:
        return

    try:
        iframes = page.driver.execute_script(JS_IFRAMES) or []
    except Exception:
        iframes = []
    for info in iframes[:6]:
        if budget["left"] <= 0:
            break
        hint = _frame_hint(info)
        try:
            nodes = page.driver.find_elements(By.CSS_SELECTOR, "iframe, frame")
            if info["index"] >= len(nodes):
                continue
            page.driver.switch_to.frame(nodes[info["index"]])
            try:
                collect(page, frame_path + [hint], depth + 1, max_depth,
                        budget, frames_out, include_hidden)
            finally:
                page.driver.switch_to.parent_frame()
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] 进入 iframe {hint} 失败: {exc}", file=sys.stderr)
            try:
                page.driver.switch_to.default_content()
            except Exception:
                pass


def _fingerprint(el: dict) -> str:
    """元素的稳定指纹，用于 --merge 去重。"""
    parts = [el.get("tag", "")]
    for key in ("id", "name", "type", "data_testid"):
        if el.get(key):
            parts.append(f"{key}={el[key]}")
    for key, short in (("text", "text"), ("placeholder", "ph")):
        if el.get(key):
            parts.append(f"{short}={el[key][:30]}")
    return "|".join(parts)


def merge_result(old: dict, new: dict) -> dict:
    """把第二次抓到的元素合并进档案；指纹相同的不重复入。"""
    by_frame = {f["frame"]: f for f in old.get("frames", [])}
    added = 0
    for nf in new.get("frames", []):
        target = by_frame.get(nf["frame"])
        if target is None:
            old.setdefault("frames", []).append(nf)
            added += len(nf["elements"])
            continue
        seen = {_fingerprint(e) for e in target["elements"]}
        for e in nf["elements"]:
            fp = _fingerprint(e)
            if fp not in seen:
                target["elements"].append(e)
                seen.add(fp)
                added += 1
    old["element_count"] = sum(len(f["elements"]) for f in old.get("frames", []))
    old["merge_count"] = old.get("merge_count", 0) + 1
    old["last_new_elements"] = added
    if new.get("screenshot"):
        old["screenshot"] = new["screenshot"]
    return old


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--wait", type=float, default=1.5, help="load 完再等几秒让 JS 渲染")
    ap.add_argument("--max-elements", type=int, default=400)
    ap.add_argument("--visible-only", action="store_true",
                    help="只抓可见元素；默认连隐藏元素一起抓并标 visible")
    ap.add_argument("--frame-depth", type=int, default=3, help="iframe 最多钻几层（默认 3）")
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--json", default=None, help="把结果写入档案文件")
    ap.add_argument("--merge", action="store_true",
                    help="配合 --json：档案已存在则合并新元素，而不是覆盖")
    args = ap.parse_args()

    json_path = Path(args.json) if args.json else None
    old = None
    if args.merge and json_path and json_path.exists():
        try:
            old = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] 读已有档案失败，改为覆盖: {exc}", file=sys.stderr)

    page = Page(headless=args.headless)
    try:
        page.open(args.url, settle=args.wait)
        frames_out: list = []
        budget = {"left": max(1, args.max_elements)}
        collect(page, [], 0, max(1, args.frame_depth), budget,
                frames_out, not args.visible_only)

        d = artifact_dir()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        shot_path = d / f"inspect_{ts}.png"
        screenshot = None
        try:
            page.driver.save_screenshot(str(shot_path))
            screenshot = str(shot_path)
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] 截图失败: {exc}", file=sys.stderr)

        total = sum(len(f["elements"]) for f in frames_out)
        result = {
            "url": page.driver.current_url,
            "title": page.driver.title,
            "screenshot": screenshot,
            "truncated": budget["left"] <= 0,
            "element_count": total,
            "frames": frames_out,
            "capture_mode": "visible-only" if args.visible_only else "all (含隐藏元素)",
            "note": (
                "每个元素带 hint（建议定位器，按稳定度排好，可直接用）和 visible 标记；"
                "rect=[x,y,w,h]；定位器写法: id:xxx / name:xxx / css:xxx / xpath:xxx / "
                "label:xxx / text:xxx(按钮或链接文字)。iframe 内元素需用 "
                "with p.frame(frame_hint): 包起来操作。档案后续复用，别重复探查。"
            ),
        }
        if old is not None:
            result = merge_result(old, result)
        text = json.dumps(result, ensure_ascii=False, indent=1)
        print(text)
        if json_path:
            json_path.parent.mkdir(parents=True, exist_ok=True)
            json_path.write_text(text, encoding="utf-8")
    finally:
        page.quit()


if __name__ == "__main__":
    main()
