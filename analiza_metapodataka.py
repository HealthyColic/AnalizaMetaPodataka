#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Alat za forenzičku analizu metapodataka slika
Autor: studentski projekat iz predmeta Digitalna forenzika

Opis:
Ovaj alat analizira digitalne slike, izvlači EXIF metapodatke, računa hash
vrednosti, proverava GPS koordinate ako postoje i generiše HTML i JSON
izveštaje za potrebe osnovne digitalne forenzike.

Primer pokretanja:
    python3 forenzicka_analiza_metapodataka_slika.py --ulaz primer_slike --izlaz izvestaji/izvestajAnalize.html --json izvestaji/izvestajAnalize.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import socket
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

try:
    from PIL import ExifTags, Image
except ImportError:
    print("[GREŠKA] Biblioteka Pillow nije instalirana. Pokreni: pip install -r requirements.txt")
    sys.exit(1)

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
except ImportError:
    print("[GREŠKA] Biblioteka Jinja2 nije instalirana. Pokreni: pip install Jinja2")
    sys.exit(1)


PODRZANE_EKSTENZIJE = {".jpg", ".jpeg", ".tif", ".tiff", ".png", ".webp", ".bmp"}

GPSINFO_TAG_ID = 34853

KLJUCNE_RECI_SOFTVERA = [
    "photoshop", "gimp", "lightroom", "snapseed", "canva", "pixlr", "paint.net",
    "affinity", "illustrator", "editor", "instagram", "facebook", "whatsapp",
]

VAZNA_EXIF_POLJA = [
    "Make", "Model", "Software", "DateTime", "DateTimeOriginal", "DateTimeDigitized",
    "GPSInfo", "Artist", "Copyright", "ImageDescription", "Orientation", "ExifImageWidth",
    "ExifImageHeight", "LensModel", "FNumber", "ExposureTime", "ISOSpeedRatings",
    "FocalLength", "Flash", "WhiteBalance",
]


@dataclass
class NalazSlike:
    """Struktura u kojoj se čuvaju rezultati analize jedne slike."""

    putanja_fajla: str
    naziv_fajla: str
    ekstenzija: str
    velicina_bajtova: int
    velicina_citljivo: str
    vreme_kreiranja: str
    vreme_izmene: str
    vreme_pristupa: str
    sha256: str
    md5: str
    format_slike: str
    sirina: Optional[int]
    visina: Optional[int]
    exif_pronadjen: bool
    gps_pronadjen: bool
    geografska_sirina: Optional[float]
    geografska_duzina: Optional[float]
    mapa_url: Optional[str]
    proizvodjac_kamere: Optional[str]
    model_kamere: Optional[str]
    softver: Optional[str]
    datum_originala: Optional[str]
    datum_izmene_exif: Optional[str]
    vazni_metapodaci: Dict[str, Any]
    nivo_rizika: str
    napomene: List[str]


def citljiva_velicina(broj_bajtova: int) -> str:
    """Pretvara veličinu fajla iz bajtova u čitljiv oblik."""
    jedinice = ["B", "KB", "MB", "GB", "TB"]
    velicina = float(broj_bajtova)

    for jedinica in jedinice:
        if velicina < 1024 or jedinica == jedinice[-1]:
            return f"{velicina:.2f} {jedinica}" if jedinica != "B" else f"{int(velicina)} {jedinica}"
        velicina /= 1024

    return f"{broj_bajtova} B"


def bezbedan_datum(timestamp: float) -> str:
    """Bezbedno formatira timestamp u datum i vreme."""
    try:
        return datetime.fromtimestamp(timestamp).strftime("%d.%m.%Y. %H:%M:%S")
    except Exception:
        return "N/A"


def izracunaj_hash(putanja: Path, algoritam: str = "sha256") -> str:
    """Računa hash vrednost fajla bez izmene originalnog fajla."""
    hash_objekat = hashlib.new(algoritam)

    with putanja.open("rb") as fajl:
        for blok in iter(lambda: fajl.read(1024 * 1024), b""):
            hash_objekat.update(blok)

    return hash_objekat.hexdigest()


def racionalno_u_float(vrednost: Any) -> Optional[float]:
    """Konvertuje EXIF racionalne vrednosti u decimalni broj."""
    try:
        return float(vrednost)
    except Exception:
        pass

    try:
        if isinstance(vrednost, tuple) and len(vrednost) == 2:
            brojilac, imenilac = vrednost
            if float(imenilac) == 0:
                return None
            return float(brojilac) / float(imenilac)
    except Exception:
        return None

    return None


def dms_u_decimalno(dms: Any, oznaka: str) -> Optional[float]:
    """Pretvara GPS DMS koordinate u decimalni format."""
    try:
        if not dms or len(dms) < 3:
            return None

        stepeni = racionalno_u_float(dms[0])
        minuti = racionalno_u_float(dms[1])
        sekunde = racionalno_u_float(dms[2])

        if stepeni is None or minuti is None or sekunde is None:
            return None

        decimalno = stepeni + minuti / 60.0 + sekunde / 3600.0

        oznaka = str(oznaka).strip().upper()

        if oznaka in ["S", "W"]:
            decimalno *= -1

        return round(decimalno, 7)
    except Exception:
        return None


def normalizuj_exif_vrednost(vrednost: Any) -> Any:
    """Priprema EXIF vrednost za prikaz u HTML/JSON izveštaju."""
    if isinstance(vrednost, bytes):
        try:
            return vrednost.decode("utf-8", errors="replace")
        except Exception:
            return str(vrednost)

    if isinstance(vrednost, tuple):
        return tuple(normalizuj_exif_vrednost(v) for v in vrednost)

    if isinstance(vrednost, list):
        return [normalizuj_exif_vrednost(v) for v in vrednost]

    if isinstance(vrednost, dict):
        return {str(k): normalizuj_exif_vrednost(v) for k, v in vrednost.items()}

    try:
        json.dumps(vrednost)
        return vrednost
    except TypeError:
        return str(vrednost)


def izvuci_gps_ifd(sirovi_exif: Any, slika: Image.Image) -> Dict[str, Any]:
    """
    Izvlači stvarni GPS IFD blok iz EXIF podataka.

    Kod nekih slika GPSInfo u glavnom EXIF-u nije rečnik sa koordinatama,
    već samo broj/pointer, npr. 926. Zato GPS blok mora posebno da se pročita.
    """
    gps_podaci: Dict[str, Any] = {}

    # 1. Najpouzdaniji način za novije verzije Pillow biblioteke
    try:
        gps_sirovi = sirovi_exif.get_ifd(GPSINFO_TAG_ID)

        if gps_sirovi:
            for gps_id, gps_vrednost in gps_sirovi.items():
                gps_tag = ExifTags.GPSTAGS.get(gps_id, gps_id)
                gps_podaci[str(gps_tag)] = normalizuj_exif_vrednost(gps_vrednost)

            return gps_podaci
    except Exception:
        pass

    # 2. Rezervni način ako get_ifd nije uspeo
    try:
        gps_sirovi = sirovi_exif.get(GPSINFO_TAG_ID)

        if isinstance(gps_sirovi, dict):
            for gps_id, gps_vrednost in gps_sirovi.items():
                gps_tag = ExifTags.GPSTAGS.get(gps_id, gps_id)
                gps_podaci[str(gps_tag)] = normalizuj_exif_vrednost(gps_vrednost)

            return gps_podaci
    except Exception:
        pass

    # 3. Stariji PIL/Pillow pristup preko _getexif()
    try:
        stari_exif = slika._getexif()

        if stari_exif and GPSINFO_TAG_ID in stari_exif:
            gps_sirovi = stari_exif.get(GPSINFO_TAG_ID)

            if isinstance(gps_sirovi, dict):
                for gps_id, gps_vrednost in gps_sirovi.items():
                    gps_tag = ExifTags.GPSTAGS.get(gps_id, gps_id)
                    gps_podaci[str(gps_tag)] = normalizuj_exif_vrednost(gps_vrednost)

                return gps_podaci
    except Exception:
        pass

    return gps_podaci


def izvuci_exif(slika: Image.Image) -> Dict[str, Any]:
    """
    Izvlači EXIF metapodatke i prevodi EXIF tag ID-jeve u čitljiva imena.

    Bitna ispravka:
    GPSInfo se ne upisuje direktno iz glavnog EXIF-a ako je samo pointer/broj.
    Umesto toga, GPS se posebno čita iz GPS IFD bloka.
    """
    exif_podaci: Dict[str, Any] = {}
    sirovi_exif = slika.getexif()

    if not sirovi_exif:
        return exif_podaci

    for tag_id, vrednost in sirovi_exif.items():
        naziv_taga = ExifTags.TAGS.get(tag_id, tag_id)

        # GPSInfo preskačemo u glavnoj petlji jer često bude samo pointer,
        # npr. GPSInfo: 926, a ne stvarne koordinate.
        if tag_id == GPSINFO_TAG_ID or naziv_taga == "GPSInfo":
            continue

        exif_podaci[str(naziv_taga)] = normalizuj_exif_vrednost(vrednost)

    gps_podaci = izvuci_gps_ifd(sirovi_exif, slika)

    if gps_podaci:
        exif_podaci["GPSInfo"] = gps_podaci

    return exif_podaci


def izvuci_gps_koordinate(exif_podaci: Dict[str, Any]) -> Tuple[Optional[float], Optional[float]]:
    """Pokušava da izvuče GPS koordinate iz EXIF podataka."""
    gps = exif_podaci.get("GPSInfo")

    if not isinstance(gps, dict):
        return None, None

    sirina = gps.get("GPSLatitude")
    sirina_oznaka = gps.get("GPSLatitudeRef")
    duzina = gps.get("GPSLongitude")
    duzina_oznaka = gps.get("GPSLongitudeRef")

    if not sirina or not sirina_oznaka or not duzina or not duzina_oznaka:
        return None, None

    geografska_sirina = dms_u_decimalno(sirina, str(sirina_oznaka))
    geografska_duzina = dms_u_decimalno(duzina, str(duzina_oznaka))

    return geografska_sirina, geografska_duzina


def proceni_rizik(
    exif_podaci: Dict[str, Any],
    gps_pronadjen: bool,
    ekstenzija: str,
    format_slike: str,
) -> Tuple[str, List[str]]:
    """Dodeljuje osnovni nivo rizika na osnovu pronađenih metapodataka."""
    napomene: List[str] = []
    skor = 0

    if not exif_podaci:
        napomene.append(
            "EXIF metapodaci nisu pronađeni. Moguće je da su uklonjeni ili da format slike ne čuva klasičan EXIF."
        )
        skor += 1
    else:
        napomene.append("EXIF metapodaci su pronađeni.")

    if gps_pronadjen:
        napomene.append("Slika sadrži GPS koordinate. Ovo može biti važan digitalni trag.")
        skor += 2

    softver = str(exif_podaci.get("Software", "")).lower()
    if softver:
        napomene.append(f"Pronađeno je EXIF polje Software: {exif_podaci.get('Software')}")
        if any(kljucna_rec in softver for kljucna_rec in KLJUCNE_RECI_SOFTVERA):
            napomene.append(
                "Software polje ukazuje da je slika možda obrađivana u editoru ili aplikaciji."
            )
            skor += 2

    datum_originala = exif_podaci.get("DateTimeOriginal")
    datum_izmene = exif_podaci.get("DateTime")

    if datum_originala and datum_izmene and str(datum_originala) != str(datum_izmene):
        napomene.append(
            "DateTimeOriginal i DateTime se razlikuju; moguća je naknadna izmena ili obrada slike."
        )
        skor += 1

    if ekstenzija.lower() in {".png", ".webp", ".bmp"} and not exif_podaci:
        napomene.append(
            f"Format {format_slike}/{ekstenzija} često nema standardne EXIF podatke kao JPEG/TIFF."
        )

    if skor >= 4:
        return "VISOK", napomene
    if skor >= 2:
        return "SREDNJI", napomene
    return "NIZAK", napomene


def analiziraj_sliku(putanja: Path) -> Optional[NalazSlike]:
    """Analizira jednu sliku i vraća forenzički nalaz."""
    try:
        statistika = putanja.stat()
    except OSError as greska:
        print(f"[UPOZORENJE] Ne mogu da pristupim fajlu {putanja}: {greska}")
        return None

    try:
        with Image.open(putanja) as slika:
            sirina, visina = slika.size
            format_slike = slika.format or "N/A"
            exif_podaci = izvuci_exif(slika)
    except Exception as greska:
        print(f"[UPOZORENJE] Fajl nije moguće analizirati kao sliku: {putanja} ({greska})")
        return None

    geografska_sirina, geografska_duzina = izvuci_gps_koordinate(exif_podaci)
    gps_pronadjen = geografska_sirina is not None and geografska_duzina is not None
    mapa_url = f"https://www.google.com/maps?q={geografska_sirina},{geografska_duzina}" if gps_pronadjen else None

    vazni_metapodaci = {
        polje: exif_podaci.get(polje)
        for polje in VAZNA_EXIF_POLJA
        if polje in exif_podaci
    }

    nivo_rizika, napomene = proceni_rizik(exif_podaci, gps_pronadjen, putanja.suffix, format_slike)

    try:
        sha256 = izracunaj_hash(putanja, "sha256")
        md5 = izracunaj_hash(putanja, "md5")
    except OSError as greska:
        sha256 = "N/A"
        md5 = "N/A"
        napomene.append(f"Hash vrednosti nisu izračunate zbog greške: {greska}")

    return NalazSlike(
        putanja_fajla=str(putanja.resolve()),
        naziv_fajla=putanja.name,
        ekstenzija=putanja.suffix.lower(),
        velicina_bajtova=statistika.st_size,
        velicina_citljivo=citljiva_velicina(statistika.st_size),
        vreme_kreiranja=bezbedan_datum(getattr(statistika, "st_ctime", 0)),
        vreme_izmene=bezbedan_datum(getattr(statistika, "st_mtime", 0)),
        vreme_pristupa=bezbedan_datum(getattr(statistika, "st_atime", 0)),
        sha256=sha256,
        md5=md5,
        format_slike=format_slike,
        sirina=sirina,
        visina=visina,
        exif_pronadjen=bool(exif_podaci),
        gps_pronadjen=gps_pronadjen,
        geografska_sirina=geografska_sirina,
        geografska_duzina=geografska_duzina,
        mapa_url=mapa_url,
        proizvodjac_kamere=exif_podaci.get("Make"),
        model_kamere=exif_podaci.get("Model"),
        softver=exif_podaci.get("Software"),
        datum_originala=exif_podaci.get("DateTimeOriginal"),
        datum_izmene_exif=exif_podaci.get("DateTime"),
        vazni_metapodaci=vazni_metapodaci,
        nivo_rizika=nivo_rizika,
        napomene=napomene,
    )


def pronadji_slike(ulazna_putanja: Path, rekurzivno: bool = True) -> Iterable[Path]:
    """Pronalazi sve podržane slike u fajlu ili folderu."""
    if ulazna_putanja.is_file():
        if ulazna_putanja.suffix.lower() in PODRZANE_EKSTENZIJE:
            yield ulazna_putanja
        return

    sablon = "**/*" if rekurzivno else "*"

    for putanja in ulazna_putanja.glob(sablon):
        if putanja.is_file() and putanja.suffix.lower() in PODRZANE_EKSTENZIJE:
            yield putanja


def podaci_o_sistemu() -> Dict[str, str]:
    """Vraća osnovne informacije o okruženju u kom je pokrenuta analiza."""
    return {
        "vreme_analize": datetime.now().strftime("%d.%m.%Y. %H:%M:%S"),
        "naziv_racunara": socket.gethostname(),
        "operativni_sistem": platform.platform(),
        "python_verzija": platform.python_version(),
        "naziv_alata": "Alat za forenzičku analizu metapodataka slika",
    }


def css_klasa_rizika(nivo: str) -> str:
    """Vraća CSS klasu za prikaz nivoa rizika."""
    return {
        "VISOK": "rizik-visok",
        "SREDNJI": "rizik-srednji",
        "NIZAK": "rizik-nizak",
    }.get(nivo, "rizik-nizak")


def formatiraj_gps(geografska_sirina: Optional[float], geografska_duzina: Optional[float]) -> str:
    """Vraća čitljiv GPS prikaz."""
    if geografska_sirina is None or geografska_duzina is None:
        return "N/A"
    return f"{geografska_sirina}, {geografska_duzina}"


def relativna_css_putanja(izlazna_putanja: Path) -> str:
    """Vraća relativnu putanju od HTML izveštaja do CSS fajla."""
    osnovni_folder = Path(__file__).resolve().parent
    css_putanja = osnovni_folder / "stilizacija" / "stilizacija_izvestaja.css"

    if not css_putanja.exists():
        print(f"[UPOZORENJE] CSS fajl nije pronađen: {css_putanja}")
        print("[UPOZORENJE] HTML izveštaj će biti generisan, ali bez stilizacije.")

    folder_izvestaja = izlazna_putanja.parent.resolve()
    relativna_putanja = os.path.relpath(css_putanja.resolve(), start=folder_izvestaja)

    return relativna_putanja.replace(os.sep, "/")


def pripremi_nalaz_za_sablon(nalaz: NalazSlike) -> Dict[str, Any]:
    """Priprema jedan nalaz za prikaz u HTML šablonu."""
    return {
        "putanja_fajla": nalaz.putanja_fajla,
        "naziv_fajla": nalaz.naziv_fajla,
        "velicina_citljivo": nalaz.velicina_citljivo,
        "sha256": nalaz.sha256,
        "md5": nalaz.md5,
        "format_slike": nalaz.format_slike,
        "rezolucija": f"{nalaz.sirina}x{nalaz.visina}",
        "exif_pronadjen": "DA" if nalaz.exif_pronadjen else "NE",
        "gps_pronadjen": "DA" if nalaz.gps_pronadjen else "NE",
        "gps_prikaz": formatiraj_gps(nalaz.geografska_sirina, nalaz.geografska_duzina),
        "mapa_url": nalaz.mapa_url,
        "uredjaj": f"{nalaz.proizvodjac_kamere or 'N/A'} {nalaz.model_kamere or ''}".strip(),
        "softver": nalaz.softver or "N/A",
        "datum_originala": nalaz.datum_originala or "N/A",
        "vreme_kreiranja": nalaz.vreme_kreiranja,
        "vreme_izmene": nalaz.vreme_izmene,
        "vreme_pristupa": nalaz.vreme_pristupa,
        "nivo_rizika": nalaz.nivo_rizika,
        "klasa_rizika": css_klasa_rizika(nalaz.nivo_rizika),
        "napomene": nalaz.napomene,
        "metapodaci_json": json.dumps(nalaz.vazni_metapodaci, ensure_ascii=False, indent=2),
    }


def generisi_html_izvestaj(nalazi: List[NalazSlike], izlazna_putanja: Path, ulazna_putanja: Path) -> None:
    """Generiše HTML izveštaj korišćenjem posebnog HTML šablona."""
    osnovni_folder = Path(__file__).resolve().parent
    sabloni_folder = osnovni_folder / "sabloni"
    naziv_sablona = "sablon_izvestaja.html"

    sablon_putanja = sabloni_folder / naziv_sablona

    if not sablon_putanja.exists():
        print(f"[GREŠKA] HTML šablon nije pronađen: {sablon_putanja}")
        print("[INFO] Napravi folder 'sabloni' i fajl 'sablon_izvestaja.html'.")
        raise FileNotFoundError(f"HTML šablon nije pronađen: {sablon_putanja}")

    izlazna_putanja.parent.mkdir(parents=True, exist_ok=True)

    okruzenje = Environment(
        loader=FileSystemLoader(str(sabloni_folder)),
        autoescape=select_autoescape(["html", "xml"]),
    )

    sablon = okruzenje.get_template(naziv_sablona)

    sistem = podaci_o_sistemu()
    nalazi_za_sablon = [pripremi_nalaz_za_sablon(nalaz) for nalaz in nalazi]

    podaci_za_sablon = {
        "css_putanja": relativna_css_putanja(izlazna_putanja),
        "ulazna_putanja": str(ulazna_putanja.resolve()),
        "sistem": sistem,
        "ukupan_broj": len(nalazi),
        "broj_sa_exif": sum(1 for nalaz in nalazi if nalaz.exif_pronadjen),
        "broj_sa_gps": sum(1 for nalaz in nalazi if nalaz.gps_pronadjen),
        "broj_sa_softverom": sum(1 for nalaz in nalazi if nalaz.softver),
        "nalazi": nalazi_za_sablon,
    }

    html_sadrzaj = sablon.render(**podaci_za_sablon)
    izlazna_putanja.write_text(html_sadrzaj, encoding="utf-8")


def generisi_json_izvestaj(nalazi: List[NalazSlike], izlazna_putanja: Path) -> None:
    """Generiše JSON izveštaj pogodan za dalju obradu podataka."""
    izlazna_putanja.parent.mkdir(parents=True, exist_ok=True)

    podaci = {
        "podaci_o_sistemu": podaci_o_sistemu(),
        "ukupno_slika": len(nalazi),
        "nalazi": [asdict(nalaz) for nalaz in nalazi],
    }

    izlazna_putanja.write_text(json.dumps(podaci, ensure_ascii=False, indent=2), encoding="utf-8")


def parsiraj_argumente() -> argparse.Namespace:
    """Podešava argumente komandne linije."""
    parser = argparse.ArgumentParser(
        description="Forenzički alat za analizu EXIF metapodataka digitalnih slika."
    )

    parser.add_argument(
        "--ulaz", "--input", "-i",
        required=True,
        help="Putanja do jedne slike ili foldera sa slikama.",
    )
    parser.add_argument(
        "--izlaz", "--output", "-o",
        default="izvestaji/izvestajAnalize.html",
        help="Putanja za HTML izveštaj.",
    )
    parser.add_argument(
        "--json",
        default="izvestaji/izvestajAnalize.json",
        help="Putanja za JSON izveštaj.",
    )
    parser.add_argument(
        "--bez-podfoldera", "--no-recursive",
        action="store_true",
        help="Ne skeniraj podfoldere.",
    )

    return parser.parse_args()


def main() -> int:
    """Glavna funkcija programa."""
    argumenti = parsiraj_argumente()

    ulazna_putanja = Path(argumenti.ulaz)
    html_putanja = Path(argumenti.izlaz)
    json_putanja = Path(argumenti.json)

    if not ulazna_putanja.exists():
        print(f"[GREŠKA] Putanja ne postoji: {ulazna_putanja}")
        return 1

    print("=" * 68)
    print(" Alat za forenzičku analizu metapodataka slika")
    print("=" * 68)
    print(f"[INFO] Analizirana putanja: {ulazna_putanja}")

    nalazi: List[NalazSlike] = []

    for putanja_slike in pronadji_slike(ulazna_putanja, rekurzivno=not argumenti.bez_podfoldera):
        print(f"[INFO] Obrada slike: {putanja_slike}")
        nalaz = analiziraj_sliku(putanja_slike)
        if nalaz:
            nalazi.append(nalaz)

    try:
        generisi_html_izvestaj(nalazi, html_putanja, ulazna_putanja)
    except FileNotFoundError:
        return 1

    generisi_json_izvestaj(nalazi, json_putanja)

    print("-" * 68)
    print(f"[OK] Broj analiziranih slika: {len(nalazi)}")
    print(f"[OK] HTML izveštaj: {html_putanja.resolve()}")
    print(f"[OK] JSON izveštaj: {json_putanja.resolve()}")
    print("=" * 68)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
