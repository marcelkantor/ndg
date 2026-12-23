# IONIQ 5 EU 260820 — NDG krok po kroku

**Od fabrycznego auta, przez ERIS, do w pełni działającego NDG.**

Ten fork to sprawdzona na realnym aucie wersja [NDG](https://github.com/cohaolain/ndg) dla **Hyundai IONIQ 5, wersja europejska, RWD, Long Range 77,4 kWh**, z głowicą **`NEAE.S5BLC.AEU`** i oprogramowaniem **`NE_E.EUR.S5W_L.001.001.260820`**. Jeśli masz inną wersję, inny rocznik lub inne auto — **zatrzymaj się tutaj**. Nie instaluj tej paczki „na próbę”.

> ⚠️ **To nie jest oficjalne wydanie Hyundai/Kia/LG ani NDG.** Modyfikacja głowicy może wpłynąć na gwarancję albo uszkodzić system. Rób to świadomie, na parkingu, z działającym zasilaniem i zapasowym nośnikiem. Autorzy nie ponoszą odpowiedzialności za szkody. Ten poradnik opisuje dokładnie to, co zostało zainstalowane i sprawdzone na jednym IONIQ 5 260820.

## Co dostajesz

Po przejściu wszystkich kroków na Twoim IONIQ 5 działają:

- **bezprzewodowe Android Auto** — bez kabla USB, bez huba, bez rozbierania deski;
- **profil IONIQ 5 w Google Maps** — zasięg, bateria na przyjazd, planowanie ładowania z krzywą DC;
- **strzałki nawigacji Google Maps na HUD** (head-up display);
- **automatyczne podgrzewanie baterii z Google Maps** — po wyznaczeniu trasy do prawdziwej ładowarki, z automatycznym wyłączeniem po anulowaniu trasy;
- **ręczny preconditioning** z ekranu NDG;
- **N Sound** — wirtualny dźwięk silnika, domyślnie **wyłączony**, uruchamiany ręcznie z menu.

**Wersja codzienna: [`NDG-260820-daily-v14.zip`](https://github.com/marcelkantor/ndg/releases/latest/download/NDG-260820-daily-v14.zip)**  
SHA-256: `6bbe514923d933b0e1077ca72dbc28958774b8a1cfc6305544738d20361e8409`

Wersja daily ma wyłączone narzędzia deweloperskie i zapis diagnostyczny. N Sound nie odzywa się sam. Funkcje EV, bezprzewodowe AA, HUD i preconditioning są gotowe do użytku.

---

## Zanim cokolwiek zrobisz

1. **Sprawdź wersję auta.** W aucie: **Ustawienia → Ogólne → Informacje o wersji** (nazwy mogą się nieznacznie różnić). Zawartość musi wskazywać `NE_E.EUR.S5W_L.001.001.260820` (S5W_L), a głowica `NEAE.S5BLC.AEU`. Inny numer = **nie kontynuuj**.
2. Możesz też użyć oficjalnego [Gen5W Quick Check](https://gen5w-check.jailbreak.guide/). Twoje auto ma **original / legacy updater** → właściwym jailbreakiem jest **ERIS**. SINON jest dla innych (UNECE) głowic.
3. **Nie aktualizuj oficjalnego oprogramowania** w trakcie ani po instalacji, dopóki nie przeczytasz ostrzeżeń ERIS. Oficjalny OTA może usunąć root, a ponowna instalacja może być niemożliwa.
4. Potrzebujesz: parkingu, działającego auta z zasilaniem, komputera z rozpakowaniem ZIP, **dwóch czystych nośników USB** (FAT32 lub exFAT). Jeden na ERIS, drugi na NDG — może być ten sam po wgraniu ERIS, ale dla laika osobne są bezpieczniejsze.
5. Używaj **portu danych USB** w aucie, nie tylko ładowania.

### Co z NoDis?

W publicznych, oficjalnych materiałach ERIS, NDG i Gen5W Quick Check **nie ma jailbreaka o nazwie „NoDis”** dla tej głowicy i nie zgaduję jego poleceń. Ten poradnik prowadzi od auta bez modyfikacji przez jedyną zweryfikowaną na Twojej głowicy drogę: **ERIS**.

- Jeśli masz już zainstalowany inny root/launcher i **potrafi on uruchomić `payload.sh` z katalogu głównego USB jako root** (tak jak ERIS/SINON), możesz pominąć instalację ERIS i przejść do „Pobierz NDG”.
- Jeśli „NoDis” jest osobnym programem, linkiem lub nazwą z jakiegoś forum — otwórz issue w tym forku z linkiem/screenshotem. Nie mieszaj nieznanych jailbreaków „na wszelki wypadek”.

---

## Krok 1 — zainstaluj ERIS

ERIS to mały, oficjalny jailbreak: daje możliwość uruchamiania `payload.sh` z USB jako root. **Nie dodaje sam z siebie żadnych funkcji auta.** NDG jest osobnym dodatkiem.

### Pobierz

- Strona wydań: [ERIS v1.0.0](https://gitlab.com/lu.cy/eris/-/releases/v1.0.0)
- Potrzebujesz **tylko pliku `VarUpgrade`** z release. Gotowy plik jest już zaszyfrowany — **nie potrzebujesz klucza TE2**, nie buduj nic samodzielnie.
- Oficjalna suma: `VarUpgrade` SHA-256 = `f57b61d5955966dda9908176147e0ede93b9df67bb819aa2015b2f118376cf1a`.

### Przygotuj pierwszy nośnik

1. Weź pusty nośnik USB i sformatuj go jako FAT32 lub exFAT.
2. Skopiuj **sam plik `VarUpgrade`** do katalogu głównego USB. Nazwa dokładnie taka; nie zmieniaj jej, nie pakuj w ZIP i nie wkładaj do podfolderu.

### Instalacja w aucie

1. Zaparkuj w bezpiecznym miejscu i uruchom auto.
2. Włóż nośnik do portu danych. Po chwili powinien pojawić się komunikat **`Install ERIS?`**.
3. Wybierz **Yes** i zostaw nośnik w aucie do momentu, gdy system się zrestartuje.
4. Po restarcie sprawdź **Ustawienia → Ogólne → Informacje o wersji**. Na dole powinien pojawić się wiersz **ERIS** — to oznacza sukces.

Jeśli okno się nie pojawiło: sprawdź, czy `VarUpgrade` jest w katalogu głównym właściwego nośnika i portu; odczekaj 5–10 s; możesz wyjąć i włożyć nośnik ponownie. Pełna oficjalna instrukcja: [ERIS Installation](https://gitlab.com/lu.cy/eris/-/wikis/Installation), problemy: [Troubleshooting](https://gitlab.com/lu.cy/eris/-/wikis/Troubleshooting). **Nie kontynuuj, jeśli nie widzisz wiersza ERIS.**

ERIS zostaje w systemie. Do NDG nie potrzebujesz ponownie wgrywać `VarUpgrade` ani uninstallera.

---

## Krok 2 — pobierz i rozpakuj NDG na drugi nośnik

1. Weź drugi czysty nośnik FAT32/exFAT (albo wyczyść pierwszy po tym, jak ERIS jest już zainstalowany i potwierdzony).
2. Pobierz **[NDG-260820-daily-v14.zip](https://github.com/marcelkantor/ndg/releases/latest/download/NDG-260820-daily-v14.zip)** z sekcji **Releases** tego forka.
3. Sprawdź sumę SHA-256 pliku ZIP (Windows PowerShell: `Get-FileHash .\NDG-260820-daily-v14.zip`):
   `6bbe514923d933b0e1077ca72dbc28958774b8a1cfc6305544738d20361e8409`
4. **Rozpakuj całą zawartość ZIP-a bezpośrednio do katalogu głównego nośnika.** Na końcu w katalogu głównym USB muszą być m.in. `payload.sh`, `ndg_runner.sh`, foldery `bin/`, `modules/` i plik `ZACZNIJ-TUTAJ-NDG-IONIQ5.txt`. **Nie zostawiaj tego w podfolderze** typu `NDG-260820-daily-v14\...`.

Nie ściągaj zwykłego NDG z upstreamu jako zamiennika: oryginalny projekt nie ma jeszcze pełnego portu dla 260820. To wydanie w tym forku zawiera potrzebne porty i jest tym, które zostało sprawdzone.

---

## Krok 3 — pierwsze uruchomienie

1. Zaparkowane auto włącz w **READY**. Wsuń nośnik NDG do portu danych. ERIS sam uruchomi `payload.sh` przy starcie lub włożeniu nośnika.
2. Poczekaj kilkadziesiąt sekund. Po wejściu w **Ustawienia** w prawym górnym rogu powinien być kafelek **NDG**. Otwórz go.
3. Telefon: zostaw włączone **Bluetooth i Wi-Fi**; musi być wcześniej sparowany z autem przez Bluetooth. Włącz bezprzewodowe Android Auto w telefonie. NDG ma podnieść swój hotspot i połączyć telefon samo — **nie podłączaj kabla i nie wpisuj hasła Wi-Fi ręcznie**. Pierwsze połączenie może zająć minutę lub kilka.
4. W ustawieniach EV auta włącz **Battery conditioning mode / tryb warunkowania baterii**. Bez tego auto nie uruchomi podgrzewania z nawigacji. W NDG ta funkcja jest już włączona.
5. Zacznij od sprawdzenia na postoju: bezprzewodowe AA, ekran EV w Maps, strzałki HUD na krótkiej trasie. Po zakończeniu wyłącz auto, poczekaj na pełne zgaśnięcie ekranu i dopiero wtedy wyjmij nośnik.

### Szybki test, czy wszystko działa

| Funkcja | Jak sprawdzić | Oczekiwany efekt |
|---|---|---|
| Bezprzewodowe AA | Telefon z BT+Wi-Fi, bez kabla | Ekran Android Auto łączy się sam; w `logs/<czas>/aa_session.log` jest `wl=connected` |
| EV-model w Maps | Otwórz Maps z poziomu AA | Auto/EV z baterią; profil `IONIQ 5 Long Range (77.4 kWh)` |
| Strzałki na HUD | Ustaw trasę ze skrętem w Maps | Strzałki i odległości na wyświetlaczu head-up |
| Preconditioning z Maps | Trasa do **prawdziwej ładowarki** (nie zwykłego celu) | Grzałka startuje po ok. minucie; zanika po anulowaniu trasy |
| N Sound (opcjonalnie) | NDG → N Sound → **Start**, najlepiej z muzyką AA/Bluetooth | Syntezowany dźwięk razem z muzyką; radio FM pozostaje słyszalne, ale bez syntezatora |

---

## Jak się codziennie używa i jak wyłączyć

- **Uruchamianie:** auto w READY + nośnik NDG w porcie danych. NDG potrzebuje zwykle kilkudziesięciu sekund. Bezprzewodowe AA łączy się samo.
- **Zatrzymanie:** wyłącz auto, poczekaj aż zgaśnie ekran, wyjmij nośnik. Po restarcie bez nośnika auto jest fabryczne — NDG działa tylko z RAM. **ERIS zostaje zainstalowany** (to jego normalne działanie).
- **N Sound:** w v14 domyślnie się nie włącza. Wejdź w NDG → N Sound → Start/Stop, gdy chcesz. Głośność 80 i profil I5 turbo możesz zmienić na stronie. Działa z muzyką z AA/Bluetooth/USB. Z radiem FM nie zagra (tuner ma osobną ścieżkę audio), ale samo radio działa normalnie.
- **Preconditioning:** włączony automatycznie dla tras do ładowarek. Grzałka to prawdziwe pobieranie energii z baterii — testuj świadomie na postoju z nadzorem. Ręczny timer jest na stronie Preconditioning. Jeśli chcesz wyłączyć automat: NDG Settings → `AA_PRECOND=0`.
- **Ustawienia:** są na nośniku w `ndg-settings.conf`. Możesz je zmieniać w ekranie NDG Settings; nie edytuj ich ręcznie, jeśli nie wiesz co robisz.

---

## Gdy coś nie działa

- **Brak kafelka NDG:** sprawdź, czy ERIS jest na liście wersji, czy `payload.sh` i foldery są w katalogu głównym, czy nośnik jest FAT32/exFAT. Zajrzyj do `logs/<czas>/session.log` oraz `ERIS.log` na nośniku. Odłącz i włóż nośnik ponownie lub zrestartuj auto.
- **Bezprzewodowe AA nie łączy się:** upewnij się, że telefon jest sparowany z autem przez BT, ma włączone Wi-Fi i bezprzewodowe Android Auto. W ustawieniach telefonu zapomnij zapisaną sieć hotspotu i nie wpisuj hasła ręcznie. Pierwszy start z `AA_FAST_START=0` bywa wolny. W NDG Settings upewnij się, że `AA_WIRELESS_AUTO=1`.
- **Brak strzałek na HUD:** upewnij się, że w NDG jest `AA_CLUSTER_TBT=1`, `TRY_3D_CAN=1`, a w Maps masz aktywną nawigację. `AA_NAVI_MUTE` zostaw `0` — dla tej AppNavi nie jest jeszcze przeniesione.
- **Brak podgrzewania z Maps:** sprawdź, że cel jest prawdziwą ładowarką, a w aucie **Battery conditioning mode = ON**. W NDG ma być `AA_PRECOND=1`. Ręczny timer pozwala odróżnić usterkę auta od trasy.
- **Brak dźwięku N Sound:** NDG → N Sound → Start lub Test tone. Do słuchania z muzyką uruchom AA Music/Bluetooth. Radio FM nie jest nośnikiem, spod którego head unit odtwarza syntezator.
- **Nie wyjmuj nośnika w trakcie zapisu.** Jeżeli nośnik zgłosi błędy FAT32 po niespodziewanym wyjęciu, zabezpiecz logi na komputerze i napraw nośnik (np. `chkdsk D: /f` w Windows). Nie formatuj, jeśli najpierw nie skopiowałeś logów.

**Nie udostępniaj publicznie całych logów bez przejrzenia.** Mogą zawierać nazwy telefonów, adresy, ścieżki/teksty nawigacji albo ulotne dane hotspotu. `LOG_RAW=0` ogranicza wrażliwe dane, ale nie zastępuje przeglądu.

---

## Zakres, granice i wersja techniczna

Sprawdzone na aucie w dniach 22–23.12.2026:

- EV-model i profil 77,4 kWh — ramka 2466 B, bieżące SoC z CAN, krzywa ładowania; **dokładność zasięgu/czasy ładowania nie były jeszcze kalibrowane** na prawdziwych trasach;
- bezprzewodowe AA — zalogowane SPP → hotspot → TCP `:5288` i sesja `wireless/connected`;
- HUD — setki zaakceptowanych ramek tłumaczonych na format 3D-High;
- N Sound — działa z AA/Bluetooth, bez radia; w v13 wybrano `NSOUND_MIX=0` (media mix);
- preconditioning — potwierdzony **surowym CAN**: tryb 2, grzałka 4,0–4,8 kW. Ręczny DC działał po ok. 66 s od startu; automat z Maps do ładowarki 350 kW włączył 4,1–4,7 kW i wyłączył w ~0,4 s po anulowaniu trasy;
- `AA_NAVI_MUTE` — nieobsługiwany dla tej AppNavi (`build-id 0c093096…`), pozostaje 0;
- CarPlay wymaga iPhone’a i nie był testowany; power widget nie obsługuje GUI ECO 3.0.

**Kod i pełna dokumentacja techniczna:** gałąź [`feat/ioniq5-eu-260820-ev`](https://github.com/marcelkantor/ndg/tree/feat/ioniq5-eu-260820-ev). Zacznij od [README technicznego](https://github.com/marcelkantor/ndg/blob/feat/ioniq5-eu-260820-ev/research/ioniq5-eu-260820/README.md), [macierzy funkcji](https://github.com/marcelkantor/ndg/blob/feat/ioniq5-eu-260820-ev/research/ioniq5-eu-260820/FEATURE-MATRIX.md) i [walidacji v13](https://github.com/marcelkantor/ndg/blob/feat/ioniq5-eu-260820-ev/research/ioniq5-eu-260820/VALIDATION-V13-20261223.md). Paczki testowe historyczne (v5–v13) nie są potrzebne do codziennego użytku.

**Podziękowania:** [cohaolain/ndg](https://github.com/cohaolain/ndg), [h7io](https://github.com/h7io/ndg) (PR #13 — natywne AA/vbtd), [ERIS](https://gitlab.com/lu.cy/eris), [Open-HMG/projection-ev-routing](https://github.com/Open-HMG/projection-ev-routing) (dane profilu IONIQ 5). Pełna oryginalna dokumentacja projektu NDG: [README-UPSTREAM.md](README-UPSTREAM.md).
