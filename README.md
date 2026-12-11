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

## SGS pe Mouse5

Pornește aceeași aplicație, intră pe server, orientează-te spre o porțiune liberă și ține apăsat Mouse5 (butonul lateral Înainte). Programul apasă W pentru elan timp de 350 ms, apoi menține W, alternează A/D și virează sincron. La fiecare 128 ms apasă Ctrl stânga timp de aproximativ 32 ms pentru duck. La eliberarea butonului ridică toate tastele simulate. Configurează W pentru înainte și Ctrl stânga pentru duck. Elimină orice comandă concurentă asociată cu Mouse5 în joc.

Secvența are timpi ficși. Nu citește viteza sau contactul cu solul din joc. Dacă apeși ambele butoane, cel mai recent apăsat selectează modul.
