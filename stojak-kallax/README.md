# Wiatrak: wkładka na gry do IKEA KALLAX

![W szafce](rendery/01_w_szafce.jpg)

Wkładka na płyty z grami do jednej kostki KALLAX. Składa się bez śrub i kleju, a do szafki po prostu ją wsuwasz.
Cztery identyczne moduły spina jeden środkowy klucz.

**Dlaczego wiatrak?** Pudełko PS/Xbox ma 171,5 mm wysokości, więc dwa piętra (343 mm) nie mieszczą się w kostce (ok. 336 mm).
Gdy komory stoją na przemian pionowo i poziomo, mieszczą się cztery i widać wszystkie grzbiety.

| | |
|---|---|
| Pojemność | **40 gier PS3/PS4/PS5/Xbox One/Series** albo **60 na Switcha** (15 na komorę), można mieszać |
| Rozmiar wkładki | 333,4 × 333,4 × 130 mm, z kołnierzem 348,4 mm |
| Komora | 173 × 151,6 mm |
| Nie pasuje do | pudełek 190 mm (PS2, Xbox 360, Wii, DVD), kostek z drzwiczkami |

Gry wystają 15 mm przed wkładkę, żeby było za co złapać. Kołnierz opiera się o przód szafki, więc wkładka nie wpadnie w głąb.

## Pliki
| Plik w `stl/` | Sztuk | Filament | Czas |
|---|---|---|---|
| `00_test_spasowania` (**najpierw to!**) | 1 | ok. 10 g | ok. 0,5 h |
| `01_modul_x4` | 4 | ok. 170 g/szt. | ok. 6,5 h/szt. |
| `02_klucz_x1` | 1 | ok. 25 g | ok. 1,3 h |
| `03_listwa_oporowa_x4` | 4 | ok. 8 g/szt. | ok. 0,3 h/szt. |

**Razem ok. 730 g i 28 h.** To wynik z PrusaSlicera z przybliżonymi prędkościami, nie z profilu P2S. Bambu Studio pokaże dokładniej.
`step/` to te same części do edycji w CAD, a `src/model.py` to model z parametrami na górze pliku.

## Druk na Bambu P2S (PETG)
- **Ułożenie:** pliki są już dobrze ustawione, nie obracaj. Jeden moduł na płytę.
- **Podpory:** wyłączone.
- **Warstwa** 0,2 mm, **2 ścianki, 15% gyroid**. Dla klucza i listew 3 ścianki.
- **Płyta:** teksturowana PEI, wtedy przód wychodzi matowy. Klucz jest wysoki i wąski, więc daj mu brim.
- **Filament:** wysusz przed drukiem.

### Kolory z tego, co masz
![Kolory](rendery/04_kolory.jpg)
- **Kolorowy przód:** w Bambu Studio dodaj zmianę filamentu na wysokości **3,0 mm** (od warstwy 16). To jedna zmiana na moduł, więc AMS prawie nic nie marnuje.
- **Czarny + zielony:** ok. 610 g czarnego i 120 g zielonego (moje oszacowanie).
- **Dwie marki PETG w jednym module:** na próbę wydrukuj obok siebie test spasowania z taką samą zmianą koloru i spróbuj rozerwać warstwy w miejscu zmiany.

## Zanim wydrukujesz całość
1. **Zmierz otwór swojego KALLAX-a** w kilku miejscach. Potrzeba co najmniej 334 mm. Jeśli masz mniej, zmień `OTWOR` w `src/model.py`.
2. **Zmierz 10 gier na Xboxa w stosie.** Do 150 mm jest dobrze.
3. **Wydrukuj test spasowania.** Klucz ma wejść na szynę ręką, a puzzel w gniazdo. Za ciasno: `C = 0.2`. Za luźno: `C = 0.1`.

Po zmianie parametru uruchom `python src/model.py`, a potem `python src/sprawdz.py`.

## Co jest sprawdzone, a co nie
**Sprawdzone w komputerze:** siatki są szczelne, części nie nachodzą na siebie po złożeniu ani przy wsuwaniu, klucz i puzzle blokują moduły na boki, pudełka mieszczą się w komorach, slicer tnie wszystkie części.

**Policzone w przybliżeniu:** półka z 11 grami (1,3 kg) ugnie się o ok. 1 mm, po dłuższym czasie być może o 2 mm.

**Niesprawdzone:** nic jeszcze nie zostało wydrukowane. Wymiary szafki i pudełek pochodzą z internetu, a źródła podają grubość pudełek od 12 do 15 mm. Przed sprzedażą obciąż wkładkę na tydzień.

**Do oferty:** pisz „pasuje do KALLAX”, bez logo IKEA i konsol.

Montaż: [INSTRUKCJA.md](INSTRUKCJA.md)

## Źródła wymiarów
- KALLAX: [wymiary kostki 33,6 × 33,6 cm](https://www.roombyzora.com/blogs/news/kallax-cube-dimensions), [głębokość 39 cm i 33,5 cm w innym pomiarze](https://furnica.com/blogs/guides/ikea-kallax-measurements-hardware-upgrade-guide)
- Pudełka: [CoverStitch](https://coverstitch.io/dimensions.html), [Slabbed](https://slabbed.studio/en-li/blogs/news/video-game-case-sizes-ps5-ps4-xbox-nintendo-switch), [Wikipedia](https://en.wikipedia.org/wiki/Keep_case)
