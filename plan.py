#!/usr/bin/env python3
"""Turn 'recreate this' into a clean-room brief your coding agent can follow.

Usage:
    python3 plan.py "a habit tracker app" --stack "HTML/CSS/JS" -o brief.md
    python3 plan.py "my own landing page" --target https://example.com

The brief pins down the rules that keep a recreation honest: study only
what a visitor can see (clean room), write your own code/text/assets,
name what must match and what must be different, and check with a
score instead of vibes. Paste the brief into Claude Code (or any
coding agent), or use it next to Craft Anything.
"""
from __future__ import annotations

import argparse
import sys

BRIEF = """# Recreation brief: {what}

- **Target:** {target}
- **Build stack:** {stack}
- **Mode:** Clean room (default) - study only what a normal visitor/user
  can see: screenshots, visible text, layout, colours, spacing, menus,
  and behaviour you can trigger yourself. Do NOT read the original's
  source code, files, or page source, and do not bypass logins, paywalls,
  DRM, or anti-cheat. Only recreate software you own or are allowed to
  examine.
- **Originality rules:** write all code, text, icons, and images yourself.
  Do not copy logos, photos, fonts you have no licence for, or long text
  from the original. Same *function and feel* is the goal; a photocopy of
  someone else's brand/assets is not.
- **Done means:** similarity score >= {target_score}% (see compare.py)
  at desktop AND phone widths, every listed behaviour working, and a
  human click-through with no dead buttons. Max {rounds} refine rounds;
  if the score stalls twice in a row, stop and report what is blocking it
  instead of looping forever.

## 1. Study (write this down before building)
- [ ] Screenshots: desktop (1440px), tablet (768px), phone (390px)
- [ ] Every screen/page and how you get between them
- [ ] Colours (sample 5), fonts (family + sizes), spacing rhythm
- [ ] Every button/menu/form: what it does, including error states
- [ ] What is deliberately DIFFERENT in my version (name, logo, text)

## 2. Build
- [ ] Skeleton first: layout + navigation, no polish
- [ ] Then behaviour, screen by screen, against the study notes
- [ ] Then visual polish: colour, type, spacing, motion
- [ ] Own assets only; placeholder shapes where the original has artwork

## 3. Check (score, don't guess)
- [ ] Screenshot my build at the same 3 widths, same scroll position
- [ ] `python3 compare.py original.png rebuild.png --html report.html`
- [ ] List every gap the check + my own click-through finds, worst first
- [ ] Record the round: `python3 loop.py add <score> --note "<gaps>"`

## 4. Refine
- [ ] Fix gaps worst-first, one area at a time
- [ ] Re-screenshot, re-score, repeat until the target or the round cap
- [ ] Final: fresh-eyes click-through + README with how to run it

## Prompt to paste into your coding agent
> Recreate {what} in {stack}, clean-room style. Study only what a visitor
> can see from {target}; do not read its source code or copy its logo,
> photos, or text - write your own. Build it screen by screen, then
> screenshot your build at 1440/768/390px widths, compare against the
> original screenshots, list what does not match, fix the worst gaps, and
> repeat for up to {rounds} rounds or until the screens are at least
> {target_score}% alike and every button works. Report the score each
> round; never claim it matches without showing the comparison.
"""


def make_brief(what: str, target: str, stack: str, rounds: int, target_score: float) -> str:
    return BRIEF.format(what=what, target=target, stack=stack,
                        rounds=rounds, target_score=f"{target_score:g}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", help="what to recreate, e.g. 'a habit tracker app'")
    ap.add_argument("--target", default="the original (screenshots I provide)",
                    help="URL or description of the original")
    ap.add_argument("--stack", default="a sensible default for the job",
                    help="language/framework/engine for the rebuild")
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--target-score", type=float, default=90.0)
    ap.add_argument("-o", "--output", help="write the brief to this file instead of stdout")
    args = ap.parse_args(argv)
    if args.rounds < 1:
        ap.error("--rounds must be at least 1")
    if not 0 < args.target_score <= 100:
        ap.error("--target-score must be between 0 and 100")
    brief = make_brief(args.what, args.target, args.stack, args.rounds, args.target_score)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(brief)
        print(f"Wrote {args.output} - paste its prompt into your coding agent.")
    else:
        print(brief)
    return 0


if __name__ == "__main__":
    sys.exit(main())
