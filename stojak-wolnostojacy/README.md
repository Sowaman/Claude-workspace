# Wiatrak wolnostojący: stojak na gry

![W pokoju gracza, wizualizacja](rendery/pokoj_1_wieczor.jpg)

Stojak na płyty z grami, który stoi sam na biurku, komodzie albo szafce RTV. Składa się bez śrub i kleju.
Cztery identyczne moduły spinają zamki i środkowy klucz, a nóżki odchylają całość o 5° do tyłu.

| | |
|---|---|
| Pojemność | **44 gry PS3/PS4/PS5/Xbox One/Series**, jeśli pudełka mają do 14 mm (40 przy 15 mm), albo **60 na Switcha**; można mieszać |
| Wymiary | ok. 343 szer. × 360 wys. × 183 gł. mm, z nóżkami |
| Komora | 173 × 156 mm |
| Nie pasuje do | pudełek 190 mm (PS2, Xbox 360, Wii, DVD) |

![Zbliżenie](rendery/pokoj_2_zblizenie.jpg)

![Biała wersja za dnia](rendery/pokoj_3_dzien.jpg)

To wizualizacje, nie zdjęcia. Tytuły i grafiki gier są zmyślone.

![Z boku](rendery/03_bok.jpg)

## Pliki
| Plik w `stl/` | Sztuk | Filament | Czas |
|---|---|---|---|
| `00_test_spasowania` (**najpierw to!**) | 1 | ok. 8 g | ok. 0,4 h |
| `01_modul_x4` | 4 | ok. 197 g/szt. | ok. 6 h/szt. |
| `02_klucz_x1` | 1 | ok. 21 g | ok. 1,6 h |
| `03_listwa_oporowa_x4` | 4 | ok. 8 g/szt. | ok. 0,3 h/szt. |
| `04_nozka_x3` | 3 | ok. 22 g/szt. | ok. 1 h/szt. |

**Razem ok. 910 g i 30 h.** To wynik z PrusaSlicera z przybliżonymi prędkościami, nie z profilu P2S. Bambu Studio pokaże dokładniej.

## Druk na Bambu P2S (PETG)
- **Ułożenie:** nie obracaj plików. Jeden moduł na płytę, bez podpór.
- **Moduły i nóżki:** warstwa 0,2 mm, 2 ścianki, 10% gyroid, 4 warstwy góra/dół.
- **Klucz i listwy:** 3 ścianki, 15% gyroid. Kluczowi daj brim, bo jest wysoki i wąski.
- **Płyta:** teksturowana PEI, wtedy przód wychodzi matowy. Filament wysusz.
- **Kolorowy przód:** zmiana filamentu na wysokości **3,0 mm** (od warstwy 16).
- **Czarny + zielony:** ok. 750 g czarnego i 155 g zielonego.

![Kolory](rendery/04_kolory.jpg)

## Zanim wydrukujesz całość
1. **Zmierz stos 11 gier na Xboxa.** Do 155 mm jest dobrze. Jeśli wyjdzie więcej, wejdzie 10 na komorę albo zwiększ `B` w `src/model.py`.
2. **Zmierz wysokość pudełka.** Komora ma 173 mm.
3. **Wydrukuj test spasowania.** Zamek i klucz mają wchodzić ręką, bez młotka. Za ciasno: `C = 0.2`. Za luźno: `C = 0.1`.

Po zmianie parametru uruchom `python src/model.py`, a potem `python src/sprawdz.py`.

## Co jest sprawdzone, a co nie
**Sprawdzone w komputerze:** siatki są szczelne, części nie nachodzą na siebie po złożeniu ani przy wsuwaniu, zamki same trzymają sąsiednie moduły, pudełka mieszczą się w komorach, slicer tnie wszystkie części.

**Policzone w przybliżeniu** (gra 120 g, pusty stojak 1 kg):
- pełny stojak przewróci do przodu dopiero ok. 1,6 kg siły na samej górze, pusty ok. 0,3 kg,
- najgorszy przypadek to gry tylko u góry i wyciąganie dolnej ze stosu: potrzeba ok. 0,75 kg siły, a przewraca ok. 1,1 kg,
- półka z 11 grami ugnie się o ok. 1 mm, po dłuższym czasie być może o 2 mm.

**Niesprawdzone:** nic jeszcze nie zostało wydrukowane. Nie liczyłem dokładnie, jak bardzo stojak buja się na boki. Przed sprzedażą obciąż go na tydzień i popchnij z boku.

**Bezpieczeństwo:** wypełniaj od dołu, naklej gumowe podkładki pod nóżki i nie przenoś stojaka z grami. Przy małych dzieciach postaw go poza ich zasięgiem.

Montaż: [INSTRUKCJA.md](INSTRUKCJA.md). Wersja do szafki: [stojak-kallax](../stojak-kallax/README.md).
