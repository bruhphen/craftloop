# CraftLoop 🔁

**Recreate any website, app, or game screen with your coding agent —
Study → Build → Check → Refine, with a real similarity score each
round instead of "looks close enough".**

Free, open-source, no API key. The Python tools run offline with
zero installs (PNG/JPEG screenshots need one `pip install Pillow`).

> ⚠️ **Honest note first.** The viral reel that sent you here shows
> **Craft Anything** ([storytold/craft-anything](https://github.com/storytold/craft-anything)),
> a big open-source Rust engine by the ArtCraft team. CraftLoop is
> **not** that tool and is not affiliated with it. CraftLoop is the
> small beginner companion: the clean-room brief, the screenshot
> scorer, and the round tracker that make the same
> Study → Build → Check → Refine loop work with Claude Code (or any
> coding agent) you already have. The real Craft Anything install
> steps are [below](#want-the-real-craft-anything) too — credit where
> it is due.

---

## The 30-second explanation

One-shot "clone this" prompts fail because the agent grades its own
homework. The loop that works:

1. **Study** — write down what a visitor can see: screens, colours,
   spacing, what every button does. Clean room: no reading the
   original's source code, no copied logos/photos/text.
2. **Build** — your agent builds your own version, in your stack,
   with your own assets.
3. **Check** — screenshot both at the same size and **score** them.
   53% → fix the worst gaps → 78% → 92%. Numbers, not vibes.
4. **Refine** — repeat up to 6 rounds or 90%+, then stop. Two flat
   rounds means change approach, not burn more quota.

CraftLoop gives you one small tool per step, plus copy-paste skills.

## Quick start (3 commands)

You need Python 3.10+. Nothing to install for the basics.

```bash
git clone https://github.com/bruhphen/craftloop
cd craftloop
python3 plan.py "a habit tracker landing page" --stack "HTML/CSS/JS" -o brief.md
```

Then score a rebuild against the original:

```bash
python3 compare.py original.png rebuild.png --html report.html
python3 loop.py add 78 --note "spacing fixed, footer still off"
```

## The tools (real output)

### 1. `plan.py` — the clean-room brief

Turns "recreate this" into a checklist + a paste-ready prompt with
the rules pinned down: what the agent may study, what it must write
itself, what "done" means (90%+ at desktop **and** phone widths,
every button working, max 6 rounds). See
[`examples/sample-brief.md`](examples/sample-brief.md).

### 2. `compare.py` — the similarity score

```text
$ python3 compare.py original.ppm rebuild.ppm
Similarity : 87.5% alike
Changed    : 12.5% of pixels visibly differ
Sizes      : [4, 2] vs [4, 2]
Hotspots   : fix around (3,1) first
Verdict    : REFINE - layout is there, details are not
```

- `--html report.html` writes a side-by-side report with the fix-first
  hotspots. `--json` for scripts. Exit code is 0 only at/above
  `--target` (default 90), so CI can gate on it.
- PPM/PGM work with zero installs; PNG/JPEG/WebP need
  `pip install Pillow` (the tool says so plainly if it is missing).
- Screenshot both sides at the **same size and scroll position** —
  the tool penalises size mismatches instead of hiding them.
- A pixel score is not a behaviour test. 95% alike with a dead
  button is still broken: click through both yourself.

### 3. `loop.py` — the round tracker that knows when to stop

```text
$ python3 loop.py add 53 --note "header differs"
Round 1: 53% - header differs
REFINE - round 1 at 53%, target 90%, 5 rounds left. Fix the worst gap next.

$ python3 loop.py add 92 --note "matches at phone width too"
Round 1: 53% - header differs
Round 2: 92% - matches at phone width too
READY - best score 92% reached the 90% target. Do a final human click-through before you call it done.
```

Verdicts: `READY` (target hit), `REFINE` (keep going), `STALLED`
(two flat rounds — re-study or rebuild the worst section), `STOP`
(round cap used — report the gaps honestly). State is one small
`craftloop.json` file; `python3 loop.py reset` clears it.

## The skills (copy-paste prompts)

In [`skills/`](skills/):

| Skill | Use it when |
| --- | --- |
| [`/recreate-clean-room`](skills/recreate-clean-room.md) | Starting a recreation: study, build, check, refine with the rules built in |
| [`/check-my-rebuild`](skills/check-my-rebuild.md) | A rebuild exists and you want an honest gap list + verdict |
| [`/before-you-install`](skills/before-you-install.md) | Any "dangerous plugin" reel: check who made it, what it can read, when it asks, how to remove it |

## Want the real Craft Anything?

That is the tool in the reel: a pure-Rust engine (desktop app, CLI,
and MCP server, ~320 tools) that studies a target and drives your
own signed-in coding agent — Claude Code first — to build your
version, then checks it against the original. It is **early alpha**,
dual-licensed MIT/Apache-2.0, by
[storytold](https://github.com/storytold/craft-anything). From its
README (checked 24 Dec 2026):

```bash
# Needs Rust 1.97+ (rustup update). Linux desktop also needs the
# system libraries listed in its README.
git clone https://github.com/storytold/craft-anything && cd craft-anything
cargo run --release -p craft-anything          # the desktop app
cargo install --path apps/craft-anything-cli   # the CLI
craft-anything-cli doctor                      # checks your setup
craft-anything-cli rebuild https://example.com "Recreate this website"
```

Installers for Windows/macOS/Linux/FreeBSD are on its Releases page.
Building needs a coding agent signed in on your computer (your own
Claude Code sign-in; it never handles your account).

**Before you install — the "dangerous" part, calmly:**

- **Clean room is a rule, not a sandbox.** The default mode refuses
  to read the original's insides, but your coding agent still runs
  as you, with your permissions. Read its approval prompts; "always
  allow" for package installs means install scripts run unasked.
- **Only point it at software you own or may examine.** Rebuilding
  someone else's product and shipping it is your legal risk; the
  tool does not remove it. Do not copy logos, photos, or text you
  have no rights to.
- **It does not bypass** logins, paywalls, DRM, or anti-cheat, and
  neither should you.
- **Alpha means alpha:** the main flow works; some agents/modes are
  built but not yet run live, per its own status list. Expect rough
  edges, keep your work in git, and try it on a throwaway project
  first.

## Beginner walkthrough (15 minutes)

1. Pick something **you own** to recreate — your own landing page is
   perfect. Screenshot it at 1440px and 390px widths.
2. `python3 plan.py "my landing page" --stack "HTML/CSS/JS" -o brief.md`
3. Paste the brief's prompt into Claude Code in an empty folder,
   attach the screenshots, and let it build v1.
4. Screenshot v1 at the same sizes. Score it:
   `python3 compare.py original.png v1.png --html report.html`
5. `python3 loop.py add <score> --note "<worst gaps>"`, send the gap
   list back to the agent, repeat until `READY` — or `STALLED`,
   which means re-study, not repeat.
6. Rename it, write your own text, ship **your** version.

## Tests

```bash
python3 -m unittest discover -s tests -v   # 11 tests
```

## FAQ

**Is this the plugin from the reel?** No. That is Craft Anything by
storytold (linked above). This is the small loop toolkit that works
with the agent you already have. No affiliation, no copied code.

**Can it recreate any game/app 100%?** Nothing can, honestly. Big
tools get closer with more inspection; the score tells you how
close *you* actually are. Anyone promising a perfect clone of
anything is selling something.

**Do I need Claude Code?** No — the brief and skills work with any
coding agent. The tools themselves need no AI at all.

**Is recreating stuff legal?** Recreating function/feel with your
own code and assets, of software you own or may examine, is the
clean-room idea. Copying brands, artwork, text, or shipping a
lookalike of someone else's product can infringe their rights.
When in doubt, ask the owner or build something inspired-by instead.

## Licence

MIT — see [LICENSE](LICENSE). Craft Anything is © its authors,
MIT/Apache-2.0; this repo contains none of its code.
