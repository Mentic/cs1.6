# Fizica strafe-ului în CS 1.6

Explicație a mișcării în aer și pe sol în motorul GoldSrc (Half-Life / Counter-Strike 1.6), pe baza codului public de mișcare din HLSDK (`pm_shared.c`). Valorile numerice sunt pentru setările implicite: 100 FPS, `sv_airaccelerate 10`, `sv_accelerate 5`, `sv_friction 4`, `sv_gravity 800` și viteza maximă 250 (cuțit/pistol).

## 1. De ce poți câștiga viteză în aer

În aer jocul nu limitează viteza totală, ci doar **proiecția vitezei pe direcția tastelor apăsate**, la 30 de unități. Simplificat, la fiecare frame codul face:

```
wishdir   = direcția tastelor (W/A/S/D), raportată la unde te uiți
current   = viteza · wishdir                    // cât din viteză e deja pe direcția aceea
addspeed  = 30 - current                        // cât mai „are voie” să adauge
accel     = sv_airaccelerate * 250 * frametime  // 10 * 250 * 0.01 = 25 la 100 FPS
accel     = min(accel, addspeed)
viteza   += accel * wishdir
```

Dacă direcția tastelor e aproape perpendiculară pe direcția de zbor, proiecția e aproape 0. Atunci jocul adaugă viteză în fiecare frame. Fiind adăugată aproape perpendicular, viteza totală crește (Pitagora), iar repetat frame după frame ajungi peste 250.

## 2. Unghiul optim

Câștigul pe frame e maxim când `30 − v·cos θ = accel`, adică:

```
cos θ_optim = (30 − accel) / v
```

unde θ e unghiul dintre direcția de zbor și direcția tastelor. La 100 FPS și `sv_airaccelerate 10` (accel = 25), `cos θ = 5 / v`:

| Viteza (u/s) | Unghi optim | Câștig pe frame | Rotirea direcției de zbor pe frame |
|---|---|---|---|
| 250 | 88,85° | +1,74 u/s | 5,7° |
| 276 | 88,96° | +1,58 u/s | 5,2° |
| 300 | 89,05° | +1,46 u/s | 4,8° |
| 350 | 89,18° | +1,25 u/s | 4,1° |

Cu `sv_airaccelerate 100`, folosit pe multe servere de KZ, unghiul optim devine exact 90°.

Câștigul pe frame, în formă generală: `v_nou² = v² + 60·accel − accel²` (atunci când unghiul e optim și accel < 30).

**Consecința practică:** în aer se apasă **doar A sau doar D, fără W**. A singur înseamnă direcția tastelor la exact 90° stânga față de privire. Ca unghiul să fie ~89°, privirea trebuie să fie cu ~1° înaintea direcției de zbor și să se rotească odată cu ea. W în aer aduce direcția tastelor prea aproape de direcția de zbor: proiecția depășește 30 și câștigul devine zero.

## 3. Coordonarea mouse–taste (sync)

Fiecare frame de accelerare **rotește** și direcția de zbor spre partea tastei apăsate (ultima coloană din tabel). Ca unghiul să rămână optim, privirea trebuie să se rotească în același ritm:

| Rotirea mouse-ului | Efect |
|---|---|
| Prea lentă | Direcția de zbor „ajunge din urmă” privirea, unghiul scade, iar câștigul se oprește. |
| Prea rapidă | Unghiul trece de 90°: o parte din accelerare e împotriva mișcării, deci frânezi. |
| Exactă | Câștig maxim. |

Regula de bază: **A + mouse spre stânga, D + mouse spre dreapta**, cu schimbarea tastei exact în momentul în care se schimbă sensul mouse-ului.

Greșeli care costă viteză:
- A și D apăsate deodată: se anulează, iar câștigul e zero;
- nicio tastă apăsată: frame-uri pierdute;
- tasta pe o parte și mouse-ul pe cealaltă: frânare.

**Sync %**, afișat de pluginurile de KZ, e procentul de frame-uri în care viteza a crescut.

Strafe-ul perfect matematic cere o rotire de ~5°/frame, adică ~500°/s la 100 FPS, ținută constant. Un om nu poate face asta. De aceea jucătorii folosesc **mai multe strafe-uri scurte** (de obicei 4–7 la un longjump): fiecare cere mai puțină rotire, iar alternanța stânga/dreapta păstrează traiectoria aproape dreaptă.

## 4. Prestrafe (pe sol, înainte de săritură)

Pe sol se aplică alte reguli:
- frecare: aproximativ 4% din viteză pe frame (`sv_friction 4`);
- accelerare cu limita de 250 în loc de 30 (`accel = 5 · 250 · 0,01 = 12,5` pe frame).

Optimul are aceeași formă, `cos θ = (250 − 12,5) / v`, adică ~30° la viteza maximă. Practic: **W + A** (sau W + D) și rotirea mouse-ului, ca direcția tastelor să rămână la ~30° de direcția de mers. Viteza crește până când câștigul din accelerare egalează frecarea: în jur de **276–279 u/s**, în loc de 250.

## 5. Săritura și aterizarea

- **Impulsul de săritură:** √(2 · 800 · 45) ≈ 268 u/s în sus, deci ~0,67 s în aer pe teren plat.
- **Momentul săriturii:** în frame-ul în care viteza de prestrafe e maximă. După săritură se eliberează W.
- **Duck spre final:** ghemuirea în aer ridică picioarele cu ~18 unități. Aterizezi puțin mai târziu, deci zbori mai mult și câștigi distanță.
- **FPS:** la FPS mai mare, accelerarea totală pe secundă crește ușor (`fps · (60·accel − accel²)`, cu `accel = 2500 / fps`). De aceea serverele competitive limitează FPS-ul la 100.

## 6. Rezumat: longjump-ul optim

1. Runup cu W.
2. Prestrafe cu W + A/D și rotirea mouse-ului, până la ~276+ u/s.
3. Săritura în frame-ul cu viteza maximă, apoi eliberarea lui W.
4. 4–7 strafe-uri: A + stânga, D + dreapta, cu schimbare sincronizată și rotire la ritmul care ține unghiul la ~89°.
5. Duck spre final.

## 7. Semnale utile pentru detecție (anticheat)

Comparat cu un jucător uman, un strafe automatizat lasă de obicei urme statistice:

- **sync aproape 100%** pe multe sărituri la rând;
- **unghi față de optim aproape constant** de la un frame la altul, fără zgomotul natural al mâinii;
- **rotire a privirii foarte regulată**: pași de mouse identici, frecvență fixă;
- **schimbarea tastei și a sensului mouse-ului în exact același tick**, în mod repetat;
- **timpi ficși** între strafe-uri, între săritură și primul strafe sau între impulsurile de duck;
- **lipsa suprapunerilor și a pauzelor** dintre A și D, care la oameni apar frecvent.

Detecția se poate construi pe date de mișcare înregistrate per tick (unghiuri de vedere, taste, viteză), cu praguri statistice sau cu un clasificator.
