# Audit fixture for the daily email

Invented data pushed through the real pipeline, used by
`docs/daily-email-qa-ux-audit-2026-12-20.md`. Nothing here is real pricing, and nothing
is sent.

    python docs/audit-fixture/render.py . /tmp/audit-out     # from price-watcher/
    node docs/audit-fixture/measure.js /tmp/audit-out        # needs Playwright + Chromium

`render.py` writes `email.html`, `email.txt`, `subject.txt`, `stats.json`,
`meat_dump.txt` and `vac_dump.txt`. `measure.js` prints the page width, height
and row sizes at 360, 375 and 800 px. Vacation dates are relative to today, so
the vacation rows change from day to day; the meat fixture does not.

Since 2026-11-30 the fixture also builds a vanilla report (16 invented iHerb
products through `creatine._parse_cells`, `vanilla.to_items` and
`vanilla.apply_previous`). It is used only when `price_watcher.vanilla`
exists, that is on the #66 branch.

Since 2026-12-05 there is also `render_london.py`, for the London-only email
on `feat/london-email`. Run it on that branch:

    python docs/audit-fixture/render_london.py . /tmp/audit-out

It writes `london.html`, `london.txt`, `london_subject.txt` and
`london_nodeals.html`, and prints the subject and header for three edge-case
settings.
