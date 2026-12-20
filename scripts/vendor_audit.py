#!/usr/bin/env python3
"""Deterministic, offline, keyless vendor sanity & duplicate-bid auditor (stdlib only).

Checks vendor submission batches for:
  1. Duplicate / cover-bidding signals (shared phone digits, email, domain, address, or bank/IBAN).
  2. Free-email smell for B2B vendors (gmail.com, yahoo.com, hotmail.com, etc.).
  3. Structural format checks for Indonesian NPWP (15/16 digits) and IBAN (ISO 13616 Mod-97).
  4. Optional offline fuzzy watchlist/sanctions screening (Levenshtein distance threshold).

Exit codes:
  0 = audit completed with no high-severity (red) flags
  1 = audit completed with one or more red flags (review/escalate)
  2 = invalid CLI usage / unreadable input file
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

FREE_EMAIL_DOMAINS = {
    "gmail.com",
    "googlemail.com",
    "yahoo.com",
    "yahoo.co.id",
    "hotmail.com",
    "outlook.com",
    "live.com",
    "icloud.com",
    "mail.com",
    "ymail.com",
}


def normalize_text(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def normalize_digits(value: str) -> str:
    return re.sub(r"\D", "", value)


def check_npwp_format(npwp: str) -> bool:
    digits = normalize_digits(npwp)
    return len(digits) in (15, 16)


def check_iban_mod97(iban: str) -> bool:
    cleaned = re.sub(r"\s+", "", iban).upper()
    if len(cleaned) < 15 or len(cleaned) > 34 or not re.match(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]+$", cleaned):
        return False
    rearranged = cleaned[4:] + cleaned[:4]
    numeric = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged)
    return int(numeric) % 97 == 1


def levenshtein_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            cur.append(min(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = cur
    return prev[-1]


def audit_vendors(
    vendors: list[dict],
    mode: str = "B2B",
    watchlist: list[str] | None = None,
    fuzzy_threshold: int = 3,
) -> dict:
    flags: list[dict] = []
    seen_phone: dict[str, list[str]] = defaultdict(list)
    seen_email: dict[str, list[str]] = defaultdict(list)
    seen_domain: dict[str, list[str]] = defaultdict(list)
    seen_address: dict[str, list[str]] = defaultdict(list)
    seen_bank: dict[str, list[str]] = defaultdict(list)

    norm_watch = [(w, normalize_text(w)) for w in (watchlist or []) if normalize_text(w)]

    for v in vendors:
        name = str(v.get("name", "")).strip() or "UNKNOWN"
        phone = normalize_digits(str(v.get("phone", "")))
        email = str(v.get("email", "")).strip().lower()
        address = normalize_text(str(v.get("address", "")))
        bank = normalize_text(str(v.get("bank_account", "")))
        iban = str(v.get("iban", "")).strip()
        npwp = str(v.get("npwp", "")).strip()

        if phone:
            seen_phone[phone].append(name)
        if email and "@" in email:
            seen_email[email].append(name)
            domain = email.split("@", 1)[1]
            if domain in FREE_EMAIL_DOMAINS:
                if mode == "B2B":
                    flags.append(
                        {
                            "severity": "amber",
                            "vendor": name,
                            "check": "free_email_b2b",
                            "detail": f"B2B vendor uses free email domain '{domain}'",
                        }
                    )
            else:
                seen_domain[domain].append(name)
        if address:
            seen_address[address].append(name)
        if bank:
            seen_bank[bank].append(name)

        if npwp and not check_npwp_format(npwp):
            flags.append(
                {
                    "severity": "amber",
                    "vendor": name,
                    "check": "npwp_format",
                    "detail": f"NPWP '{npwp}' does not have 15 or 16 digits",
                }
            )
        if iban:
            if not check_iban_mod97(iban):
                flags.append(
                    {
                        "severity": "red",
                        "vendor": name,
                        "check": "iban_checksum",
                        "detail": f"IBAN '{iban}' failed ISO 13616 Mod-97 checksum",
                    }
                )
            seen_bank[normalize_text(iban)].append(name)

        if norm_watch:
            norm_name = normalize_text(name)
            for raw_entry, norm_entry in norm_watch:
                dist = levenshtein_distance(norm_name, norm_entry)
                if dist <= fuzzy_threshold:
                    flags.append(
                        {
                            "severity": "red",
                            "vendor": name,
                            "check": "watchlist_match",
                            "detail": f"Matches watchlist entry '{raw_entry}' (edit distance {dist})",
                        }
                    )

    for label, bucket in [
        ("duplicate_phone", seen_phone),
        ("duplicate_email", seen_email),
        ("duplicate_domain", seen_domain),
        ("duplicate_address", seen_address),
        ("duplicate_bank_or_iban", seen_bank),
    ]:
        for key, names in bucket.items():
            unique_names = sorted(set(names))
            if len(unique_names) > 1:
                flags.append(
                    {
                        "severity": "red",
                        "vendor": ", ".join(unique_names),
                        "check": label,
                        "detail": f"Shared identifier '{key}' across multiple supposedly independent vendors",
                    }
                )

    has_red = any(f["severity"] == "red" for f in flags)
    return {
        "mode": mode,
        "vendor_count": len(vendors),
        "has_red_flags": has_red,
        "flags": flags,
    }


def _load_watchlist(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError("JSON watchlist must be an array of strings")
        return [str(x) for x in data]
    return [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run offline keyless vendor sanity checks (duplicate bids, free-email, NPWP/IBAN, watchlist).",
        epilog="Example: python3 scripts/vendor_audit.py --input vendors.json --mode B2B --json",
    )
    parser.add_argument("--input", required=True, help="JSON file containing a list of vendor objects (or {'vendors': [...]})")
    parser.add_argument("--mode", choices=["B2C", "SME", "B2B"], default="B2B", help="Procurement mode (default: B2B)")
    parser.add_argument("--watchlist", default=None, help="Optional offline JSON/text watchlist file for fuzzy matching")
    parser.add_argument("--threshold", type=int, default=3, help="Levenshtein fuzzy match threshold (default: 3)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"Error: input file not found: {in_path}", file=sys.stderr)
        return 2

    try:
        raw = json.loads(in_path.read_text(encoding="utf-8"))
        vendors = raw["vendors"] if isinstance(raw, dict) and "vendors" in raw else raw
        if not isinstance(vendors, list):
            raise ValueError("Input must be a JSON array of vendor objects or {'vendors': [...]}")
        watchlist = _load_watchlist(Path(args.watchlist)) if args.watchlist else None
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    result = audit_vendors(vendors, mode=args.mode, watchlist=watchlist, fuzzy_threshold=args.threshold)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Audited {result['vendor_count']} vendor(s) [mode={result['mode']}]")
        if not result["flags"]:
            print("[OK] No flags detected.")
        for f in result["flags"]:
            print(f"[{f['severity'].upper():5s}] {f['check']} ({f['vendor']}): {f['detail']}")
    return 1 if result["has_red_flags"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
