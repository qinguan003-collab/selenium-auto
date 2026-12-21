"""让用户在带固定 profile 的 Chrome 里手动登录/完成验证，然后关闭窗口保存登录态。

用法（在项目工作区里运行）：
    python "C:\\Users\\JieZhao\\.workbuddy\\skills\\selenium-auto\\scripts\\login_session.py" <url> [--wait 240]

说明：浏览器是“有界面”弹出的。你在窗口里完成登录（扫码/短信/密码都行），
     然后直接关闭浏览器窗口；脚本检测到窗口关闭就退出，登录态已写进 profile。
     超时（默认 240 秒）会自动关掉浏览器。
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helper"))

from selenium_helper import Page, start_browser  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--wait", type=int, default=240, help="最长等待秒数（默认 240）")
    args = ap.parse_args()

    driver = start_browser()
    try:
        driver.get(args.url)
        print(f"已打开浏览器: {args.url}", flush=True)
        print("请在浏览器窗口里完成登录/验证，完成后直接关闭这个窗口。", flush=True)
        deadline = time.time() + args.wait
        closed = False
        while time.time() < deadline:
            try:
                _ = driver.current_url
            except Exception:
                closed = True
                break
            time.sleep(1)
        if closed:
            print("[login_session] 窗口已关闭，登录态已保存。", flush=True)
        else:
            print(f"[login_session] 等了 {args.wait}s 还没关窗口，自动关闭。", flush=True)
            try:
                print("关闭前页面:", driver.current_url)
            except Exception:
                pass
    finally:
        try:
            driver.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()
