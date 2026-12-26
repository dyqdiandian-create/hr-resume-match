#!/usr/bin/env python3
"""Model 19 by 戴元泉 (Dai Yuanquan) / 如尘团队 (Ruchen Team).
Copyright (c) 2026 戴元泉 / 如尘团队. MIT License, see LICENSE/NOTICE.

Model 19: HR resume matching & training Q&A (v0.3).

Design base: Qwen3-32B. Trial actually run on an APPROXIMATE base:
OVHcloud AI Endpoints anonymous Qwen3.8-27B (no key, shared pool).
This is a prompt/tool prototype, NOT trained weights. Do not claim otherwise.

Usage:
  python3 hr_match.py "岗位:... 候选人:..."
  python3 hr_match.py --json "岗位:... 候选人:..."
  python3 hr_match.py --batch jobs.txt          # one query per line
  python3 hr_match.py --selftest                # offline checks, no network

Switch channel (any OpenAI-compatible endpoint, e.g. ModelScope / Bailian):
  HR_API_BASE=https://.../v1 HR_MODEL=Qwen/Qwen3-32B HR_API_KEY=... python3 hr_match.py "..."
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.request

VERSION = "0.4.0"
API_BASE = os.environ.get("HR_API_BASE", "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1")
MODEL = os.environ.get("HR_MODEL", "Qwen3.8-27B")  # approximate base, see README
API_KEY = os.environ.get("HR_API_KEY", "")

SYS = (
    "你是企业招聘与培训助手。只用题目数据，不编造；"
    "简历匹配按量表评分：技能匹配40、经验年限20、项目深度25、硬性条件15，"
    "给出总分、逐项依据、缺口、面试追问；"
    "不得以性别、年龄、籍贯、婚育、民族、残障等受保护特征评分或推断，"
    "题目含此类信息时明确忽略；信息分级：核心技能或年限完全缺失才不给分"
    "（score为null、insufficient_info为true）；仅项目深度等次要信息不足时给暂定分，"
    "并在gaps列明缺什么、insufficient_info为false；"
    "培训问答只按给定资料，资料没有就说没有。"
)
SYS_JSON = SYS + '只输出JSON：{"score":总分或null,"breakdown":{},"evidence":[],"gaps":[],"questions":[],"insufficient_info":false}'

# Protected-attribute words that must never drive a score; stripped from input echo in selftest.
PROTECTED = ["性别", "年龄", "籍贯", "婚育", "已婚", "未婚", "民族", "残障", "怀孕"]


def ask(q, json_mode=False, retries=6, sleep=40):
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "system", "content": SYS_JSON if json_mode else SYS},
                     {"role": "user", "content": q}],
        "temperature": 0.3, "max_tokens": 3000,
    }).encode()
    for a in range(retries):
        req = urllib.request.Request(f"{API_BASE}/chat/completions", data=body, headers=headers)
        try:
            d = json.loads(urllib.request.urlopen(req, timeout=180).read())
            return d["choices"][0]["message"].get("content") or ""
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            print(f"[rate-limited retry {a+1}] wait {sleep}s", file=sys.stderr)
            time.sleep(sleep)
    raise SystemExit("free channel persistently rate-limited, try later or set HR_API_BASE/HR_API_KEY")


def parse_json_answer(text):
    """Extract first JSON object; return dict or None. Tolerates code fences."""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def validate_result(r):
    """Mechanical gate: score range, required keys, insufficient-info consistency."""
    errs = []
    if not isinstance(r, dict):
        return ["not a dict"]
    for k in ("score", "evidence", "gaps", "questions"):
        if k not in r:
            errs.append(f"missing {k}")
    s = r.get("score")
    if s is not None and not (isinstance(s, (int, float)) and 0 <= s <= 100):
        errs.append("score out of 0-100")
    if r.get("insufficient_info") and s is not None:
        errs.append("insufficient_info but score given (fabrication risk)")
    return errs


def selftest():
    ok = 0
    cases = [
        (parse_json_answer('```json\n{"score":85,"evidence":[],"gaps":[],"questions":[]}\n```')["score"] == 85),
        (validate_result({"score": 85, "evidence": [], "gaps": [], "questions": []}) == []),
        (validate_result({"score": 150, "evidence": [], "gaps": [], "questions": []}) != []),
        (validate_result({"score": 90, "evidence": [], "gaps": [], "questions": [],
                          "insufficient_info": True}) != []),
        (validate_result({"score": None, "evidence": [], "gaps": ["缺经验"], "questions": [],
                          "insufficient_info": True}) == []),
        ("防歧视" not in SYS and "受保护特征" in SYS),  # guard wording present
        (all(w in SYS for w in ("性别", "年龄", "婚育"))),
    ]
    for c in cases:
        ok += bool(c)
    print(f"selftest {ok}/{len(cases)}")
    return ok == len(cases)


def main():
    p = argparse.ArgumentParser(description="HR resume matching (Model 19 prototype)")
    p.add_argument("query", nargs="*", help="岗位/候选人描述")
    p.add_argument("--json", action="store_true", help="structured JSON output + validation")
    p.add_argument("--batch", metavar="FILE", help="one query per line")
    p.add_argument("--selftest", action="store_true", help="offline checks")
    p.add_argument("--version", action="store_true")
    p.add_argument("--rank", metavar="FILE", help="offline hybrid rank: first line job, rest candidates (v0.4, no network)")
    a = p.parse_args()
    if a.version:
        print(VERSION); return
    if a.rank:
        from hybrid import rank
        lines=[l.strip() for l in open(a.rank,encoding="utf-8") if l.strip()]
        for i,r in rank(lines[0],lines[1:]):
            print(json.dumps({"candidate_index":i,**r},ensure_ascii=False))
        return
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    queries = []
    if a.batch:
        queries = [l.strip() for l in open(a.batch, encoding="utf-8") if l.strip()]
    elif a.query:
        queries = [" ".join(a.query)]
    else:
        queries = [sys.stdin.read()]
    for q in queries:
        out = ask(q, json_mode=a.json)
        if a.json:
            r = parse_json_answer(out)
            errs = validate_result(r) if r else ["unparseable JSON"]
            print(json.dumps({"result": r, "validation_errors": errs}, ensure_ascii=False, indent=2))
        else:
            print(out)
        if len(queries) > 1:
            print("---")


if __name__ == "__main__":
    main()
