#!/usr/bin/env python3
"""Validate rules/*.yaml: structure, duplicates, CIDR legality."""
import ipaddress
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
paths = [Path(a) for a in sys.argv[1:]] or sorted((root / "rules").glob("*.yaml"))
if not paths:
    print("no rule files found")
    sys.exit(1)

overall_ok = True
for path in paths:
    sections = {}
    current = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#")[0].rstrip()
        if not line.strip():
            continue
        m = re.match(r"^([a-z0-9_]+):\s*(.*)$", line)
        if m and not line.startswith(" "):
            current = m.group(1)
            sections.setdefault(current, [])
            continue
        m = re.match(r"^\s+-\s+\"?([^\"\s]+)\"?\s*$", line)
        if m and current:
            sections[current].append(m.group(1))

    errors = []
    for name in ("domain_set", "domain_suffix_set", "ip_cidr_set",
                 "ip_cidr6_set", "asn_set"):
        items = sections.get(name, [])
        if len(items) != len(set(items)):
            errors.append(f"{name}: duplicate entries")

    suffixes = sections.get("domain_suffix_set", [])
    for s in suffixes:
        for other in suffixes:
            if s != other and s.endswith("." + other):
                errors.append(f"domain_suffix_set: {s} redundant under {other}")
    for d in sections.get("domain_set", []):
        for s in suffixes:
            if d == s or d.endswith("." + s):
                errors.append(f"domain_set: {d} already covered by suffix {s}")

    for cidr in sections.get("ip_cidr_set", []):
        try:
            ipaddress.IPv4Network(cidr)
        except ValueError as e:
            errors.append(f"ip_cidr_set: {cidr} invalid ({e})")
    for cidr in sections.get("ip_cidr6_set", []):
        try:
            ipaddress.IPv6Network(cidr)
        except ValueError as e:
            errors.append(f"ip_cidr6_set: {cidr} invalid ({e})")

    total = sum(len(v) for v in sections.values())
    if errors:
        overall_ok = False
        print(f"INVALID {path.name}:")
        print("\n".join(errors))
    else:
        detail = ", ".join(f"{k}={len(v)}" for k, v in sections.items() if v)
        print(f"OK {path.name}: {total} entries {detail}")

sys.exit(0 if overall_ok else 1)
