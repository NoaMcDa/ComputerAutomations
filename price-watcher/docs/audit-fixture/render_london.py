"""Render the London-only email (feat/london-email) from invented data.

    python docs/audit-fixture/render_london.py <price-watcher dir> <out dir>

Writes london.html, london.txt and london_subject.txt, then prints a few
edge cases of the header and subject. Nothing here is real pricing and
nothing is sent. Needs `price_watcher.london`, so run it on that branch.
"""
import os
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

root, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(root / "src"))
from price_watcher import london as L  # noqa: E402
from price_watcher import vacations as V  # noqa: E402

out.mkdir(parents=True, exist_ok=True)
TODAY = date(2026, 12, 5)


def flights(i):
    base = 212 + 17 * i
    return [
        L.Flight("6:05 AM", "9:40 AM", "Wizz Air", "5 hr 35 min", "LTN", 0, "", Decimal(base + 61), True),
        L.Flight("10:15 AM", "5:55 PM", "Pegasus", "9 hr 40 min", "STN", 1, "SAW", Decimal(base), True),
        L.Flight("4:30 PM", "8:10 PM", "British Airways", "5 hr 40 min", "LHR", 0, "", Decimal(base + 240)),
        L.Flight("1:00 AM", "3:20 PM", "Aegean, Sky Express", "16 hr 20 min", "LGW", 2, "", Decimal(base + 12)),
    ]


def results(pairs):
    res = []
    for i, (d, r) in enumerate(pairs):
        t = L.TripResult(d, r)
        if i == 5:
            t.error = "no flights read"            # one search Google refused
        elif i == 7:
            t.flights = flights(i)[1:2]            # no nonstop that day
        elif i == 0:
            t.flights = [flights(i)[0]]            # cheapest is the nonstop
            t.flights[0].price = Decimal(198)
        else:
            t.flights = flights(i)
        res.append(t)
    return res


deals = [
    V.VacationDeal("איסתא", V.KIND_PACKAGE, "לונדון", Decimal("689.50"), "https://example.invalid/a",
                   currency="USD", country="אנגליה", date_from=date(2027, 5, 2), nights=4,
                   hotel="Royal National Hotel London Bloomsbury"),
    V.VacationDeal("חוליו", V.KIND_FLIGHT, "לונדון", Decimal("1290"), "https://example.invalid/b",
                   currency="ILS", country="אנגליה", date_from=date(2027, 5, 1), nights=3),
]

pairs = L.trips(TODAY)
p = L.build_payload(results(pairs), deals, ["טרווליסט"], cheer=L.CHEERS[0])
(out / "london.html").write_text(p.html_body, encoding="utf-8")
(out / "london.txt").write_text(p.text_body, encoding="utf-8")
(out / "london_subject.txt").write_text(p.subject, encoding="utf-8")
print("SUBJECT:", p.subject, f"({len(p.subject)} chars)")
print("html bytes:", len(p.html_body.encode()), "| text lines:", len(p.text_body.splitlines()))

# No deals, one site failed: does the empty-state sentence still list it as checked?
p2 = L.build_payload(results(pairs), [], ["טרווליסט"])
(out / "london_nodeals.html").write_text(p2.html_body, encoding="utf-8")
print("empty state names the failed site as checked:", "טרווליסט, טיסות" in p2.text_body)

# Header edge cases.
for env in ({"PW_LONDON_DEPARTURES": "2027-04-29..2027-05-02"},
            {"PW_LONDON_DEPARTURES": "2027-05-01"},
            {"PW_LONDON_MIN_NIGHTS": "4", "PW_LONDON_MAX_NIGHTS": "4"}):
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    q = L.build_payload(results(L.trips(TODAY)), [], [])
    print(env, "->", q.subject, "|", q.text_body.splitlines()[0])
    for k, v in old.items():
        os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)
