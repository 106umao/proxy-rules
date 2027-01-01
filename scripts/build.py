#!/usr/bin/env python3
"""Compile src/*.txt human-readable rules into Clash/Mihomo (.list) and Sing-box (.json) rule-sets.

Usage:
    python3 scripts/build.py [--check]
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
CLASH_DIR = ROOT / "clash"
SINGBOX_DIR = ROOT / "sing-box"

# Safety guard: refuse to publish RFC1918 internal CIDRs, proxy URIs, UUIDs, or tokens
FORBIDDEN_PATTERNS = [
    re.compile(r"BEGIN [A-Z0-9 ]*PRIVATE KEY"),
    re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.IGNORECASE),
    re.compile(r"(vless|ss|vmess|trojan|hysteria2?)://", re.IGNORECASE),
    re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,})"),
    re.compile(r"\b(10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)\b"),
]

VALID_TYPES = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "IP-CIDR", "IP-CIDR6"}


def check_privacy(path: Path, raw_text: str) -> None:
    for lineno, line in enumerate(raw_text.splitlines(), 1):
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(line):
                raise ValueError(
                    f"Privacy/secret violation in {path.relative_to(ROOT)}:{lineno} "
                    f"(matched {pat.pattern!r}). Remove private IPs/corp domains/secrets!"
                )


def parse_src(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    check_privacy(path, text)

    entries: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if "," in line:
            parts = [p.strip() for p in line.split(",")]
            rtype, value = parts[0].upper(), parts[1]
            if rtype not in VALID_TYPES:
                raise ValueError(
                    f"Unsupported rule type {rtype!r} at {path.relative_to(ROOT)}:{lineno} "
                    f"(allowed: {sorted(VALID_TYPES)})"
                )
        else:
            # Bare domain defaults to DOMAIN-SUFFIX; bare CIDR auto-detected
            try:
                net = ipaddress.ip_network(line, strict=False)
                rtype = "IP-CIDR6" if net.version == 6 else "IP-CIDR"
                value = str(net)
            except ValueError:
                rtype = "DOMAIN-SUFFIX"
                value = line.lstrip(".")

        if rtype in ("IP-CIDR", "IP-CIDR6"):
            net = ipaddress.ip_network(value, strict=False)
            if (rtype == "IP-CIDR" and net.version != 4) or (rtype == "IP-CIDR6" and net.version != 6):
                raise ValueError(f"IP version mismatch for {rtype},{value} at {path.relative_to(ROOT)}:{lineno}")
            value = str(net)
        else:
            value = value.lower()
            if not value or " " in value:
                raise ValueError(f"Invalid value {value!r} at {path.relative_to(ROOT)}:{lineno}")

        key = (rtype, value)
        if key not in seen:
            seen.add(key)
            entries.append(key)
    return entries


def build_clash(name: str, entries: list[tuple[str, str]]) -> str:
    header = [
        f"# Auto-generated from src/{name}.txt by scripts/build.py — DO NOT EDIT DIRECTLY",
    ]
    lines = list(header)
    for rtype, val in entries:
        if rtype in ("IP-CIDR", "IP-CIDR6"):
            lines.append(f"{rtype},{val},no-resolve")
        else:
            lines.append(f"{rtype},{val}")
    return "\n".join(lines) + "\n"


def build_singbox(entries: list[tuple[str, str]]) -> str:
    rule_obj: dict[str, list[str]] = {}
    mapping = {
        "DOMAIN": "domain",
        "DOMAIN-SUFFIX": "domain_suffix",
        "DOMAIN-KEYWORD": "domain_keyword",
        "IP-CIDR": "ip_cidr",
        "IP-CIDR6": "ip_cidr",
    }
    for rtype, val in entries:
        key = mapping[rtype]
        rule_obj.setdefault(key, []).append(val)

    # Sing-box rule_set source v2 (compatible with sing-box 1.10 - 1.14+)
    payload = {
        "version": 2,
        "rules": [rule_obj] if rule_obj else [],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail if generated outputs are out of date")
    args = parser.parse_args()

    CLASH_DIR.mkdir(parents=True, exist_ok=True)
    SINGBOX_DIR.mkdir(parents=True, exist_ok=True)

    src_files = sorted(SRC_DIR.glob("*.txt"))
    if not src_files:
        print("No src/*.txt files found", file=sys.stderr)
        return 1

    stale: list[str] = []
    for src in src_files:
        name = src.stem
        entries = parse_src(src)
        clash_out = CLASH_DIR / f"{name}.list"
        sbox_out = SINGBOX_DIR / f"{name}.json"

        clash_content = build_clash(name, entries)
        sbox_content = build_singbox(entries)

        if args.check:
            for out_path, expected in ((clash_out, clash_content), (sbox_out, sbox_content)):
                if not out_path.exists() or out_path.read_text(encoding="utf-8") != expected:
                    stale.append(str(out_path.relative_to(ROOT)))
        else:
            clash_out.write_text(clash_content, encoding="utf-8")
            sbox_out.write_text(sbox_content, encoding="utf-8")
            print(f"Built {name}: {len(entries)} rules -> clash/{name}.list & sing-box/{name}.json")

    if args.check:
        if stale:
            print("Stale generated files (run `python3 scripts/build.py`):", stale, file=sys.stderr)
            return 1
        print(f"All {len(src_files)} rule-sets passed privacy & sync check!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
