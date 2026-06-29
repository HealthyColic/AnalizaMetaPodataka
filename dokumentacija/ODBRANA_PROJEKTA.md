# Skripta za odbranu projekta

## Uvod

Tema mog projekta je analiza metapodataka digitalnih slika. Napravio sam Python alat pod nazivom **Alat za forenzičku analizu metapodataka slika**, koji pomaže u osnovnoj forenzičkoj analizi slika.

Cilj projekta je da se pokaže kako se pomoću programskog jezika Python mogu automatizovati osnovni koraci digitalne forenzike: analiza fajla, čitanje metapodataka, računanje hash vrednosti i generisanje izveštaja.

## Šta su metapodaci?

Metapodaci su podaci o podacima. Kod slika oni mogu sadržati informacije o kameri, telefonu, datumu nastanka slike, softveru u kojem je slika obrađena, pa čak i GPS lokaciji.

Na primer, jedna fotografija može u sebi imati podatak kojim telefonom je napravljena, kada je nastala i da li je prošla kroz aplikaciju kao što je Photoshop, Canva, Instagram ili WhatsApp.

## Zašto su metapodaci važni u digitalnoj forenzici?

U digitalnoj forenzici slika može biti digitalni dokaz. Metapodaci mogu pomoći da se utvrdi kada je slika nastala, kojim uređajem je napravljena i da li je možda menjana. Zbog toga su korisni u rekonstrukciji događaja.

Važno je naglasiti da metapodaci nisu uvek dovoljni za konačan zaključak, ali mogu biti veoma koristan trag za dalju analizu.

## Kako alat radi?

Korisnik unosi putanju do jedne slike ili foldera sa slikama. Alat zatim prolazi kroz fajlove i proverava da li su podržani formati, kao što su JPG, JPEG, PNG, TIFF, WEBP i BMP.

Za svaku pronađenu sliku alat:

1. čita osnovne informacije o fajlu,
2. računa SHA-256 i MD5 hash vrednosti,
3. pokušava da izvuče EXIF metapodatke,
4. proverava da li postoje GPS koordinate,
5. proverava `Software` polje,
6. dodeljuje osnovni nivo rizika,
7. generiše izveštaje.

## Hash vrednosti

Alat računa SHA-256 i MD5 hash vrednosti. Hash služi za proveru integriteta fajla.

Ako se fajl promeni, čak i minimalno, promeniće se i njegova hash vrednost. Zbog toga se hash koristi u digitalnoj forenzici da bi se dokazalo da digitalni dokaz nije menjan tokom analize.

## EXIF analiza

Alat čita EXIF podatke i prikazuje najbitnije informacije kao što su:

- Make,
- Model,
- Software,
- DateTime,
- DateTimeOriginal,
- GPSInfo.

`Make` i `Model` mogu pokazati proizvođača i model uređaja, dok `DateTimeOriginal` može pokazati vreme kada je slika nastala prema EXIF podacima.

## GPS analiza

Ako slika sadrži GPS podatke, alat ih konvertuje u decimalni format i generiše Google Maps link. To može pokazati približnu lokaciju gde je slika nastala.

Važno je napomenuti da GPS podaci neće uvek postojati. Oni zavise od podešavanja uređaja, aplikacije kamere i načina na koji je slika kasnije deljena ili obrađivana.

## Procena rizika

Alat dodeljuje osnovni nivo rizika: nizak, srednji ili visok.

Na primer, veći rizik može biti ako slika sadrži GPS podatke, ako `Software` polje ukazuje da je slika obrađivana ili ako se razlikuju vreme nastanka i vreme izmene slike.

Ova procena nije konačan dokaz, već služi kao pomoćni indikator koji govori šta treba dodatno proveriti.

## Izveštaj

Na kraju alat generiše HTML, CSV i JSON izveštaj.

HTML izveštaj je najpogodniji za prezentaciju jer sadrži preglednu tabelu, statistiku, detalje za svaku sliku i forenzičke napomene.

CSV izveštaj je pogodan za tabelarni pregled, na primer u Excel-u, dok je JSON pogodan za dalju obradu podataka u drugim programima.

## Ograničenja

Alat ne može da vrati obrisane metapodatke. Ako su EXIF podaci uklonjeni, alat može samo da prijavi da ih nema.

Takođe, postojanje `Software` polja ne dokazuje automatski manipulaciju. Ono samo ukazuje da je slika možda prošla kroz neku aplikaciju ili editor.

## Zaključak

Ovaj alat pokazuje kako se pomoću Python-a mogu automatizovati osnovni koraci digitalne forenzike slika. Projekat je praktičan jer kombinuje analizu fajlova, metapodatke, hash vrednosti, GPS podatke i automatsko generisanje izveštaja.

Prednost alata je što ne menja originalne slike, već ih samo čita i pravi izveštaj, što je veoma važno u digitalnoj forenzici.
