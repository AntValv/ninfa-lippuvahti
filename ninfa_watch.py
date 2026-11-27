#!/usr/bin/env python3
"""Ninfan lippuvahti.

Lukee Giardino di Ninfan Shopify-kaupan tuotelistan (products.json) ja lähettää
push-ilmoituksen ntfy.sh-palvelun kautta, kun vuoden 2027 Ninfan lipputuotteita
ilmestyy myyntiin. Ilmoitus lähetetään vain uusista tuotteista (tila tallennetaan
tiedostoon seen.json).

Ympäristömuuttujat:
  NTFY_TOPIC   ntfy-aiheen nimi (pakollinen), esim. ninfa-8f3k2-salainen
  TARGET_YEAR  oletus 2027
  TARGET_DAYS  tärkeimmät päivät, oletus "8-maggio,9-maggio"
"""
import json
import os
import sys
import urllib.request

BASE = "https://www.giardinodininfa.eu"
YEAR = os.environ.get("TARGET_YEAR", "2027")
TARGET_DAYS = [d.strip() for d in os.environ.get("TARGET_DAYS", "8-maggio,9-maggio").split(",") if d.strip()]
TOPIC = os.environ.get("NTFY_TOPIC", "")
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seen.json")
UA = {"User-Agent": "Mozilla/5.0 (ninfa-lippuvahti; personal use)"}


def fetch_products():
    products, page = [], 1
    while page <= 20:
        req = urllib.request.Request(f"{BASE}/products.json?limit=250&page={page}", headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            batch = json.load(r).get("products", [])
        if not batch:
            break
        products.extend(batch)
        page += 1
    return products


def ninfa_products(products):
    out = []
    for p in products:
        h = p.get("handle", "").lower()
        if "ninfa" in h and YEAR in h:
            available = any(v.get("available") for v in p.get("variants", []))
            out.append({"handle": h, "title": p.get("title", h), "available": available,
                        "priority": any(d in h for d in TARGET_DAYS)})
    return out


def notify(title, body, url, high):
    if not TOPIC:
        print("NTFY_TOPIC puuttuu – ilmoitus olisi ollut:\n", title, "\n", body)
        return
    req = urllib.request.Request(
        f"https://ntfy.sh/{TOPIC}", data=body.encode("utf-8"), method="POST",
        headers={"Title": title.encode("utf-8").decode("latin-1", "ignore") or "Ninfa",
                 "Priority": "urgent" if high else "high", "Tags": "rose", "Click": url})
    urllib.request.urlopen(req, timeout=30)


def main():
    try:
        seen = set(json.load(open(STATE))) if os.path.exists(STATE) else set()
    except Exception:
        seen = set()
    try:
        found = ninfa_products(fetch_products())
    except Exception as e:  # verkko- tai muotovirhe: ei hälytystä, yritetään seuraavalla ajolla
        print("Haku epäonnistui:", e)
        return 0
    new = [f for f in found if f["handle"] not in seen]
    print(f"Ninfan {YEAR}-tuotteita: {len(found)}, uusia: {len(new)}")
    if new:
        prio = [f for f in new if f["priority"]]
        first = (prio or new)[0]
        url = f"{BASE}/products/{first['handle']}"
        lines = [f"{'⭐ ' if f['priority'] else ''}{f['title']}{'' if f['available'] else ' (ei saatavilla)'}" for f in new[:12]]
        if len(new) > 12:
            lines.append(f"… ja {len(new) - 12} muuta")
        title = "Ninfa 2027: lauantai/sunnuntai myynnissa!" if prio else "Ninfa 2027 liput tulivat myyntiin"
        notify(title, "\n".join(lines) + f"\n\nVaraa: {url}", url, bool(prio))
        seen.update(f["handle"] for f in new)
        json.dump(sorted(seen), open(STATE, "w"), indent=0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
