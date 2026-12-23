"""Výroba postu Kiksa na GitHub Actions: čo sa uloží a že sa zo scenára nič nevypíše do verejného logu."""
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("kiks_spusti", Path(__file__).parents[1] / "kiks" / "spusti.py")
spusti = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spusti)


class Sklad(dict):
    """Úložisko v pamäti, pamätá si poradie zápisov."""

    def __init__(self, *a):
        super().__init__(*a)
        self.zapisy = []

    def get(self, kluc):
        return self[kluc]

    def put(self, kluc, data, typ):
        self[kluc] = data
        self.zapisy.append((kluc, typ))


@pytest.fixture
def sklad():
    return Sklad({"kiks/scenare/7-2.json": b'{"tajne": "pointa"}', spusti.HUDBA: b"mp3"})


def falosny(pripona=".mp4", ok=True, kod=0, chyba=""):
    def beh(scenar, von):
        assert json.loads(scenar.read_text())["tajne"] == "pointa"
        for meno in (f"post{pripona}", "post.jpg", "post-harok.jpg"):
            (von / meno).write_bytes(meno.encode())
        (von / "post-vysledok.json").write_text(json.dumps({"ok": ok, "dlzka": 11.2, "lufs": -15.8, "spicka": -1.4, "chyba": chyba}))
        return kod
    return beh


@pytest.mark.parametrize("pripona, typ", [(".mp4", "video/mp4"), (".png", "image/png")])
def test_vysledok_je_posledny_a_hudba_sa_stiahne(sklad, tmp_path, pripona, typ):
    hudba = tmp_path / "suno" / "lazy.mp3"
    r = spusti.vyrob(sklad, 7, 2, spusti=falosny(pripona), hudba=hudba)
    assert r["ok"] and r["dlzka"] == 11.2 and hudba.read_bytes() == b"mp3"
    assert sklad.zapisy == [(f"kiks/videa/7-2{pripona}", typ), ("kiks/videa/7-2.jpg", "image/jpeg"),
                            ("kiks/harky/7-2.jpg", "image/jpeg"), ("kiks/vysledky/7-2.json", "application/json")]


@pytest.mark.parametrize("beh, hladaj", [
    (falosny(ok=False, kod=1, chyba="nadpis: 30 znakov"), "nadpis: 30 znakov"),
    (falosny(kod=1), "skončil s kódom 1"),
    (lambda s, v: 0, "skončil s kódom 0"),
])
def test_chyba_ide_do_vysledku_bez_videa(sklad, tmp_path, beh, hladaj):
    r = spusti.vyrob(sklad, 7, 2, spusti=beh, hudba=tmp_path / "h.mp3")
    assert not r["ok"] and hladaj in r["chyba"]
    assert [k for k, _ in sklad.zapisy] == ["kiks/vysledky/7-2.json"]


def test_dlha_vyroba_a_chybajuci_scenar(sklad, tmp_path):
    def dlho(s, v):
        raise subprocess.TimeoutExpired("skladac", spusti.CAS)
    assert "20 minút" in spusti.vyrob(sklad, 7, 2, spusti=dlho, hudba=tmp_path / "h.mp3")["chyba"]
    r = spusti.vyrob(sklad, 8, 1, spusti=dlho, hudba=tmp_path / "h.mp3")
    assert not r["ok"] and "kiks/vysledky/8-1.json" in sklad


def test_log_neprezradi_scenar(sklad, monkeypatch, capsys):
    monkeypatch.setenv("POST", "7")
    monkeypatch.setenv("VERZIA", "2")
    monkeypatch.setattr(spusti, "R2", lambda: sklad)
    monkeypatch.setattr(spusti, "vyrob", lambda *a: {"ok": False, "chyba": "pointa: tajný text"})
    assert spusti.main() == 1
    assert "tajný" not in capsys.readouterr().out


def test_do_r2_nejdu_kontrolne_sucty_navyse():
    pytest.importorskip("boto3")
    r2 = spusti.R2({"KIKS_R2_ACCOUNT_ID": "ucet", "KIKS_R2_BUCKET": "kiks", "KIKS_R2_ACCESS_KEY_ID": "a",
                    "KIKS_R2_SECRET_ACCESS_KEY": "b"})
    hlavicky = {}

    def zachyt(request, **_):
        from botocore.awsrequest import AWSResponse
        hlavicky.update({k.lower(): v.decode() if isinstance(v, bytes) else v for k, v in request.headers.items()})
        odpoved = AWSResponse(request.url, 200, {}, None)
        odpoved._content = b""
        return odpoved

    r2.s3.meta.events.register("before-send.s3.PutObject", zachyt)
    r2.put("kiks/vysledky/7-2.json", b"{}", "application/json")
    assert hlavicky["content-type"] == "application/json"
    assert not [k for k in hlavicky if "checksum" in k or k in ("x-amz-trailer", "content-encoding")]
