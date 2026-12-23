"""Vyrobí jeden post Kiksa na GitHub Actions: scenár z R2 -> skladač -> video, náhľad, hárok a výsledok späť do R2.

Repo aj jeho logy sú verejné, preto sa sem zo scenára nesmie nič vypísať. Dôvod chyby ide len do súkromného úložiska.
Premenné: POST, VERZIA (čísla), KIKS_R2_BUCKET, KIKS_R2_ACCESS_KEY_ID, KIKS_R2_SECRET_ACCESS_KEY
a KIKS_R2_ACCOUNT_ID alebo KIKS_R2_ENDPOINT (bucket v EÚ).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TU = Path(__file__).resolve().parent
HUDBA = "kiks/hudba/lazy.mp3"
CAS = 20 * 60
TYPY = {"mp4": "video/mp4", "png": "image/png", "jpg": "image/jpeg", "json": "application/json"}


class R2:
    def __init__(self, env=os.environ):
        import boto3
        from botocore.config import Config
        adresa = env.get("KIKS_R2_ENDPOINT") or f"https://{env['KIKS_R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
        self.bucket = env["KIKS_R2_BUCKET"]
        self.s3 = boto3.client("s3", endpoint_url=adresa, region_name="auto", aws_access_key_id=env["KIKS_R2_ACCESS_KEY_ID"],
                               aws_secret_access_key=env["KIKS_R2_SECRET_ACCESS_KEY"],
                               # R2 nepodporuje všetky kontrolné súčty, ktoré boto3 od verzie 1.36 posiela samo
                               config=Config(retries={"max_attempts": 4, "mode": "standard"},
                                             request_checksum_calculation="when_required",
                                             response_checksum_validation="when_required"))

    def get(self, kluc: str) -> bytes:
        return self.s3.get_object(Bucket=self.bucket, Key=kluc)["Body"].read()

    def put(self, kluc: str, data: bytes, typ: str) -> None:
        self.s3.put_object(Bucket=self.bucket, Key=kluc, Body=data, ContentType=typ)


def skladac(scenar: Path, von: Path) -> int:
    """Výpis skladača sa zahodí, mohol by obsahovať text scenára."""
    prikaz = [sys.executable, "skladac.py", str(scenar), "--von", str(von), "--meno", "post"]
    return subprocess.run(prikaz, cwd=TU, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=CAS).returncode


def vyrob(sklad, post: int, verzia: int, spusti=skladac, hudba: Path = TU / "suno" / "lazy.mp3") -> dict:
    """Výsledok zapíše vždy a ako posledný: keď existuje, súbory už v úložisku sú."""
    kto = f"{post}-{verzia}"
    vysledok = {"ok": False, "dlzka": None, "lufs": None, "spicka": None, "chyba": ""}
    with tempfile.TemporaryDirectory() as docasny:
        von = Path(docasny)
        try:
            (von / "scenar.json").write_bytes(sklad.get(f"kiks/scenare/{kto}.json"))
            if not hudba.exists():
                hudba.parent.mkdir(parents=True, exist_ok=True)
                hudba.write_bytes(sklad.get(HUDBA))
            kod = spusti(von / "scenar.json", von)
            sprava = von / "post-vysledok.json"
            if sprava.exists():
                vysledok.update(json.loads(sprava.read_text(encoding="utf-8")))
            if kod or not vysledok["ok"]:
                vysledok["ok"] = False
                vysledok["chyba"] = vysledok["chyba"] or f"skladač skončil s kódom {kod}"
            else:
                hlavny = next(p for p in (von / "post.mp4", von / "post.png") if p.exists())
                nahraj = [(hlavny, f"kiks/videa/{kto}{hlavny.suffix}"), (von / "post.jpg", f"kiks/videa/{kto}.jpg"),
                          (von / "post-harok.jpg", f"kiks/harky/{kto}.jpg")]
                for subor, kluc in nahraj:
                    sklad.put(kluc, subor.read_bytes(), TYPY[subor.suffix[1:]])
        except subprocess.TimeoutExpired:
            vysledok.update(ok=False, chyba=f"výroba trvala viac ako {CAS // 60} minút")
        except Exception as e:  # noqa: BLE001  (dôvod musí doraziť do backofficu, nech je akýkoľvek)
            vysledok.update(ok=False, chyba=f"{type(e).__name__}: {e}"[:500])
        sklad.put(f"kiks/vysledky/{kto}.json", json.dumps(vysledok, ensure_ascii=False).encode(), TYPY["json"])
    return vysledok


def main() -> int:
    post, verzia = int(os.environ["POST"]), int(os.environ["VERZIA"])
    ok = vyrob(R2(), post, verzia)["ok"]
    print(f"Post {post}, verzia {verzia}: " + ("hotové." if ok else "nepodarilo sa, dôvod je v backoffici."))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
