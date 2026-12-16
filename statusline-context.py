import json
import os
import re
import sys

SOFT = 150_000
HARD = 200_000
WIDTH = 10


def read_tail(path, size=4_000_000):
    try:
        with open(path, "rb") as fh:
            fh.seek(max(0, os.fstat(fh.fileno()).st_size - size))
            return fh.read().decode("utf-8", "replace")
    except OSError:
        return None


def last_context(tail):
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


MARKER = re.compile(r"^▸ ([a-z-]+)(?: · (.+))?$")
CONTROLS = re.compile("[\x00-\x1f\x7f-\x9f]")
INTERRUPT = "[Request interrupted by user"


def text_blocks(content):
    if isinstance(content, str):
        return [content]
    if isinstance(content, list):
        return [
            b.get("text")
            for b in content
            if isinstance(b, dict) and b.get("type") == "text" and isinstance(b.get("text"), str)
        ]
    return []


def last_marker(tail):
    for line in reversed(tail.splitlines()):
        if "▸" not in line and INTERRUPT not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if not isinstance(rec, dict):
            continue
        content = (rec.get("message") or {}).get("content")
        kind = rec.get("type")
        if kind == "user":
            if any(t.startswith(INTERRUPT) for t in text_blocks(content)):
                return None
        elif kind == "assistant" and isinstance(content, list):
            for block in content:
                if not isinstance(block, dict) or block.get("type") != "text":
                    continue
                first = (block.get("text") or "").split("\n", 1)[0].strip()
                m = MARKER.match(first)
                if not m:
                    continue
                skill, stage = m.groups()
                if stage == "done":
                    return None
                if stage is not None:
                    stage = CONTROLS.sub("", stage)
                    if len(stage) > 40:
                        stage = stage[:39] + "…"
                return skill, stage or None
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
        tail = read_tail(payload.get("transcript_path"))
        if tail is None:
            return
        ctx = last_context(tail)
        meter = render(ctx) if ctx else ""
        marker = last_marker(tail)
        segment = ""
        if marker:
            skill, stage = marker
            segment = "\033[2m" + (f"{skill} · {stage}" if stage else skill) + "\033[0m"
        out = segment + "  " + meter if segment and meter else segment or meter
        if out:
            sys.stdout.write(out)
    except Exception:
        return


main()
