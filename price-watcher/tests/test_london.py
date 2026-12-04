"""London-only trip email (london.py): parsing, date pairs and the email. No network."""

from datetime import date
from decimal import Decimal

from price_watcher import london as L

# Rows as Google Flights renders them (short form split by newlines, plus the
# long run-together form of the same result).
ROWS = [
    "9:45 PM\n – \n1:05 AM+1\nWizz Air\n5 hr 20 min\nTLV–LGW\nNonstop\n216 kg CO2e\n-24% emissions\n$508\nround trip",
    "7:00 AM\n – \n12:50 PM\nLufthansa\n7 hr 50 min\nTLV–LHR\n1 stop\n1 hr 35 min MUC\n283 kg CO2e\nAvg emissions\n$1,073\nround trip",
    "4:50 AM\n – \n11:40 AM\nSWISSOperated by Helvetic\n8 hr 50 min\nTLV–LCY\n1 stop\n2 hr 50 min ZRH\n361 kg CO2e\n$636\nround trip",
    "9:45 PM9:45 PM on Sat, May 1 – 1:05 AM+11:05 AM on Sun, May 2Wizz Air5 hr 20 minTLVBen Gurion Airport–LGW"
    "London Gatwick AirportNonstopThis price for this flight doesn't include overhead bin access.$508round trip",
    "9:45 PM\n – \n1:05 AM+1\nWizz Air\n5 hr 20 min\nTLV–LGW\nNonstop\n216 kg CO2e\n$508\nround trip",  # duplicate
]


def test_parse_rows():
    fl = L.parse_rows(ROWS)
    assert [f.price for f in fl] == [Decimal(508), Decimal(636), Decimal(1073)]
    wizz, swiss, lh = fl
    assert (wizz.airline, wizz.airport, wizz.stops, wizz.via, wizz.no_cabin_bag) == ("Wizz Air", "LGW", 0, "", True)
    assert (swiss.airline, swiss.airport, swiss.stops, swiss.via) == ("SWISS", "LCY", 1, "ZRH")
    assert lh.via == "MUC" and not lh.no_cabin_bag


def test_parse_rows_ignores_other_list_items():
    assert L.parse_rows(["Round trip", "$500 round trip", ""]) == []


def test_trips_default_pairs(monkeypatch):
    for k in ("PW_LONDON_DEPARTURES", "PW_LONDON_MIN_NIGHTS", "PW_LONDON_MAX_NIGHTS"):
        monkeypatch.delenv(k, raising=False)
    pairs = L.trips(today=date(2026, 12, 4))
    assert len(pairs) == 12
    assert pairs[0] == (date(2027, 5, 1), date(2027, 5, 4))      # 4 days
    assert pairs[-1] == (date(2027, 5, 3), date(2027, 5, 9))     # 7 days
    assert L.trips(today=date(2027, 5, 2)) == [p for p in pairs if p[0] == date(2027, 5, 3)]


def test_payload_marks_cheapest_and_unread():
    fl = L.parse_rows(ROWS)
    ok = L.TripResult(date(2027, 5, 1), date(2027, 5, 5), flights=fl)
    bad = L.TripResult(date(2027, 5, 2), date(2027, 5, 6), error="no flights read")
    p = L.build_payload([ok, bad], [], [])
    assert "$508" in p.subject and "לונדון" in p.subject
    assert "לא נקרא" in p.html_body and "אין כרגע דילים" in p.html_body
    assert "לחלק מהתאריכים לא נקראו מחירים היום" in p.text_body


def test_payload_none_when_nothing():
    assert L.build_payload([L.TripResult(date(2027, 5, 1), date(2027, 5, 5))], [], []) is None


def test_payload_cheer_on_top():
    fl = L.parse_rows(ROWS)
    ok = L.TripResult(date(2027, 5, 1), date(2027, 5, 5), flights=fl)
    line = L.CHEERS[0]
    p = L.build_payload([ok], [], [], cheer=line)
    assert p.text_body.startswith(line)
    assert p.html_body.index(line) < p.html_body.index("טיסות ללונדון")
    assert line not in L.build_payload([ok], [], []).html_body
