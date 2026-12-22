"""mise à jour : 22/12/2026"""
"""par Vivien Perrot"""
"""notifieur de nouvelles formations sur slack"""

import json
import time
from pathlib import Path
from urllib.parse import urljoin
from datetime import datetime

import requests
from bs4 import BeautifulSoup

URL = "https://www.microfactory.be/event"   # Page web event microfactory.be
SELECTOR = ".col-md-6"                      # Classe de l'element formation sur la page
WEBHOOK = "https://hooks.slack.com/services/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" # Webhook du bot Slack
STATE = Path("seen.json")                   # fichier statut des formations

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]

def date_fr(iso):
    d = datetime.fromisoformat(iso)
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]} {d.year} à {d.hour}h{d.minute:02d}"

def fetch_items():      # va chercher dans l'element : nom, url, date, image
    r = requests.get(URL, timeout=30, headers={"User-Agent": "page-watcher"})
    r.raise_for_status()
    items = {}
    for el in BeautifulSoup(r.content, "html.parser").select(SELECTOR):
        # the link may be the item itself, inside it, or around it
        a = el if el.name == "a" else (el.find("a", href=True)
                                       or el.find_parent("a", href=True))
        link = urljoin(URL, a["href"]) if a and a.get("href") else ""

        name = el.select_one('[itemprop="name"]')
        line = (name or el).get_text(" ", strip=True)
        
        
        date = date_fr(el.select_one('[itemprop="startDate"]').get("content"))

        image = ""
        cover = el.select_one(".o_record_cover_image")
        if cover:
            m = re.search(r"url\(\s*['\"]?(.*?)['\"]?\s*\)", cover.get("style", ""))
            if m:
                image = urljoin(URL, m.group(1))

        key = link or line
        if key:
            items[key] = (line, date, link, image)

    return items


def escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def post(line, date, link, image):  # publication sur slack
    
    # message poste sur slack :
    msg = (f"!⋯ *NOUVELLE FORMATION* ⋯!\n*{escape(line[:500] or '')}*\nLe _{date}_\n→ <{link or URL}|INSCRIPTIONS> ←")

    payload = {"text": msg}
    if image:
        payload["blocks"] = [
            {"type": "section", "text": {"type": "mrkdwn", "text": msg}},
            {"type": "image", "image_url": image, "alt_text": line[:100] or "image"},
        ]
    r = requests.post(WEBHOOK, json=payload, timeout=30)
    if image and r.status_code == 400:  # Slack may reject the image
        r = requests.post(WEBHOOK, json={"text": msg}, timeout=30)
    r.raise_for_status()


def main():
    items = fetch_items()
    if not items:
        return

    content = STATE.read_text().strip() if STATE.exists() else ""
    seen = json.loads(content) if content else []
    known = set(seen)

    for key, (line, date, link, image) in items.items():
        if key in known:
            continue    # si nouvelle formation = nouvelle publicatio nsur slack
        else:
            return      # si pas de nouvelle formation, ne rien faire

        post(line, date, link, image)
        seen.append(key)
        STATE.write_text(json.dumps(seen, indent=1))

        time.sleep(1)   # slack ne supporte qu'un message par secondes

    print(f"{len(items)} items on page, {len(seen) - len(known)} new")


if __name__ == "__main__":
    main()