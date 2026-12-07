# -*- coding: utf-8 -*-
"""BTCU agent 客户端 · 把认知网关的 tier 翻译成"该怎么用这条结论"。

零依赖, 只走 HTTP, 所以 agent 侧不需要 import 内核。

用法：
  python btcu.py ask "终检发现外观划痕，是否隔离？" --tenant factory-a --pack manufacturing-v1
  python btcu.py suspensions
  python btcu.py resolve <悬置编号> "隔离本批并加严首件检验" --resolver 质检主管
  python btcu.py metrics

  加 --json 输出原始 JSON, 便于其他程序消费。

tier 处置口径（与 README 第五节的人设一致）:
  exact / near / arbitrated -> 直接采用 answer, 不要再自己推理
  conflict                  -> 不要猜, 把 answer 与 suspension_id 交给人
  miss                      -> answer 是模型新生成的结论, 正常使用
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request

BASE = os.environ.get("BTCU_BASE", "http://127.0.0.1:8787").rstrip("/")
TOKEN = os.environ.get("BTCU_TOKEN", "")

HIT_TIERS = ("exact", "near", "arbitrated")


def _req(path: str, body=None, method: str | None = None):
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 method=method or ("GET" if body is None else "POST"))
    req.add_header("Content-Type", "application/json; charset=utf-8")
    if TOKEN:
        req.add_header("x-btcu-token", TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=900) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "ignore")[:400]
        raise SystemExit(f"网关 {exc.code}: {detail}")
    except urllib.error.URLError as exc:
        raise SystemExit(f"连不上网关 {BASE}: {exc.reason}。先启动 start.ps1。")


def _act(tier: str) -> str:
    if tier in HIT_TIERS:
        return "直接采用，勿再自行推理（本次未消耗上游 token）"
    if tier == "conflict":
        return "存在互斥既往决策，不要猜：把结论与待决编号交责任人裁定"
    if tier == "miss":
        return "未命中，本次为上游模型新生成的结论，可直接使用（已写回状态库）"
    return "未知 tier，按普通模型输出处理"


def cmd_ask(args) -> None:
    r = _req("/btcu/ask", {"query": args.query, "tenant": args.tenant,
                           "pack": args.pack, "model": args.model})
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    print(f"tier        {r['tier']}")
    print(f"处置        {_act(r['tier'])}")
    print(f"状态        #{r['state_index']}  距离 {r['distance']}  置信度 {r['confidence']}")
    print(f"维度包      {r['pack']}   租户 {r['tenant']}")
    print(f"token       本次 {r['tokens_used']} / 省下 {r['tokens_saved']}")
    if r.get("suspension_id"):
        print(f"待决编号    {r['suspension_id']}")
    print("---- answer ----")
    print(r["answer"])


def cmd_suspensions(args) -> None:
    r = _req("/btcu/suspensions")
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    print(f"待裁定 {r['counts'].get('open', 0)} 条，累计 {r['counts']}")
    for it in r["open"]:
        print(f"\n[{it['id']}] state #{it['state_index']} · {it.get('pack')} · {it.get('tenant')}")
        print(f"  原始请求: {it.get('text')}")
        for c in it.get("candidates") or []:
            print(f"  - ({c.get('authority')}) {c.get('decision')}")


def cmd_resolve(args) -> None:
    r = _req(f"/btcu/suspensions/{args.id}/resolve",
             {"decision": args.decision, "resolver": args.resolver, "note": args.note})
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    print(f"已写入裁定，审计哈希 {r['record_hash']}")
    print("该状态后续请求将返回 tier=arbitrated，且不再调用模型。")


def cmd_metrics(args) -> None:
    print(json.dumps(_req("/metrics"), ensure_ascii=False, indent=2))


def main() -> None:
    global BASE, TOKEN
    ap = argparse.ArgumentParser(description="BTCU agent 客户端")
    ap.add_argument("--base", default=BASE, help="网关地址")
    ap.add_argument("--token", default=TOKEN, help="网关口令")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("ask", help="把问题交给认知层")
    a.add_argument("query")
    a.add_argument("--tenant", default="default")
    a.add_argument("--pack", default="generic-v0",
                   choices=["generic-v0", "manufacturing-v1"])
    a.add_argument("--model", default=None, help="覆盖上游模型名")
    a.add_argument("--json", action="store_true")
    a.set_defaults(fn=cmd_ask)

    s = sub.add_parser("suspensions", help="列出待裁定项")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_suspensions)

    v = sub.add_parser("resolve", help="人工裁定回写")
    v.add_argument("id")
    v.add_argument("decision")
    v.add_argument("--resolver", default="human")
    v.add_argument("--note", default=None)
    v.add_argument("--json", action="store_true")
    v.set_defaults(fn=cmd_resolve)

    m = sub.add_parser("metrics", help="看指标")
    m.set_defaults(fn=cmd_metrics)

    args = ap.parse_args()
    BASE, TOKEN = args.base.rstrip("/"), args.token
    args.fn(args)


if __name__ == "__main__":
    main()
