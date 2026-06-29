# Alat za forenzičku analizu metapodataka slika

**Alat za forenzičku analizu metapodataka slika** je prototip Python projekat iz oblasti digitalne forenzike. Alat analizira digitalne slike, izvlači EXIF metapodatke, računa hash vrednosti i generiše izveštaje koji mogu da se koriste kao demonstracija osnovnog forenzičkog postupka.

Prototip je organizovan tako da je glavna logika alata odvojena od izgleda izveštaja. Python fajl sadrži logiku analize, HTML šablon definiše strukturu izveštaja, dok CSS fajl definiše njegov vizuelni izgled.

## Šta alat radi?

Alat može da:

* skenira jednu sliku ili ceo folder sa slikama,
* prepozna osnovne informacije o fajlu,
* izračuna SHA-256 i MD5 hash vrednosti,
* izvuče EXIF metapodatke,
* prikaže proizvođača i model kamere ili telefona ako postoje,
* prikaže datum nastanka slike ako postoji,
* detektuje GPS koordinate ako su sačuvane u slici,
* napravi Google Maps link za GPS lokaciju,
* prepozna moguće tragove obrade slike kroz `Software` EXIF polje,
* prikaže nivo rizika za svaku analiziranu sliku,
* generiše HTML i JSON izveštaj.

## Zašto je ovo digitalna forenzika?

U digitalnoj forenzici veoma je važno sačuvati i analizirati digitalne dokaze bez njihove izmene. Slike mogu sadržati metapodatke koji otkrivaju:

* kojim uređajem je slika napravljena,
* kada je slika nastala,
* da li je slika obrađivana,
* da li sadrži GPS lokaciju,
* da li je fajl naknadno menjan.

Hash vrednosti pomažu da se proveri integritet dokaza. Ako se slika promeni, promeniće se i njena hash vrednost. Zbog toga se hash vrednosti često koriste za dokazivanje da digitalni dokaz nije izmenjen tokom analize.

## Tehnologije korišćene u projektu

Projekat koristi:

* **Python 3** — glavni programski jezik,
* **Pillow** — biblioteka za rad sa slikama i EXIF metapodacima,
* **Jinja2** — biblioteka za generisanje HTML izveštaja pomoću šablona,
* **HTML** — struktura izveštaja,
* **CSS** — stilizacija izveštaja,
* **JSON** — strukturisan izlazni format podataka.

## Instalacija

Potrebno je da imaš instaliran Python 3.10 ili noviji.

Preporučeno je korišćenje virtuelnog okruženja.

```bash
python3 -m venv venv
source venv/bin/activate
```

Zatim instaliraj potrebne biblioteke:

```bash
python -m pip install -r requirements.txt
```

Fajl `requirements.txt` treba da sadrži:

```text
Pillow>=10.0.0
Jinja2>=3.1.0
```

## Pokretanje demo primera

Primer ručnog pokretanja analize:

```bash
python3 analiza_metapodataka.py --ulaz primer_slike --izlaz izvestaji/izvestajAnalize.html --json izvestaji/izvestajAnalize.json
```

Možeš pokrenuti i gotovu skriptu:

```bash
chmod +x pokreniAlat.sh
./pokreniAlat.sh
```

Ako koristiš virtuelno okruženje, pre pokretanja aktiviraj ga komandom:

```bash
source venv/bin/activate
```

## Analiza sopstvenog foldera

Ako želiš da analiziraš drugi folder sa slikama, možeš pokrenuti alat ovako:

```bash
python3 analiza_metapodataka.py --ulaz "/home/korisnik/Slike" --izlaz izvestaji/moj_izvestaj.html --json izvestaji/moj_izvestaj.json
```

Putanja nakon `--ulaz` može biti putanja do jedne slike ili do foldera sa više slika.

## Struktura projekta

```text
AnalizaMetaPodataka/
│
├── forenzicka_analiza_metapodataka_slika.py  # glavni Python alat
├── requirements.txt                          # potrebne Python biblioteke
├── pokreniAlat.sh                            # skripta za brzo pokretanje na Linux sistemu
├── README.md                                 # osnovno uputstvo za projekat
│
├── primer_slike/                             # slike za testiranje
├── izvestaji/                                # generisani HTML i JSON izveštaji
├── dokumentacija/                            # dokumentacija i objašnjenje projekta
│
├── sabloni/                                  # HTML šabloni za izveštaje
│   └── sablon_izvestaja.html                 # HTML struktura izveštaja
│
└── stilizacija/                              # CSS fajlovi za izgled izveštaja
    └── stilizacija_izvestaja.css             # stilizacija HTML izveštaja
```

## Objašnjenje najvažnijih fajlova i foldera

### `forenzicka_analiza_metapodataka_slika.py`

Ovo je glavni Python fajl. U njemu se nalazi logika alata:

* pronalaženje slika,
* čitanje osnovnih informacija o fajlu,
* računanje hash vrednosti,
* izvlačenje EXIF metapodataka,
* detekcija GPS koordinata,
* procena nivoa rizika,
* generisanje HTML i JSON izveštaja.

### `sabloni/sablon_izvestaja.html`

Ovaj fajl predstavlja HTML šablon izveštaja. U njemu se nalazi struktura stranice, tabele, kartice i mesta gde se ubacuju rezultati analize.

Python alat koristi Jinja2 biblioteku da u ovaj šablon ubaci rezultate analize.

### `stilizacija/stilizacija_izvestaja.css`

Ovaj fajl sadrži izgled HTML izveštaja. U njemu su definisane boje, raspored kartica, tabela, oznake rizika i način prikaza dugačkih vrednosti kao što su putanja fajla, SHA-256 i MD5 hash.

### `primer_slike/`

Ovaj folder služi za slike koje se koriste za testiranje alata. U njega se mogu ubaciti originalne slike sa telefona, slike sa EXIF metapodacima, slike bez EXIF podataka, screenshot slike ili slike preuzete sa interneta.

### `izvestaji/`

U ovom folderu se čuvaju generisani izveštaji. Alat trenutno generiše:

* HTML izveštaj,
* JSON izveštaj.

### `pokreniAlat.sh`

Ovo je pomoćna skripta za brzo pokretanje alata na Linux/Kali sistemu. Umesto da se svaki put ručno kuca cela komanda, dovoljno je pokrenuti:

```bash
./pokreniAlat.sh
```

## Izveštaji

Alat pravi dve vrste izveštaja:

1. **HTML izveštaj** — najpogodniji za pregled i prezentaciju rezultata.
2. **JSON izveštaj** — pogodan za dalju automatizaciju i obradu podataka.

HTML izveštaj prikazuje:

* podatke o analizi,
* broj analiziranih slika,
* broj slika sa EXIF metapodacima,
* broj slika sa GPS koordinatama,
* preglednu tabelu rezultata,
* detaljnu analizu svake slike,
* hash vrednosti,
* forenzičke napomene,
* važne EXIF metapodatke.

JSON izveštaj sadrži iste podatke u strukturisanom obliku, što može biti korisno za dalju obradu ili automatizaciju.

## Forenzički značaj rezultata

Najvažniji elementi izveštaja su:

* **SHA-256 hash** — služi za proveru integriteta fajla.
* **MD5 hash** — dodatni poznat hash format, koristan za demonstraciju.
* **EXIF metapodaci** — prikazuju informacije koje su upisane u samu sliku.
* **GPS koordinate** — mogu pokazati gde je slika nastala.
* **Software polje** — može ukazati da je slika prošla kroz editor ili aplikaciju.
* **DateTimeOriginal** — vreme nastanka slike prema EXIF podacima.
* **DateTime** — vreme poslednje izmene prema EXIF podacima.
* **Nivo rizika** — osnovna procena na osnovu pronađenih metapodataka.

## Ograničenja alata

* Ako su EXIF podaci uklonjeni, alat ne može da ih povrati.
* GPS podaci postoje samo ako ih je uređaj sačuvao u slici.
* `Software` polje ne dokazuje automatski manipulaciju, već je indikator za dalju proveru.
* Slike poslate preko društvenih mreža ili aplikacija za poruke često nemaju originalne metapodatke.
* Screenshot slike uglavnom nemaju klasične EXIF podatke.
* Alat nije zamena za profesionalne forenzičke alate, već edukativni projekat.

## Napomena

Ovaj alat je napravljen za edukativne i demonstracione svrhe. Ne menja analizirane slike, već ih samo čita i generiše izveštaj. Time se čuva originalni fajl, što je važno u digitalnoj forenzici.

