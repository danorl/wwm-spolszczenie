# Where Winds Meet — instalator spolszczenia WWMPL

Ta gałąź testowa korzysta z [launchera Arimy 2.3.2](https://github.com/arimacold/wwm-spolszczenie/tree/8041f60143342b4698f08ecee686143397990414/wwm_installer). Katalog paczek WWMPL jest w `files/editions.json` na głównej gałęzi forka. Wybór **Podstawowa + EN** pobiera tłumaczenie dla buildu gry **26886319**, scala plik główny i sprawdza jego sumę SHA-256. Wersja podstawowa obejmuje dialogi, narrację i cele zadań. Wersja rozszerzona obejmuje także elementy interfejsu, nazwy i opisy.

1. Pobierz i uruchom [testowy Instalator-WWMPL.exe](https://raw.githubusercontent.com/danorl/wwm-spolszczenie/refs/heads/launcher/arima-2.3.2/Instalator/Instalator-WWMPL.exe).
2. Wybierz platformę, język gry do zastąpienia oraz wersję **Podstawowa** lub **Rozszerzona**. Wskaż główny folder gry, jeśli instalator go nie wykrył.
3. Zamknij grę i kliknij **ZAINSTALUJ / AKTUALIZUJ**.
4. Kliknij **URUCHOM GRĘ (PL)** i zaczekaj na komunikat instalatora. W ustawieniach gry wybierz **English** dla EN lub **Deutsch** dla DE.

Aby zmienić wersję, zamknij grę, wybierz drugi wariant i kliknij **ZAINSTALUJ / AKTUALIZUJ**.

Instalator odczytuje zapis instalacji i kopie zapasowe zapisane przez wcześniejszy WWMPL. Przy problemie z uruchomieniem otwórz logi z ikony w stopce okna.

## Paczki do ręcznego wgrania (EN)

- [Podstawowa EN dla buildu 26886319 — 311 465 zatwierdzonych wpisów](files/build-26886319/podstawowa-en/)
- [Podstawowa 2.4-2026-11-22 — 256 635 zatwierdzonych wpisów](https://github.com/danorl/wwm-spolszczenie/releases/download/v2.4-2026-11-22/WWMPL-2.4-Podstawowa-pliki-gry.zip)
- [Rozszerzona — 875 948 zatwierdzonych wpisów](https://github.com/danorl/wwm-spolszczenie/releases/download/v2.4-2026-11-22/WWMPL-2.4-Rozszerzona-pliki-gry.zip)

Pliki `translate_words_map_en` i `translate_words_map_en__small` wgraj do `Package/HD/oversea/locale`. Plik `translate_words_map_en_diff` wgraj do `LocalData/Patch/HD/oversea/locale`. Zachowaj kopie oryginałów. Gra może odtworzyć plik różnicowy przy starcie, dlatego przy automatycznej podmianie użyj instalatora.

**PRZYWRÓĆ ORYGINALNE TŁUMACZENIE** przywraca pliki wybranego języka z kopii w folderze `Spolszczenie_Data/WWMPL` wewnątrz katalogu gry. Po przerwaniu operacji otwórz ponownie instalator i wskaż ten sam katalog gry, aby odzyskać pliki. Przy niezgodnej wersji plików użyj funkcji weryfikacji plików gry w Steam lub w launcherze.

## Uruchomienie ze źródeł

Na Windows z Pythonem 3.11 lub nowszym użyj poniższych poleceń.

```powershell
python -m pip install -r wwm_installer/requirements.txt
python wwm_installer/main.py
```

Testowy plik EXE można zbudować poleceniem `python -m PyInstaller wwm_installer/WWMPL.spec` po zainstalowaniu PyInstaller.

Instalator bazuje na [projekcie Arimy](https://github.com/arimacold/wwm-spolszczenie). [Wsparcie autora instalatora](https://buycoffee.to/arima).
