# Koncept projekta — Alat za forenzičku analizu metapodataka slika

## Naziv alata

Alat za forenzičku analizu metapodataka slika

## Oblast

Digitalna forenzika slika i analiza metapodataka.

## Problem koji alat rešava

Digitalne slike često sadrže skrivene podatke, odnosno metapodatke. Ti podaci mogu biti veoma korisni u forenzičkoj istrazi jer mogu pokazati kada je slika nastala, kojim uređajem je napravljena, da li je menjana i da li postoji geografska lokacija nastanka slike.

U praksi se slike često šalju preko društvenih mreža, aplikacija za dopisivanje i različitih sistema za obradu. Zbog toga je korisno imati alat koji brzo proverava da li slika ima metapodatke i koji pravi pregledan izveštaj.

## Cilj alata

Cilj alata je da automatizuje osnovnu forenzičku analizu slika i da korisniku generiše pregledan izveštaj koji se može koristiti za demonstraciju postupka digitalne forenzike.

## Glavne funkcije

1. Učitavanje jedne slike ili celog foldera sa slikama.
2. Prepoznavanje podržanih formata slika.
3. Računanje SHA-256 i MD5 hash vrednosti za proveru integriteta.
4. Izvlačenje EXIF metapodataka.
5. Detekcija proizvođača i modela kamere ili telefona.
6. Detekcija datuma nastanka slike.
7. Detekcija GPS koordinata ako postoje.
8. Kreiranje Google Maps linka ako su koordinate pronađene.
9. Prepoznavanje mogućih tragova obrade slike preko `Software` polja.
10. Procena osnovnog nivoa rizika.
11. Generisanje HTML, CSV i JSON izveštaja.

## Tehnologije

- Python 3
- Pillow biblioteka za rad sa slikama i EXIF podacima
- hashlib za računanje hash vrednosti
- argparse za argumente komandne linije
- csv i json moduli za izvoz rezultata
- HTML/CSS za generisanje preglednog izveštaja

## Forenzički značaj

Alat prikazuje osnovne principe digitalne forenzike:

- očuvanje integriteta digitalnog dokaza,
- čitanje metapodataka bez menjanja originalnog fajla,
- analiza vremena nastanka i izmene,
- identifikacija uređaja kojim je slika napravljena,
- prepoznavanje GPS tragova,
- formiranje izveštaja koji se može dokumentovati.

## Procena rizika

Alat dodeljuje nivo rizika: nizak, srednji ili visok. Procena se ne koristi kao konačan dokaz, već kao pomoćni indikator.

Primeri:

- Ako slika nema EXIF podatke, alat beleži da su oni možda uklonjeni ili da format slike ne čuva klasičan EXIF.
- Ako slika sadrži GPS koordinate, to može biti važan trag za istragu.
- Ako `Software` polje ukazuje na editor, alat beleži mogućnost obrade slike.
- Ako se `DateTimeOriginal` i `DateTime` razlikuju, alat ukazuje na moguću naknadnu izmenu.

## Ograničenja

- Ako su EXIF podaci uklonjeni, alat ne može da ih povrati.
- GPS podaci postoje samo ako ih je uređaj sačuvao u slici.
- `Software` polje ne dokazuje samo po sebi manipulaciju, već predstavlja indikator za dalju analizu.
- Alat ne radi naprednu analizu piksela niti otkrivanje deepfake sadržaja.
- Alat nije zamena za profesionalne forenzičke alate, već edukativni studentski projekat.

## Zaključak

Alat za forenzičku analizu metapodataka slika je praktičan studentski projekat jer kombinuje programiranje, digitalnu forenziku i automatsku izradu izveštaja. Projekat nije previše komplikovan, ali ima dovoljno funkcija da deluje ozbiljno i korisno za prezentaciju.
