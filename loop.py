#!/usr/bin/env python3
"""Track refine rounds so the loop stops on evidence, not hope.

Usage:
    python3 loop.py add 53 --note "header + hero differ"
    python3 loop.py add 78 --note "spacing fixed, footer off"
    python3 loop.py add 92 --note "phone width matches too"
    python3 loop.py status
    python3 loop.py reset

State lives in craftloop.json next to wherever you run it. Rules:
target 90% (change with --target on the first add), max 6 rounds,
and two flat rounds in a row means stop and rethink - the same fix
is not working. This mirrors how the big tools cap their refine
loops instead of burning your agent quota forever.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

STATE = Path("craftloop.json")
DEFAULT_TARGET = 90.0
DEFAULT_MAX_ROUNDS = 6
FLAT_EPSILON = 1.0  # a gain under 1 point counts as flat


def load() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"target": DEFAULT_TARGET, "max_rounds": DEFAULT_MAX_ROUNDS, "rounds": []}


def save(state: dict) -> None:
    STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def assess(state: dict) -> str:
    rounds = state["rounds"]
    if not rounds:
        return "No rounds yet. Build v1, screenshot it, score it with compare.py."
    best = max(r["score"] for r in rounds)
    if best >= state["target"]:
        return (f"READY - best score {best:g}% reached the {state['target']:g}% target. "
                "Do a final human click-through before you call it done.")
    if len(rounds) >= state["max_rounds"]:
        return (f"STOP - {len(rounds)} rounds used, best {best:g}%. Report the remaining "
                "gaps honestly instead of looping; a fresh brief beats round 7.")
    if len(rounds) >= 3:
        gains = [rounds[i]["score"] - rounds[i - 1]["score"]
                 for i in range(len(rounds) - 1, len(rounds) - 3, -1)]
        if all(g < FLAT_EPSILON for g in gains):
            return (f"STALLED - last two rounds gained under {FLAT_EPSILON:g} point each "
                    f"(best {best:g}%). Change approach: re-study the original, "
                    "or rebuild the worst section from scratch.")
    last = rounds[-1]["score"]
    return (f"REFINE - round {len(rounds)} at {last:g}%, target {state['target']:g}%, "
            f"{state['max_rounds'] - len(rounds)} rounds left. Fix the worst gap next.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add", help="record a round's similarity score")
    add.add_argument("score", type=float)
    add.add_argument("--note", default="")
    add.add_argument("--target", type=float, help="set target %% (first round)")
    add.add_argument("--max-rounds", type=int, help="set round cap (first round)")
    sub.add_parser("status", help="show rounds and the verdict")
    sub.add_parser("reset", help="delete the state file")
    args = ap.parse_args(argv)

    if args.cmd == "reset":
        STATE.unlink(missing_ok=True)
        print("Reset. Next add starts a fresh loop.")
        return 0

    state = load()
    if args.cmd == "add":
        if not 0 <= args.score <= 100:
            ap.error("score must be between 0 and 100")
        if not state["rounds"]:
            if args.target is not None:
                state["target"] = args.target
            if args.max_rounds is not None:
                state["max_rounds"] = args.max_rounds
        state["rounds"].append({"score": args.score, "note": args.note})
        save(state)
    for i, r in enumerate(state["rounds"], 1):
        note = f" - {r['note']}" if r["note"] else ""
        print(f"Round {i}: {r['score']:g}%{note}")
    print(assess(state))
    return 0


if __name__ == "__main__":
    sys.exit(main())
