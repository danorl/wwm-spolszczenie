# WWMPL — Podstawowa EN

Paczka do ręcznej instalacji w Where Winds Meet dla buildu `26886319`. Zawiera 311 465 zatwierdzonych wpisów. Pliki przeszły walidację po kompilacji.

## Instalacja

1. Zamknij grę i zachowaj kopie oryginalnych plików.
2. Pobierz oba fragmenty pliku głównego oraz pliki `translate_words_map_en__small` i `translate_words_map_en_diff`.
3. Połącz fragmenty w katalogu pobierania. W wierszu polecenia Windows uruchom

   ```cmd
   copy /b translate_words_map_en.001+translate_words_map_en.002 translate_words_map_en
   ```

4. Wgraj scalony `translate_words_map_en` oraz `translate_words_map_en__small` do `Package/HD/oversea/locale`.
5. Wgraj `translate_words_map_en_diff` do `LocalData/Patch/HD/oversea/locale`. W ustawieniach gry wybierz **English**.

## Sumy SHA-256

```text
a333670f79e672136517f39fab555c3e49af93889fd93fff27bac7440b6a6bb0  translate_words_map_en
e06500a7231ff66be17a568e717d4c236ea894ebcefc46f3c4f3919d9c81111b  translate_words_map_en__small
feb82bb2d3715a5bdb8210e631c91507622070a00ed681cf2b7dab281273d271  translate_words_map_en_diff
```
