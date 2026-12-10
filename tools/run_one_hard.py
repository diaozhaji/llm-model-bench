#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单题跑 hard 套件某一题（调试/复核用），复用 lm_model_bench 的调用与判分链路。

用法:
  export BENCH_API_KEY=sk-xxx          # 或 --api-key
  python3 tools/run_one_hard.py --id H4 --base-url http://localhost:1234 --model <模型ID>
  python3 tools/run_one_hard.py --id H3 --base-url https://gw/v1 --model <模型ID> --max-tokens 4096

支持: HARD_CODE_TASKS(J*/P*/N*) / HARD_SCRAPE_TASKS(H1/H2/H4) / H3(mock server 真实 HTTP)。
Agent(A*) 与难题(D*) 依赖多轮驱动，未接入——跑全套请用 lm_model_bench.py --suite hard。
输出: 终端打印 JSON，并追加到 .temp/one-run/<id>-<model>-<时间>.json
"""
import argparse
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import hard_tasks as ht          # noqa: E402
import lm_model_bench as L       # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True, help="题目 ID，如 H4")
    ap.add_argument("--base-url", default="http://localhost:1234")
    ap.add_argument("--model", required=True)
    ap.add_argument("--api-key", default=os.environ.get("BENCH_API_KEY", ""))
    ap.add_argument("--timeout", type=int, default=420)
    ap.add_argument("--max-tokens", type=int, default=0, help="0=题库默认")
    ap.add_argument("--no-starved-retry", action="store_true")
    ap.add_argument("--out", default=".temp/one-run")
    args = ap.parse_args()

    tid = args.id.upper()

    # H3 走 mock server 专用驱动
    if tid == "H3":
        item = ht.run_h3(L.api_chat, args, ht.H3_PROMPT)
    else:
        task = None
        for t in ht.HARD_CODE_TASKS + ht.HARD_SCRAPE_TASKS:
            if t["id"] == tid:
                task = t
                break
        if task is None:
            sys.exit("题目 %s 不在单题支持范围（H*/J*/P*/N* / H3）；A*/D* 请跑 --suite hard" % tid)

        mt = args.max_tokens or 4096
        r, err, retried = L.call_with_budget(
            args, [{"role": "user", "content": task["prompt"]}], mt)
        item = {"id": task["id"], "name": task["name"], "ok": False,
                "max_tokens": mt, "starved": L._is_starved(r), "starved_retry": retried}
        if err:
            item["error"] = err
        else:
            r = r or {}
            raw = L.answer_text(r)
            item["content_len"] = len(r.get("text") or "")
            item["reasoning_len"] = len(r.get("reasoning") or "")
            blocks = re.findall(r"```[^\n]*\n(.*?)```", raw, re.S)
            best = None
            for b in blocks:
                passed, total, fails = L.run_lang_tests(
                    task.get("lang", "python"), b.strip(), task["cases"])
                if best is None or passed > best[0]:
                    best = (passed, total, fails)
                if best[0] == best[1]:
                    break
            if best is None:
                best = (0, len(task["cases"]), ["未找到代码块"])
            item.update({"passed": best[0], "total": best[1],
                         "ok": best[0] == best[1], "fails": best[2],
                         "n_code_blocks": len(blocks),
                         "raw": raw[:4000],
                         "code_blocks": [b.strip()[:3000] for b in blocks][:2]})

    print(json.dumps(item, ensure_ascii=False, indent=2))
    os.makedirs(args.out, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    safe = args.model.replace("/", "_")
    path = os.path.join(args.out, "%s-%s-%s.json" % (item["id"], safe, stamp))
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"model": args.model, "base_url": args.base_url, "item": item},
                  f, ensure_ascii=False, indent=2)
    print("\n结果已存: %s" % path)
    return 0 if item.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
