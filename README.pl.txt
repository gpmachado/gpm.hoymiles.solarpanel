Monitoruj swoje mikrofalowniki Hoymiles w sieci lokalnej — bez konta w chmurze i bez zależności od internetu.

Aplikacja łączy się bezpośrednio z Hoymiles DTU na porcie TCP 10081, korzystając z biblioteki open source hoymiles-wifi, i odczytuje go co 60 sekund (z możliwością zmiany, minimum 35 s).

OBSŁUGIWANY SPRZĘT
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (szyfrowany) i DTU-W100
- Mikrofalowniki serii HMS podłączone do jednego z tych DTU
- Falowniki hybrydowe (HYT / HYS): eksperymentalnie
- Nieobsługiwane: bramka HiOne / DTS-WL-G3 (brak protokołu lokalnego)

DOSTĘPNE DANE
- Moc, napięcie, prąd, częstotliwość AC i temperatura
- Moc, napięcie i prąd każdego panelu, opcjonalnie z energią dzienną na panel
- Energia dzienna i całkowita
- Opcjonalny współczynnik mocy (%) na podstawie mocy nominalnej
- Stan naładowania i moc baterii (systemy hybrydowe)
- Ostrzeżenia dziś: ile ostrzeżeń falownik zapisał dzisiaj

HOMEY ENERGY
Energia całkowita trafia do Homey Energy jako produkcja solarna i nigdy nie spada przez błędny odczyt DTU.

FLOW
Wyzwalacze dla rozpoczęcia/zakończenia produkcji solarnej, aktualizacji danych dziennych, aktualizacji danych falownika i panelu, który przestał produkować, a także warunek aktywnej produkcji.

KONFIGURACJA
1. Dodaj nowe urządzenie i wybierz Hoymiles DTU
2. Wpisz adres IP DTU lub pozwól aplikacji przeszukać sieć
3. Liczba paneli, typ falownika i szyfrowanie są wykrywane automatycznie

WYMAGANIA
- Homey Pro (firmware 13.0 lub nowszy)
- Hoymiles DTU w tej samej sieci lokalnej, port TCP 10081 dostępny z Homey
- Zalecany stały adres IP dla DTU (statyczny lub zarezerwowany w DHCP)

Niezwiązane z Hoymiles. Oparte na hoymiles-wifi (licencja MIT).
