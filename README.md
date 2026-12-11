# CS 1.6 strafe pentru Linux

Aplicația alternează A/D și deplasarea orizontală a mouse-ului cât timp ții apăsat Mouse4. Tu controlezi elanul și săritura. Ritmul este fix, iar distanța depinde de sensibilitate și de fizica serverului.

## Instalare pe Debian sau Ubuntu

    sudo apt install python3-evdev
    sudo modprobe uinput
    ls -l /dev/input/by-id/

Din directorul proiectului, înlocuiește calea din exemplu cu intrarea propriului mouse care se termină în „-event-mouse”.

    sudo /usr/bin/python3 strafe.py /dev/input/by-id/usb-EXEMPLU-event-mouse

## Utilizare

1. Intră pe serverul local cu A și D configurate pentru deplasare laterală.
2. Ia elan cu W, sari, eliberează W și ține Mouse4 apăsat în aer.
3. Eliberează Mouse4 ca să reiei controlul. Scriptul citește butonul global, inclusiv pe desktop.
4. Oprește scriptul cu Ctrl+C în terminal.

Poți adăuga opțiunea `--step 1` pentru viraje mai lente sau `--step 3` pentru viraje mai rapide. Scriptul are nevoie de acces la dispozitivul fizic și la /dev/uinput.

## Long-jump cu viraje manuale

Adaugă `--follow-mouse` la comanda obișnuită. Ia elan, sari, eliberează W și ține Mouse4 cât virezi. Mișcarea fizică spre stânga selectează A, iar cea spre dreapta selectează D. Tu alegi amplitudinea și ritmul fiecărui viraj. După aproximativ 40 ms de repaus orizontal sau la eliberarea Mouse4, aplicația eliberează tasta laterală. Modul presupune sensibilitate orizontală normală în joc.

## SGS pe Mouse5

Pornește aceeași aplicație, intră pe server, orientează-te spre o porțiune liberă și ține apăsat Mouse5 (butonul lateral Înainte). Programul apasă W pentru elan timp de 350 ms, apoi menține W, alternează A/D și virează sincron. La fiecare 128 ms apasă Ctrl stânga timp de aproximativ 32 ms pentru duck. La eliberarea butonului ridică toate tastele simulate. Configurează W pentru înainte și Ctrl stânga pentru duck. Elimină orice comandă concurentă asociată cu Mouse5 în joc.

Secvența are timpi ficși. Nu citește viteza sau contactul cu solul din joc. Dacă apeși ambele butoane, cel mai recent apăsat selectează modul.

## Edge-jump local pe X11

Rulează modulul separat, inclusiv în paralel cu strafe.py. Necesită o sesiune Linux X11, acces la tastatură și uinput, CS afișat pe tot monitorul și Space asociat cu saltul. Pe Debian/Ubuntu:

    sudo apt install python3-mss python3-evdev
    sudo modprobe uinput
    ls /dev/input/by-id/*-event-kbd
    sudo --preserve-env=DISPLAY,XAUTHORITY /usr/bin/python3 edge_jump.py /dev/input/by-id/NUME-event-kbd

Înlocuiește NUME cu numele tastaturii. Eliberează asocierile din joc pentru F6 și F7 dacă sunt deja folosite.

1. Stai cu puțin înaintea marginii, în punctul de desprindere dorit. Orientează camera astfel încât linia marginii să treacă prin centrul orizontal al imaginii, la 65% din înălțime măsurată de sus. Apasă F6 pentru a memora aspectul zonei de 96 × 48 pixeli din acel punct.
2. Retrage-te și apropie-te din aceeași direcție, păstrând orientarea camerei. Ține F7 apăsat din timp. Când imaginea diferă clar de reper și apoi revine la el, aplicația apasă Space o dată. Eliberează și reapăsă F7 pentru o nouă încercare.
3. Recalibrează cu F6 la schimbarea platformei, camerei sau rezoluției. Folosește --monitor 2 pentru al doilea monitor. Dacă saltul întârzie, memorează un punct puțin mai devreme. Un prag mai mic (de exemplu --threshold 8) cere o potrivire mai strictă. Ctrl+C închide modulul.

Declanșarea folosește culorile de pe ecran. Texturile repetitive, o armă care acoperă reperul sau un traseu diferit pot declanșa saltul devreme ori îl pot rata. Reperul se păstrează în memorie doar până la închiderea programului.
