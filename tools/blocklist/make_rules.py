#!/usr/bin/env python3
"""hosts file -> WebKit content-blocker rules (and a plain domain list).

usage: make_rules.py HOSTS OUT_RULES_JSON [OUT_DOMAINS_TXT]
Subdomains of a blocked domain are covered by the parent rule, so they are dropped.
Fails (exit 1) if fewer than 10,000 domains survive: a nearly empty list must never
ship as "protection".
"""
import json, re, sys

MAX_RULES = 120_000          # WebKit refuses more than 150,000
src, out = sys.argv[1], sys.argv[2]
doms = set()
for line in open(src, encoding="utf-8", errors="ignore"):
    line = line.split("#", 1)[0].strip()
    m = re.match(r"^(?:0\.0\.0\.0|127\.0\.0\.1)\s+([a-z0-9._-]+)$", line)
    if not m:
        continue
    d = m.group(1).strip(".")
    if d in ("localhost", "local", "broadcasthost", "0.0.0.0") or "." not in d:
        continue
    doms.add(d)
keep = set()
for d in sorted(doms, key=lambda x: x.count(".")):
    parts = d.split(".")
    if any(".".join(parts[i:]) in keep for i in range(1, len(parts) - 1)):
        continue
    keep.add(d)
keep = sorted(keep)[:MAX_RULES]
if len(keep) < 10_000:
    sys.exit(f"only {len(keep)} domains: refusing to write a near-empty blocklist")
rules = [{"trigger": {"url-filter": r"^https?://([^/]*\.)?" + re.escape(d) + r"[:/]"},
          "action": {"type": "block"}} for d in keep]
json.dump(rules, open(out, "w"), separators=(",", ":"))
if len(sys.argv) > 3:
    open(sys.argv[3], "w").write("\n".join(keep) + "\n")
print(f"{len(keep)} domains -> {out}")
