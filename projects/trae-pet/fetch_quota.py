# -*- coding: utf-8 -*-
"""读取 TRAE 控制台额度。

首次运行加 --login：弹出 Edge 窗口，手动登录 www.trae.cn（验证码登录一次即可）。
之后每次运行都用同一个 edge-profile 里的登录态，无头模式静默取数。
"""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(HERE, "edge-profile")
RAW = os.path.join(HERE, "raw_usage.json")
OUT = os.path.join(HERE, "quota.json")
HOME = "https://www.trae.cn/dashboard"

APIS = {
    "web_user_ent_usage": "/trae/api/v1/pay/web_user_ent_usage",
    "ide_user_ent_usage": "/trae/api/v1/pay/ide_user_ent_usage",
    "user_current_entitlement_list": "/trae/api/v1/pay/user_current_entitlement_list",
    "cn_credits_billing_status": "/trae/api/v2/pay/cn_credits_billing_status",
}

BODY = {"req_source": "web", "require_usage": True, "full_data": True}

JS_FETCH = """
async ([path, body]) => {
  const r = await fetch(path, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    credentials: 'include',
    body: JSON.stringify(body)
  });
  return {status: r.status, text: await r.text()};
}
"""


def call(page, path):
    """页面跳转时会销毁 JS 上下文，这里重试几次。"""
    last = None
    for _ in range(3):
        try:
            return page.evaluate(JS_FETCH, [path, BODY])
        except Exception as e:
            last = e
            page.wait_for_timeout(1500)
    raise last


def main():
    login = "--login" in sys.argv

    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE,
            channel="msedge",
            headless=not login,
            viewport={"width": 1280, "height": 900},
            args=["--no-first-run", "--no-default-browser-check"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(HOME, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(2000)

        if login:
            print("请在弹出的 Edge 窗口里登录 TRAE（手机号 + 验证码），登录后会自动继续……")
            deadline = time.time() + 600
            while time.time() < deadline:
                try:
                    if call(page, APIS["web_user_ent_usage"])["status"] == 200:
                        print("登录成功。")
                        break
                except Exception:
                    pass
                time.sleep(3)
            else:
                print("等待登录超时（10 分钟）。请重新运行 --login。")
                ctx.close()
                return 2

        raw = {}
        for name, path in APIS.items():
            r = call(page, path)
            try:
                raw[name] = {"status": r["status"], "json": json.loads(r["text"])}
            except ValueError:
                raw[name] = {"status": r["status"], "text": r["text"][:2000]}
            print("%-32s HTTP %s" % (name, r["status"]))

        with open(RAW, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=2)

        ctx.close()

    if raw.get("web_user_ent_usage", {}).get("status") != 200:
        print("未登录或登录态已失效，请运行: python fetch_quota.py --login")
        return 1

    print("已写入 " + RAW)
    return 0


if __name__ == "__main__":
    sys.exit(main())
