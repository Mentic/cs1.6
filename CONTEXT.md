# Context pentru continuarea proiectului

Proiectul urmărește testarea mișcării în Counter-Strike 1.6 pe un server local, cu un jucător care controlează personajul de pe Linux. Utilitarul trebuie să funcționeze fără modificări sau pluginuri pe server. Obiectivul ulterior este dezvoltarea unui anticheat pe baza observațiilor din teste.

## Stadiu

- În strafe.py, Mouse4 automatizează deplasarea laterală și virajele în aer. Jucătorul ia elan și inițiază săritura. Cu opțiunea --follow-mouse, conduce și camera, iar scriptul sincronizează doar A/D cu virajul.
- Mouse5 pornește secvența SGS, inclusiv elanul, alternarea A/D, virajele și impulsurile de duck. Timpii sunt ficși.
- În edge_jump.py, F6 memorează un reper vizual pe X11. La reapropiere, F7 ținut apăsat permite un salt când imaginea se potrivește cu reperul. Schimbarea platformei sau a unghiului cere recalibrare.
- Au fost verificate în simulare secvența tastelor și comparația vizuală. Jucătorul a confirmat că long-jumpul funcționa, dar virajele păreau rigide. Mouse4 accelerează acum camera spre mijlocul fiecărui viraj și o încetinește înainte de inversare. Noua senzație și distanța săriturilor trebuie verificate în joc. Anticheatul este un obiectiv viitor.

## Reluarea din terminal

Deschide un terminal în directorul proiectului și pornește Codex cu comanda `codex`. Poți continua cu mesajul „Citește CONTEXT.md și README.md și ajută-mă să testez edge-jump pe Linux”. README.md conține pașii de instalare, comenzile și instrucțiunile de calibrare.
