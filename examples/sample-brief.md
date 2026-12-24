# Recreation brief: a habit tracker landing page

- **Target:** the original (screenshots I provide)
- **Build stack:** HTML/CSS/JS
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
- **Done means:** similarity score >= 90% (see compare.py)
  at desktop AND phone widths, every listed behaviour working, and a
  human click-through with no dead buttons. Max 6 refine rounds;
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
> Recreate a habit tracker landing page in HTML/CSS/JS, clean-room style. Study only what a visitor
> can see from the original (screenshots I provide); do not read its source code or copy its logo,
> photos, or text - write your own. Build it screen by screen, then
> screenshot your build at 1440/768/390px widths, compare against the
> original screenshots, list what does not match, fix the worst gaps, and
> repeat for up to 6 rounds or until the screens are at least
> 90% alike and every button works. Report the score each
> round; never claim it matches without showing the comparison.
