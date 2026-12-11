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
