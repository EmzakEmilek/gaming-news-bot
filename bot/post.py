"""Hlavný beh: zober správy -> vyber a over -> napíš -> vyrenderuj -> publikuj.

Použitie:
  python -m bot.post              # ostrý beh
  python -m bot.post --dry-run    # všetko okrem publikovania (výstup v out/)
  python -m bot.post --copy-only --count 2   # len texty (bez grafiky a publikovania), 2 rôzne témy
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil

from datetime import datetime, timedelta

from . import concepts, farewell
from .collect import collect
from .common import OUT_DIR, load_config, load_state, log, notify, now_local, now_utc, save_state
from .editor import BudgetExceeded, make_post
from .insights import performance_hint
from .llm import report_cost, run_cost


def build_caption(post: dict, cfg: dict) -> str:
    tags = []
    for t in post.get("hashtags", []):
        t = "#" + re.sub(r"[^\w]", "", t.lstrip("#"))
        if len(t) > 1 and t.lower() not in {x.lower() for x in tags}:
            tags.append(t)
    tags = tags[: min(cfg["posting"]["max_hashtags"], 30)]
    credit = [f"Zdroj: {', '.join(post['sources'])}"] if post.get("sources") else []
    if post.get("photo_credit"):
        credit.append(f"Foto: {post['photo_credit']}")
    caption = "\n\n".join([post["caption"].strip()] + ([" | ".join(credit)] if credit else []) + [" ".join(tags)])
    return caption[:2200]


def _in_slot_window(now, cfg: dict) -> bool:
    """Záložný plánovač GitHubu beží v UTC a vie meškať aj hodiny – postovať smie len chvíľu PO čase slotu.
    Pred slotom nie, inak by v zimnom čase (cron o hodinu skôr) predbehol cron-job.org."""
    window = timedelta(minutes=cfg["posting"].get("schedule_window_minutes", 75))
    for hhmm in cfg["posting"].get("slot_times", []):
        h, m = map(int, hhmm.split(":"))
        if timedelta(0) <= now - now.replace(hour=h, minute=m, second=0, microsecond=0) <= window:
            return True
    return False


def copy_text(post: dict, cfg: dict) -> str:
    """Celý text postu na kontrolu (titulka, snímky, výzva, caption)."""
    number = f"{post['number']} " if post.get("cover_style") == "number" else ""
    lines = [f"[{post['category']}] {number}{post.get('hook', '')}", f"   {post['headline']}", ""]
    lines += [f"{n}. {sl['title']}\n   {sl['body']}" for n, sl in enumerate(post.get("slides") or [], start=2)]
    if post.get("recap"):
        lines += ["V skratke: " + " | ".join(post["recap"])]
    lines += [f"Výzva ({post['cta']['type']}): {post['cta']['title']}", "", "CAPTION:", build_caption(post, cfg),
              "", f"Overenie: {post.get('verification', '')}", f"Odkazy: {', '.join(post.get('links') or [])}"]
    return "\n".join(lines)


def copy_only(count: int, recent: list[str], used_links: set[str], cfg: dict, rumors_left: int) -> None:
    """Testovací režim: napíše `count` postov na rôzne témy, bez grafiky a publikovania, texty vypíše do logu."""
    items = collect(cfg["feeds"], cfg["posting"]["lookback_hours"], used_links)
    performance = performance_hint()
    OUT_DIR.mkdir(exist_ok=True)
    spent = 0.0
    for n in range(1, count + 1):
        try:
            post = make_post([it for it in items if it["link"] not in used_links], recent, cfg, [], performance,
                             rumors_left > 0)
        except BudgetExceeded as e:
            log.warning("Test zastavený, prekročený rozpočet behu: %s", e)
            return
        if not post:
            log.warning("Testovací post %d: žiadna téma neprešla kontrolami.", n)
            return
        cost, spent = run_cost() - spent, run_cost()  # cena tohto postu vrátane výberu témy a neúspešných pokusov
        log.info("\n===== TESTOVACÍ POST %d (cena ~$%.3f) =====\n%s\n", n, cost, copy_text(post, cfg))
        (OUT_DIR / f"copy-{n}.json").write_text(json.dumps(post, ensure_ascii=False, indent=2), encoding="utf-8")
        recent.append(post["story"])
        used_links |= set(post["links"])
        rumors_left -= post.get("rumor", False)


def alt_texts(post: dict) -> list[str]:
    """Alt text ku každej snímke = text, ktorý je na nej (pre nevidiacich a vyhľadávanie na Instagrame).
    Koncepty (VS, kvíz...) si alt texty pripravia samy v post["alts"]."""
    if post.get("alts"):
        alts = list(post["alts"])
    else:
        cover = f"{post['category']}: " + (f"{post['hook']}. " if post.get("hook") else "") + post["headline"]
        if post.get("photo_credit"):
            cover += f". Fotka: {post['photo_credit']}"
        alts = [cover] + [f"{sl['title']}. {sl['body']}" for sl in post.get("slides") or []]
        if post.get("recap"):
            alts.append("V skratke: " + "; ".join(post["recap"]))
    if post.get("cta"):
        alts.append(post["cta"]["title"])
    return [a[:1000] for a in alts]


def github_output(key: str, value: str) -> None:
    """Hodnota pre ďalší krok workflowu (napr. či sa publikovalo – spustí rýchle komentáre)."""
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


def publish_post(post: dict, cfg: dict, now, today: str, slot: str, posted: list[dict], dry_run: bool) -> None:
    """Vyrenderuje, nahrá a zverejní hotový post. Keď zlyhá, post sa odloží do state/pending.json
    a ďalší beh (záloha o 10 min, ručné spustenie) ho len zverejní, bez nového písania a platenia za Claude."""
    try:
        _publish(post, cfg, now, today, slot, posted, dry_run)
    except Exception as e:
        if not dry_run and not post.get("_published"):  # zverejnený post sa nikdy neodkladá (duplicita)
            save_state("pending", {"date": today, "slot": slot, "at": now_utc().isoformat(), "post": post})
            notify(f"⚠️ Post „{post['headline']}“ je napísaný, ale zverejnenie zlyhalo ({e}). "
                   "Odložil som ho, ďalší beh v tomto slote ho skúsi zverejniť znova bez nového písania.")
        raise


def _publish(post: dict, cfg: dict, now, today: str, slot: str, posted: list[dict], dry_run: bool) -> None:
    post.setdefault("cost_usd", round(run_cost(), 4))  # pri opakovaní ostáva cena z pôvodného behu
    run_id = f"{today}-{slot}"
    if dry_run:  # každý testovací beh do vlastného priečinka
        run_id += now.strftime("-dry-%H%M%S")
    out_dir = OUT_DIR / run_id
    shutil.rmtree(out_dir, ignore_errors=True)  # žiadne staré snímky z predošlého behu
    from .render import render_post, render_story  # import až tu, Playwright je ťažký
    date_label = f"{now.day}. {now.month}. {now.year}"
    files = render_post(post, cfg, out_dir, date_label)
    story = render_story(files[0], out_dir / "story.jpg") if cfg["posting"].get("story", True) else None
    caption = build_caption(post, cfg)
    (out_dir / "post.json").write_text(json.dumps({**post, "final_caption": caption}, ensure_ascii=False, indent=2),
                                       encoding="utf-8")

    if dry_run:
        log.info("DRY RUN – nepublikujem. Výstup: %s\n\n%s", out_dir, caption)
        return

    from .hosting import upload
    from .instagram import Instagram

    ig = Instagram()
    # nová URL pri každom behu, inak by CDN Pages mohla vrátiť staré snímky
    urls = upload(files + ([story] if story else []), f"{run_id}-{now:%H%M%S}")
    story_url = urls.pop() if story else None
    info = ig.publish(urls, caption, ai_label=cfg["posting"].get("ai_label", False), alt_texts=alt_texts(post))
    post["_published"] = True
    save_state("pending", None)
    github_output("published", "true")
    story_id = None
    if story_url:  # post už je vonku – zlyhanie Story ho nesmie zhodiť
        try:
            story_id = ig.publish_story(story_url)
        except Exception as e:  # noqa: BLE001
            log.warning("Story sa nepodarilo zverejniť: %s", e)
            notify(f"⚠️ Post je vonku, ale Story sa nepodarilo zverejniť: {e}")

    # stav hneď po publikovaní: ak by neskôr niečo zlyhalo, ďalší slot tú istú správu nezopakuje
    photos = post.get("photos") or []
    posted.append({
        "date": today, "slot": slot, "at": now_utc().isoformat(), "story": post["story"], "headline": post["headline"],
        "links": post["links"], "sources": post["sources"], "format": post["format"], "category": post["category"], "rumor": post.get("rumor", False),
        "media_id": info["id"], "permalink": info.get("permalink"), "cost_usd": post["cost_usd"], "story_id": story_id,
        # pre koncepty: týždenný prehľad a názor čerpajú z overených textov, kľúč bráni opakovaniu (kvíz, zľava...)
        "concept": post.get("concept", "news"), "key": post.get("key"), "hook": post.get("hook"),
        "facts": post.get("recap") or [], "photo_url": photos[0]["url"] if photos else None,
        "photo_credit": post.get("photo_credit"),
    })
    save_state("posted", posted[-500:])
    share = "" if story_id else "\n📲 Zdieľaj do Story: otvor odkaz → ✈️ → Pridať do príbehu"
    notify(f"✅ {cfg['brand']['name']} postol: {post['headline']} (~${post['cost_usd']:.2f})"
           f"{' + Story' if story_id else ''}\n{info.get('permalink', '')}{share}")


def make_concept(name: str, cfg: dict, posted: list[dict], now) -> dict | None:
    """Post konceptu; pri chybe alebo keď dnes nevyjde, None (slot dostane bežnú správu)."""
    try:
        post = concepts.make(name, cfg, posted, now.date())
    except Exception as e:  # noqa: BLE001 – koncept nesmie zhodiť slot
        log.exception("Koncept %s zlyhal", name)
        notify(f"⚠️ Koncept {name} zlyhal ({e}), namiesto neho ide bežná správa.")
        return None
    if post is None:
        notify(f"ℹ️ Koncept {name} dnes nevyšiel (dôvod v logu), namiesto neho ide bežná správa.")
    return post


def concept_text(post: dict, cfg: dict) -> str:
    """Texty konceptu na kontrolu (snímky bez obrázkov, caption)."""
    frames = [{k: v for k, v in f.items() if k not in ("image_url", "crop")} for f in post["frames"]]
    return "\n".join([f"[{post['category']}] {post['headline']}", json.dumps(frames, ensure_ascii=False, indent=1),
                      f"Výzva ({post['cta']['type']}): {post['cta']['title']}", "", "CAPTION:", build_caption(post, cfg)])


def slot_name(hour: int) -> str:
    return "rano" if hour < 15 else "vecer"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="postni aj keď už v tomto slote bol post")
    ap.add_argument("--copy-only", action="store_true", help="len texty, bez grafiky a publikovania")
    ap.add_argument("--count", type=int, default=1, help="počet testovacích postov pri --copy-only")
    ap.add_argument("--concept", choices=concepts.NAMES, help="koncept namiesto rozvrhu (test: --dry-run --concept quiz)")
    args = ap.parse_args()
    if args.copy_only:
        args.dry_run = True

    cfg = load_config()
    if not cfg.get("enabled", True):
        log.info("Bot je vypnutý v config.yaml (enabled: false).")
        return

    now = now_local()
    today, slot = now.date().isoformat(), slot_name(now.hour)
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and not args.force and not _in_slot_window(now, cfg):
        log.info("Plánovaný beh GitHubu mimo okna slotu (oneskorený), nič nerobím.")
        return
    posted: list[dict] = load_state("posted", [])
    if farewell.is_due(cfg, today, slot):  # profil končí: rozlúčka a potom už nič, ani s --force
        farewell.run(cfg, today, slot, posted, args.dry_run)
        return
    if not args.dry_run and not args.force and any(p["date"] == today and p["slot"] == slot for p in posted):
        log.info("Slot %s %s už je postnutý, končím.", today, slot)
        return

    pending = None if args.dry_run else load_state("pending", None)
    if pending:
        if pending["date"] == today and pending["slot"] == slot:
            log.info("Zverejňujem odložený post z %s: %s", pending["at"], pending["post"]["headline"])
            publish_post(pending["post"], cfg, now, today, slot, posted, False)
            return
        save_state("pending", None)  # správa zo starého slotu už nie je čerstvá
        notify(f"⚠️ Odložený post „{pending['post']['headline']}“ z {pending['date']} {pending['slot']} "
               "sa nepodarilo zverejniť a prepadol.")

    # témy, ktoré v posledných 48 h neprešli kontrolami – nevyberať ich znova (už sme za ne zaplatili)
    failed_state = [f for f in load_state("failed", [])
                    if now_utc() - datetime.fromisoformat(f["at"]) < timedelta(hours=48)]
    gap = cfg["posting"].get("min_hours_between_posts", 0)
    last_at = max((datetime.fromisoformat(p["at"]) for p in posted if p.get("at")), default=None)
    if not args.dry_run and not args.force and gap and last_at and now_utc() - last_at < timedelta(hours=gap):
        log.info("Posledný post bol pred menej ako %s h, tento slot vynechávam.", gap)
        return

    recent = [p["story"] for p in posted[-40:]] + [f["story"] for f in failed_state]
    used_links = {link for p in posted[-300:] for link in p.get("links", [])}
    used_links |= {link for f in failed_state for link in f["links"]}

    # fámy (štítok RUMOR) najviac posting.rumors_per_day denne, nech profil nestratí dôveryhodnosť
    rumors_left = cfg["posting"].get("rumors_per_day", 1) - sum(1 for p in posted if p["date"] == today and p.get("rumor"))

    concept = args.concept or concepts.scheduled(cfg, now.date(), slot)
    if concept:
        post = make_concept(concept, cfg, posted, now)
        if post and args.copy_only:
            log.info("\n===== KONCEPT %s (cena ~$%.3f) =====\n%s", concept, run_cost(), concept_text(post, cfg))
            return
        if post:
            publish_post(post, cfg, now, today, slot, posted, args.dry_run)
            return
        if args.concept:  # ručný test konkrétneho konceptu: bez náhradnej správy
            return

    if args.copy_only:
        copy_only(max(1, args.count), recent, used_links, cfg, rumors_left)
        return

    post, failed, reason = None, [], "žiadna správa neprešla overením"
    performance = performance_hint()
    try:
        for mult in (1, 2):
            items = collect(cfg["feeds"], cfg["posting"]["lookback_hours"] * mult, used_links)
            post = make_post(items, recent, cfg, failed, performance, rumors_left > 0)
            if post:
                break
            recent += [f["story"] for f in failed]  # v širšom okne už neskúšať to, čo práve neprešlo
            used_links |= {link for f in failed for link in f["links"]}
            log.info("Nič vhodné, rozširujem časové okno.")
    except BudgetExceeded as e:
        reason = f"prekročený rozpočet behu: {e}"
    if not args.dry_run and failed:
        stamp = now_utc().isoformat()
        save_state("failed", failed_state + [{**f, "at": stamp} for f in failed])
    if not post:
        msg = f"⚠️ {cfg['brand']['name']}: slot {slot} {today} vynechaný – {reason}."
        log.warning(msg)
        notify(msg)
        if not args.dry_run:  # do týždenného prehľadu
            skipped = load_state("skipped", []) + [{"date": today, "slot": slot, "at": now_utc().isoformat(),
                                                    "reason": reason}]
            save_state("skipped", skipped[-100:])
        return

    publish_post(post, cfg, now, today, slot, posted, args.dry_run)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        notify(f"❌ Bot zlyhal pri postovaní: {e}")
        raise
    finally:
        report_cost("post")
