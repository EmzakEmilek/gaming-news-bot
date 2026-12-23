"""Rozlúčka: posledný post profilu (config.yaml → farewell). Od jej slotu bot nevyberá ani nepíše žiadne správy.
Keď zverejnenie zlyhá, ďalší beh ho skúsi znova. Keď už rozlúčka vonku je, každý ďalší beh hneď skončí."""
from __future__ import annotations

from .common import ROOT, log, notify, now_local, now_utc, save_state

NAME = "farewell"
SLOTS = ("rano", "vecer")
ALT = ("Čierne pozadie s textom: Tento profil bol experiment. Od konca septembra ho celý viedla umelá inteligencia. "
       "Hľadala správy, písala texty a zverejňovala posty. Plne autonómne, bez ľudského zásahu. Týmto postom končíme. "
       "Veľmi pekne ďakujeme, že ste tu boli s nami.")


def is_due(cfg: dict, today: str, slot: str) -> bool:
    end = cfg.get(NAME)
    return bool(end) and (today, SLOTS.index(slot)) >= (str(end["date"]), SLOTS.index(end["slot"]))


def run(cfg: dict, today: str, slot: str, posted: list[dict], dry_run: bool) -> None:
    if any(p.get("concept") == NAME for p in posted):
        log.info("Rozlúčka je už zverejnená, profil skončil.")
        return
    image, caption = ROOT / cfg[NAME]["image"], cfg[NAME]["caption"].strip()
    if not image.is_file():
        raise FileNotFoundError(f"Chýba obrázok rozlúčky: {image}")
    if dry_run:
        log.info("DRY RUN – rozlúčku nepublikujem. Obrázok: %s\n\n%s", image.name, caption)
        return

    from .hosting import upload
    from .instagram import Instagram

    ig = Instagram()
    # poistka proti duplicite: post mohol vyjsť v behu, ktorému sa potom nepodarilo uložiť stav
    info = next((m for m in ig.recent_media(10) if (m.get("caption") or "").strip() == caption), None)
    if not info:
        urls = upload([image], f"{today}-{slot}-{now_local():%H%M%S}")
        info = ig.publish(urls, caption, ai_label=cfg["posting"].get("ai_label", False), alt_texts=[ALT])
    posted.append({
        "date": today, "slot": slot, "at": now_utc().isoformat(), "story": "Rozlúčka", "headline": "Rozlúčka",
        "links": [], "sources": [], "format": "single", "category": "INFO", "rumor": False, "media_id": info["id"],
        "permalink": info.get("permalink"), "cost_usd": 0.0, "story_id": None, "concept": NAME, "key": None,
        "hook": None, "facts": [], "photo_url": None, "photo_credit": None,
    })
    save_state("posted", posted[-500:])
    notify(f"👋 Rozlúčka je vonku, bot týmto končí.\n{info.get('permalink', '')}")
