"""London-only trip email: round-trip flights Tel Aviv -> London for fixed dates.

For one recipient who wants London only, instead of the general deals email.
Two parts:

  1. Live flight search. For every departure date (PW_LONDON_DEPARTURES,
     default 2027-05-01..2027-05-03) and every trip length from
     PW_LONDON_MIN_NIGHTS (3) to PW_LONDON_MAX_NIGHTS (6) nights, i.e. 4 to 7
     days, one Google Flights round-trip search to all London airports.
     Google Flights blocks Playwright's own Chromium, so this uses the
     installed Microsoft Edge (Playwright channel "msedge"), headless.
  2. London deals from the eight deal sites in `vacations.py`, kept only when
     they depart on one of the dates and last 3-6 nights.

Prices are per person, round trip, economy, in USD, as Google shows them.

Run:  python -m price_watcher.london --dry-run          (print, send nothing)
      python -m price_watcher.london --to a@b.com      (send to these only)
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from html import escape
from typing import Optional
from urllib.parse import quote

from price_watcher import logging_setup
from price_watcher.contracts import EmailPayload

log = logging_setup.get(__name__)

_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0")
_ROWS_JS = r"""[...document.querySelectorAll('li')].map(l => l.innerText)
  .filter(t => /\$[\d,]+/.test(t) && t.includes('round trip'))"""
_TIME = re.compile(r"^\d{1,2}:\d{2}\s?[AP]M(\+\d)?$")
_PRICE = re.compile(r"^\$([\d,]+)$")
_AIRPORTS = {"LHR": "הית'רו", "LGW": "גטוויק", "LTN": "לוטון", "STN": "סטנסטד",
             "LCY": "לונדון סיטי", "SEN": "סאות'אנד"}
_DAYS_HE = ["שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון"]


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "").strip() or default)
    except ValueError:
        return default


def departures() -> list[date]:
    """PW_LONDON_DEPARTURES as 'YYYY-MM-DD..YYYY-MM-DD' (default 1-3 May 2027)."""
    raw = os.environ.get("PW_LONDON_DEPARTURES", "2027-05-01..2027-05-03").strip()
    first, _, last = raw.partition("..")
    a = date.fromisoformat(first)
    b = date.fromisoformat(last or first)
    return [a + timedelta(days=i) for i in range((b - a).days + 1)]


def night_range() -> range:
    lo = _env_int("PW_LONDON_MIN_NIGHTS", 3)
    hi = max(lo, _env_int("PW_LONDON_MAX_NIGHTS", 6))
    return range(lo, hi + 1)


def trips(today: Optional[date] = None) -> list[tuple[date, date]]:
    """Every (departure, return) pair still in the future."""
    today = today or date.today()
    return [(d, d + timedelta(days=n)) for d in departures() for n in night_range() if d > today]


# ---- Google Flights ----

@dataclass
class Flight:
    depart_time: str
    arrive_time: str
    airline: str
    duration: str
    airport: str          # London airport code, e.g. LGW
    stops: int
    via: str              # stop airport code, "" when nonstop
    price: Decimal        # per person, round trip, USD
    no_cabin_bag: bool = False


@dataclass
class TripResult:
    depart: date
    ret: date
    flights: list[Flight] = field(default_factory=list)
    error: str = ""

    @property
    def nights(self) -> int:
        return (self.ret - self.depart).days

    @property
    def cheapest(self) -> Optional[Flight]:
        return min(self.flights, key=lambda f: f.price, default=None)

    @property
    def cheapest_direct(self) -> Optional[Flight]:
        return min((f for f in self.flights if f.stops == 0), key=lambda f: f.price, default=None)


def search_url(depart: date, ret: date, lang: str = "en") -> str:
    q = f"Flights to London from Tel Aviv on {depart.isoformat()} through {ret.isoformat()}"
    return f"https://www.google.com/travel/flights?q={quote(q)}&hl={lang}&curr=USD"


def parse_rows(texts: list[str]) -> list[Flight]:
    """Google Flights result rows (each <li>'s innerText) -> flights, deduplicated.

    Each result appears twice: a short form split by newlines, which is parsed,
    and a long run-together form, used only to see the "no overhead bin" note.
    """
    flights: dict[tuple, Flight] = {}
    long_forms = [t for t in texts if "\n" not in t.strip()]
    for t in texts:
        parts = [p.strip() for p in t.split("\n") if p.strip()]
        if len(parts) < 8 or not _TIME.match(parts[0]):
            continue
        try:
            dash = parts.index("–")
        except ValueError:
            continue
        arrive, airline, duration = parts[dash + 1], parts[dash + 2], parts[dash + 3]
        route = next((p for p in parts if re.match(r"^TLV–[A-Z]{3}$", p)), "")
        stop_txt = next((p for p in parts if p == "Nonstop" or re.match(r"^\d+ stops?$", p)), "")
        price_txt = next((p for p in parts if _PRICE.match(p)), "")
        if not (route and stop_txt and price_txt):
            continue
        stops = 0 if stop_txt == "Nonstop" else int(stop_txt.split()[0])
        via = ""
        if stops:
            i = parts.index(stop_txt)
            if i + 1 < len(parts):
                m = re.search(r"\b([A-Z]{3})$", parts[i + 1])
                via = m.group(1) if m else ""
        price = Decimal(_PRICE.match(price_txt).group(1).replace(",", ""))
        airline = re.sub(r"Operated by.*$", "", airline).strip()
        f = Flight(parts[0], arrive, airline, duration, route[-3:], stops, via, price)
        f.no_cabin_bag = any(lf.startswith(parts[0]) and airline in lf and price_txt in lf
                             and "overhead bin" in lf for lf in long_forms)
        flights.setdefault((f.depart_time, f.airline, f.airport, f.price), f)
    return sorted(flights.values(), key=lambda f: f.price)


def search_all(pairs: list[tuple[date, date]]) -> list[TripResult]:
    from playwright.sync_api import sync_playwright

    results: list[TripResult] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True,
                                    args=["--disable-blink-features=AutomationControlled"])
        ctx = browser.new_context(user_agent=_UA, locale="en-US", viewport={"width": 1280, "height": 900})
        try:
            for dep, ret in pairs:
                results.append(_search_one(ctx, TripResult(dep, ret)))
            # Google sometimes answers "Oops, something went wrong" for a while;
            # give the pairs that failed one more round at the end.
            for i, res in enumerate(results):
                if not res.flights:
                    time.sleep(5)
                    results[i] = _search_one(ctx, TripResult(res.depart, res.ret))
        finally:
            browser.close()
    return results


def _search_one(ctx, res: TripResult) -> TripResult:
    """One round-trip search, up to 3 attempts. Fills res.flights or res.error."""
    for attempt in range(3):
        if attempt:
            time.sleep(4 * attempt)
        page = ctx.new_page()
        try:
            page.goto(search_url(res.depart, res.ret), wait_until="domcontentloaded", timeout=60000)
            # Poll from Python: the page's Trusted Types policy sometimes
            # refuses Playwright's wait_for_function string evaluation.
            for _ in range(45):
                page.wait_for_timeout(1000)
                body = page.inner_text("body")
                if any(s in body for s in ("departing flights", "went wrong", "No results")):
                    break
            page.wait_for_timeout(2500)
            res.flights = parse_rows(page.evaluate(_ROWS_JS))
            res.error = "" if res.flights else "no flights read"
        except Exception as exc:
            res.error = f"{type(exc).__name__}: {exc}"[:120]
        finally:
            page.close()
        if res.flights:
            break
    log.info("London search %s..%s: %d flights %s", res.depart, res.ret, len(res.flights), res.error)
    return res


# ---- Deal sites ----

def site_deals(pairs: list[tuple[date, date]]):
    """London deals from the deal sites that match a departure date and length.
    Returns (deals, names of sites that failed)."""
    from price_watcher import vacations as v

    deps = {d for d, _ in pairs}
    nights = night_range()

    def one(src):
        try:
            return src[0], src[1](), None
        except Exception as exc:
            return src[0], [], f"{type(exc).__name__}"

    keep, failed = [], []
    with ThreadPoolExecutor(max_workers=len(v._SOURCES)) as pool:
        for name, deals, err in pool.map(one, v._SOURCES):
            if err:
                failed.append(name)
            for d in deals:
                text = f"{d.destination} {d.country}".lower()
                if ("לונדון" in text or "london" in text) and d.date_from in deps \
                        and d.nights_or_computed in nights and d.price > 0:
                    keep.append(d)
    return sorted(keep, key=lambda d: d.price), failed


# ---- Email ----

# Opening lines for --cheer: one is picked at random each run (the owner's request).
CHEERS = [
    "💪🔥 אל תוותר לעצמך היום! כל צעד קטן מקרב אותך ללונדון ולגרסה הכי טובה שלך 🇬🇧✨🚀",
    "🌟💥 אתה חזק יותר ממה שאתה חושב! תמשיך לדחוף, אתה בדרך הנכונה 🏆💪😎",
    "🚀✨ היום זה יום מעולה להתקדם! אל תעצור עכשיו, בהצלחה ענקית 🍀🔥🙌",
    "🔥🏃‍♂️ מי שלא מוותר לעצמו, מגיע רחוק! ואתה הולך להגיע עד לונדון ✈️🇬🇧💯",
    "💯😎 אתה בנוי לזה! תאמין בעצמך ותמשיך קדימה, בהצלחה 🍀💪🌈",
    "🏆⚡ הצלחות גדולות נבנות מימים קטנים כמו היום. תן בראש! 💥🔥👊",
    "🌈💪 גם כשקשה, אתה ממשיך. וזה בדיוק מה שעושה אותך אלוף 🥇✨🙌",
    "✈️🇬🇧 לונדון מחכה לך! עד אז: לא מוותרים, לא עוצרים, רק קדימה 🚀💪🔥",
    "🙌🔥 אתה עושה עבודה מדהימה, אל תשכח את זה לרגע! בהצלחה היום 🍀😊💯",
    "💥🦁 תהיה אריה היום! חזק, אמיץ, ולא מוותר לעצמך בשום מצב 💪🔥🏆",
    "⭐🎯 יש לך מטרה, ויש לך את הכוח להגיע אליה. בהצלחה ענקית 🍀🚀💪",
    "🔥😤 עוד יום, עוד הזדמנות להוכיח לעצמך כמה אתה שווה! קדימה 💪✨🏆",
    "🍀🌟 שיהיה לך יום מלא כוח, אנרגיה וחיוכים. אתה תצליח, אין ספק 😁💪🎉",
    "🚴‍♂️💨 תמשיך לזוז, תמשיך להתקדם, תמשיך להאמין. אתה על זה! 🔥💯🙌",
    "💎💪 לחץ הופך פחם ליהלום. כל מאמץ שלך היום שווה זהב ✨🏆🔥",
    "🎉🥳 תחגוג כל הצלחה קטנה, ואל תוותר על הגדולות! בהצלחה 🍀💪✈️",
    "🧗‍♂️⛰️ כל עלייה מתחילה בצעד אחד. תעשה אותו היום ואל תסתכל אחורה 💪🔥🌟",
    "🌞💪 בוקר טוב אלוף! היום אתה בוחר בעצמך, ולא מוותר 🙌🔥💯",
    "⚡🏁 המשמעת של היום היא החופשה בלונדון של מחר 🇬🇧✈️😎 קדימה! 💪",
    "❤️‍🔥💪 אתה ראוי לכל ההצלחה שבעולם. אל תוותר עליה, ואל תוותר על עצמך 🍀✨🚀",
    # Keto: sticking with the process
    "🥑🔥 עוד יום בקיטו, עוד יום שאתה בוחר בעצמך! הגוף שלך מודה לך על כל בחירה 💪✨🙌",
    "🥩🥑 הקיטו זה לא דיאטה, זה דרך חיים, ואתה כבר חי אותה! תמשיך ככה אלוף 🏆🔥💯",
    "💪🥗 כל ארוחה נכונה היא עוד לבנה בבניין החדש שלך. אתה בונה משהו מדהים 🏗️✨🚀",
    "🔥🥓 התוצאות מגיעות למי שמתמיד, ואתה מתמיד! עוד יום בקיטו, עוד צעד לניצחון 🥇🙌😎",
    "🥑✨ הרגעים שבהם בא לוותר הם בדיוק הרגעים שבונים אותך. תחזיק חזק, זה שווה את זה 💪🔥🏆",
    "🌟🥩 הגוף שלך משתנה גם כשלא רואים את זה עדיין. תסמוך על התהליך ותמשיך 🚀💯🙌",
    "🍳🥑 בוקר קיטו, יום של אנרגיה! אתה מוכיח לעצמך כל יום מחדש כמה אתה חזק 💪⚡😁",
    # Commitment to himself
    "🤝💪 הבטחת לעצמך, ואתה עומד במילה שלך. זה הכי חזק שיש! 🔥🏆✨",
    "🎯❤️ ההתחייבות הכי חשובה היא זו שאתה נותן לעצמך. ואתה עומד בה בגדול 💪🌟🙌",
    "🔑💯 אתה לא עושה את זה בשביל אף אחד אחר, אתה עושה את זה בשבילך. וזה שווה הכל 🚀❤️🔥",
    "🧭✨ כשאתה זוכר למה התחלת, כל יום נהיה קל יותר. תזכור, ותמשיך קדימה 💪🏁🌈",
    "🦁🤝 אתה האדם שלא מפר הבטחות לעצמו. גאה בך על כל יום שאתה בוחר להמשיך 🏆💪🔥",
    # Building habits
    "🔁💪 הרגלים קטנים, כל יום, יוצרים שינוי ענק! אתה כבר באמצע הדרך 🚀✨🙌",
    "📅🔥 לא צריך להיות מושלם, צריך להיות עקבי. ואתה עקבי, אלוף! 💯💪😎",
    "🌱✨ כל הרגל טוב מתחיל קטן ומתחזק עם הזמן, בדיוק כמוך 💪🌳🏆",
    "⏰🙌 מה שהיה קשה בהתחלה הופך להיות טבעי. ההרגלים שלך כבר עובדים בשבילך 🔥💪✨",
    "🧱💪 לבנה אחרי לבנה, יום אחרי יום, אתה בונה את עצמך מחדש. תמשיך לבנות! 🏗️🔥🌟",
    "🎯🔁 המוטיבציה מתחילה את הדרך, ההרגלים ממשיכים אותה. ואתה כבר שם! 🚀💯🙌",
    # UI and Terraform: his craft, and no AI replaces him
    "🎨✨ אלוף ה-UI חוזר לעוד יום של עיצובים מושלמים! כל פיקסל שלך זה אמנות 🖌️🏆🔥",
    "🏗️☁️ מלך ה-Terraform! אתה מקים תשתיות כמו שאחרים מקימים לגו 💪🚀😎",
    "🤖❌ שום AI בעולם לא יחליף אותך! יש לך משהו שאי אפשר לאמן: את הראש, הטעם והלב שלך 🧠❤️💯",
    "🖥️💎 ממשק שאתה בונה מרגישים מהשנייה הראשונה. זה כישרון שאף מודל לא ישכפל 🎨✨🏆",
    "⚙️🔥 terraform apply והכל עולה חלק, כי אתה מאחורי זה! אלוף התשתיות 🏆☁️💪",
    "🧠🤖 AI יודע לכתוב קוד, אבל רק אתה יודע מה באמת צריך לבנות. ואת זה אף אחד לא ייקח ממך 💪🌟🚀",
    "🎯🎨 העין שלך לפרטים ב-UI היא נדירה. משתמשים מרגישים את ההבדל, גם אם הם לא יודעים למה 😍✨💯",
    "☁️🛠️ State נקי, modules מסודרים ו-plan בלי הפתעות: זה הסטנדרט של אלוף 🏆🔥😎",
    "🦸‍♂️💻 בעולם שמלא בבינה מלאכותית, אתה האינטליגנציה האמיתית! אף מכונה לא תחליף אותך 🧠🔥💪",
    "🌟🖌️ UI ו-Terraform, עיצוב ותשתיות: מעטים יודעים את שניהם ברמה שלך. אתה אחד ויחיד 🦄🏆🚀",
    "🤝🤖 ה-AI הוא כלי, ואתה האומן. בלעדיך הוא סתם עוד מכונה 💪🎨🔥",
]


_F = ("-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,'Noto Sans Hebrew',sans-serif")
_TD = "padding:8px 6px;border-bottom:1px solid #e5e7eb;text-align:right;vertical-align:top"
_TH = "padding:8px 6px;border-bottom:2px solid #e5e7eb;text-align:right;font-size:12px;color:#6b7280"


def _day(d: date) -> str:
    return f"{_DAYS_HE[d.weekday()]} {d.day}.{d.month}"


def _usd(x: Decimal) -> str:
    return f"${int(x):,}"


def _flight_he(f: Flight) -> str:
    stop = "ישירה" if f.stops == 0 else (f"עצירה ב-{f.via}" if f.stops == 1 and f.via else f"{f.stops} עצירות")
    bag = " · בלי טרולי" if f.no_cabin_bag else ""
    return f"{f.airline} · {stop} · {_AIRPORTS.get(f.airport, f.airport)}{bag}"


def build_payload(results: list[TripResult], deals: list, failed_sites: list[str],
                  cheer: str = "") -> Optional[EmailPayload]:
    ok = [r for r in results if r.flights]
    if not ok and not deals:
        return None
    best = min((r.cheapest for r in ok), key=lambda f: f.price, default=None)
    best_trip = next((r for r in ok if r.cheapest is best), None)
    directs = [r.cheapest_direct for r in ok if r.cheapest_direct]
    best_direct = min(directs, key=lambda f: f.price, default=None)
    deps = sorted({r.depart for r in results})
    span = f"{deps[0].day}-{deps[-1].day}.{deps[0].month}" if deps else ""
    nights = night_range()
    days_txt = f"{nights.start + 1}-{nights.stop} ימים"

    subject = f"לונדון {span}: טיסה הלוך-חזור מ-{_usd(best.price)} לאדם" if best else f"לונדון {span}: דילים"
    out = [
        '<!DOCTYPE html><html dir="rtl" lang="he"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"></head>',
        f'<body dir="rtl" style="margin:0;background:#f3f4f6;font-family:{_F};color:#111827">',
        '<table role="presentation" dir="rtl" style="width:100%;border-collapse:collapse"><tr><td style="padding:16px 4px">',
        '<table role="presentation" dir="rtl" style="max-width:720px;margin:0 auto;width:100%;background:#fff;'
        'border-radius:14px;border:1px solid #e5e7eb;border-collapse:separate">',
        '<tr><td style="padding:20px 14px 6px;text-align:right">'
        '<div style="font-size:22px;font-weight:700">טיסות ללונדון</div>'
        f'<div style="font-size:13px;color:#6b7280">יציאה {span}.{deps[0].year if deps else ""} · {days_txt} '
        f'({nights.start}-{nights.stop - 1} לילות) · כל שדות התעופה בלונדון · עדכון יומי</div></td></tr>',
    ]
    if cheer:
        out.insert(4, '<tr><td style="padding:16px 14px 4px;text-align:center"><div style="background:#fff7ed;'
                      'border:2px solid #fdba74;border-radius:14px;padding:14px 16px;font-size:18px;'
                      f'font-weight:700;line-height:1.6;color:#9a3412">{escape(cheer)}</div></td></tr>')
    text = ([cheer, ""] if cheer else []) + [f"טיסות ללונדון · יציאה {span} · {days_txt}", ""]

    if best:
        line = (f'הזול ביותר: <b>{_usd(best.price)}</b> לאדם הלוך-חזור, {_day(best_trip.depart)} עד '
                f'{_day(best_trip.ret)}, {escape(_flight_he(best))}.')
        if best_direct:
            line += f'<br>הטיסה הישירה הזולה ביותר: <b>{_usd(best_direct.price)}</b>, {escape(_flight_he(best_direct))}.'
        out.append(f'<tr><td style="padding:10px 14px;text-align:right"><div style="background:#ecfdf5;'
                   f'border:1px solid #a7f3d0;border-radius:10px;padding:12px;font-size:15px;line-height:1.6">'
                   f'{line}</div></td></tr>')
        text += [re.sub("<[^>]+>", "", line.replace("<br>", "\n")), ""]

    out.append('<tr><td style="padding:8px 14px;text-align:right"><div style="font-size:17px;font-weight:700;'
               'margin-bottom:6px">המחיר הזול לכל צירוף תאריכים</div>'
               '<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><tr>'
               f'<th style="{_TH}">יציאה</th><th style="{_TH}">חזרה</th><th style="{_TH}">הכי זול</th>'
               f'<th style="{_TH}">הישירה הזולה</th><th style="{_TH}"></th></tr>')
    for r in results:
        c, cd = r.cheapest, r.cheapest_direct
        hi = "background:#ecfdf5;" if best and c is best else ""
        cheap = (f'<b>{_usd(c.price)}</b><br><span style="font-size:12px;color:#6b7280">{escape(_flight_he(c))}</span>'
                 if c else '<span style="color:#6b7280">לא נקרא</span>')
        direct = (f'<b>{_usd(cd.price)}</b><br><span style="font-size:12px;color:#6b7280">{escape(_flight_he(cd))}</span>'
                  if cd else '<span style="color:#6b7280">—</span>')
        out.append(f'<tr style="{hi}"><td style="{_TD};white-space:nowrap">{_day(r.depart)}</td>'
                   f'<td style="{_TD};white-space:nowrap">{_day(r.ret)}<br><span style="font-size:12px;color:#6b7280">'
                   f'{r.nights + 1} ימים</span></td><td style="{_TD}">{cheap}</td><td style="{_TD}">{direct}</td>'
                   f'<td style="{_TD}"><a href="{escape(search_url(r.depart, r.ret, "he"))}" '
                   f'style="color:#2563eb;font-weight:600">לחיפוש</a></td></tr>')
        text.append(f"{_day(r.depart)} עד {_day(r.ret)}: "
                    + (f"{_usd(c.price)} {_flight_he(c)}" if c else "לא נקרא")
                    + (f" | ישירה {_usd(cd.price)} {_flight_he(cd)}" if cd else ""))
    out.append('</table></td></tr>')

    out.append('<tr><td style="padding:14px 14px 4px;text-align:right"><div style="font-size:17px;font-weight:700;'
               'margin-bottom:6px">דילים מאתרי הנופש</div>')
    text += ["", "דילים מאתרי הנופש:"]
    if deals:
        out.append('<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">')
        for d in deals[:10]:
            kind = "חבילה" if d.kind == "package" else "טיסה"
            hotel = f" · {escape(d.hotel)}" if d.hotel else ""
            out.append(f'<tr><td style="{_TD}">{escape(d.source)} · {kind}{hotel}<br><span style="font-size:12px;'
                       f'color:#6b7280">{_day(d.date_from)}, {d.nights_or_computed} לילות</span></td>'
                       f'<td style="{_TD};white-space:nowrap"><b>{escape(str(int(d.price)))} {escape(d.currency)}</b>'
                       f' <a href="{escape(d.url)}" style="color:#2563eb">לדיל</a></td></tr>')
            text.append(f"{d.source} {kind} {d.date_from} {d.nights_or_computed} לילות {d.price} {d.currency} {d.url}")
        out.append('</table>')
    else:
        msg = "אין כרגע דילים ללונדון בתאריכים האלה באתרים (איסתא, אשת, השטיח המעופף, גוליבר, חוליו, טרווליסט, טיסות סודיות, הולידיי פיינדר). נבדק כל יום."
        out.append(f'<div style="font-size:14px;color:#6b7280">{msg}</div>')
        text.append(msg)
    out.append('</td></tr>')

    notes = ["המחירים לאדם, הלוך-חזור, מחלקת תיירים, בדולרים, כפי ש-Google Flights מציג בזמן הבדיקה. "
             "המחיר כולל את טיסת החזור הזולה ביותר באותו תאריך.",
             '"בלי טרולי": המחיר לא כולל תיק בתא העליון.']
    if any(not r.flights for r in results):
        notes.append("לחלק מהתאריכים לא נקראו מחירים היום.")
    if failed_sites:
        notes.append("לא נבדקו היום: " + ", ".join(failed_sites) + ".")
    out.append('<tr><td style="padding:12px 14px 18px;text-align:right;font-size:12px;color:#6b7280;line-height:1.6">'
               + "<br>".join(escape(n) for n in notes) + "</td></tr></table></td></tr></table></body></html>")
    text += [""] + notes + ["", "— מעקב מחירים"]
    return EmailPayload(subject=subject, text_body="\n".join(text), html_body="".join(out))


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="London-only trip email")
    ap.add_argument("--to", default="", help="comma-separated recipients (required unless --dry-run)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--html", default="", help="also write the HTML to this file")
    ap.add_argument("--copy-to", default="", help="comma-separated: also send the same email, as a separate message")
    ap.add_argument("--cheer", action="store_true", help="open the email with a random encouraging line")
    args = ap.parse_args(argv)

    pairs = trips()
    if not pairs:
        log.info("London: every departure date has passed; nothing to do")
        return 0
    with ThreadPoolExecutor(max_workers=1) as pool:
        deals_future = pool.submit(site_deals, pairs)
        results = search_all(pairs)
        deals, failed = deals_future.result()
    import random
    payload = build_payload(results, deals, failed, cheer=random.choice(CHEERS) if args.cheer else "")
    if payload is None:
        log.error("London: no flights read and no deals; nothing sent")
        print("nothing to send")
        return 1
    if args.html:
        with open(args.html, "w", encoding="utf-8") as fh:
            fh.write(payload.html_body)
    if args.dry_run:
        sys.stdout.reconfigure(encoding="utf-8")
        print(payload.subject + "\n\n" + payload.text_body)
        return 0
    to = [t.strip() for t in args.to.split(",") if t.strip()]
    if not to:
        print("--to is required", file=sys.stderr)
        return 2
    from price_watcher import config
    from price_watcher.email_sender import _send_via_smtp
    cfg = config.load().email
    _send_via_smtp(payload, cfg, to=to)
    log.info("London email sent to %d recipient(s)", len(to))
    print(f"sent to {len(to)} recipient(s)")
    copy = [t.strip() for t in args.copy_to.split(",") if t.strip()]
    if copy:
        # A separate message, so the main recipient never sees the copy address.
        _send_via_smtp(payload, cfg, to=copy)
        print(f"copy sent to {len(copy)} recipient(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
