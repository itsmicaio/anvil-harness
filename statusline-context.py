import json
import os
import sys

SOFT = 150_000
HARD = 200_000
WIDTH = 10


def last_context(path):
    try:
        size = os.path.getsize(path)
    except OSError:
        return None
    with open(path, "rb") as fh:
        fh.seek(max(0, size - 400_000))
        tail = fh.read().decode("utf-8", "replace")
    for line in reversed(tail.splitlines()):
        if '"usage"' not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if rec.get("type") != "assistant":
            continue
        u = (rec.get("message") or {}).get("usage") or {}
        ctx = (
            (u.get("input_tokens") or 0)
            + (u.get("cache_creation_input_tokens") or 0)
            + (u.get("cache_read_input_tokens") or 0)
        )
        if ctx:
            return ctx
    return None


def render(ctx):
    filled = min(int(WIDTH * ctx / HARD), WIDTH)
    bar = "▓" * filled + "░" * (WIDTH - filled)
    if ctx >= HARD:
        color, tag, pct = "\033[1;31m", " ⛔ COMPACT", f"{ctx/HARD:.1f}x"
    elif ctx >= SOFT:
        color, tag, pct = "\033[1;33m", " ⚠ compact soon", f"{100*ctx/HARD:.0f}%"
    elif ctx >= HARD * 0.5:
        color, tag, pct = "\033[0;37m", "", f"{100*ctx/HARD:.0f}%"
    else:
        color, tag, pct = "\033[0;32m", "", f"{100*ctx/HARD:.0f}%"
    return f"{color}ctx {ctx/1000:.0f}k {bar} {pct}{tag}\033[0m"


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    path = payload.get("transcript_path")
    if not path or not os.path.exists(path):
        return
    ctx = last_context(path)
    if ctx:
        sys.stdout.write(render(ctx))


main()
