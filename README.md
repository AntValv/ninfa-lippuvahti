# Ninfan lippuvahti

Tarkistaa 5 minuutin välein Giardino di Ninfan lippukaupan tuotelistan
(`https://www.giardinodininfa.eu/products.json`) ja lähettää puhelimeen
hälytyksen heti, kun vuoden 2027 Ninfan liput ilmestyvät myyntiin.
La 8.5. ja su 9.5.2027 merkitään ⭐:llä ja lähetetään kiireellisinä.

## Käyttöönotto (n. 5 min)

1. **Puhelin:** asenna ilmainen **ntfy**-sovellus (iOS/Android) ja tilaa
   aihe, jonka nimi on vaikea arvata, esim. `ninfa-k8q2z-vahti`.
2. **GitHub:** luo uusi repo ja lisää tämän kansion tiedostot
   (`ninfa_watch.py`, `.github/workflows/ninfa.yml`, `README.md`).
   - Julkisessa repossa Actions-ajot ovat ilmaisia. Yksityisessä 5 min
     ajotiheys kuluttaa ilmaiskiintiön nopeasti – vaihda silloin `*/15`.
3. **Secret:** Settings → Secrets and variables → Actions → New secret:
   `NTFY_TOPIC` = aiheen nimi kohdasta 1.
4. **Testaa:** Actions → Ninfan lippuvahti → Run workflow. Lokissa näkyy
   esim. `Ninfan 2027-tuotteita: 0, uusia: 0`.
   Testi-ilmoituksen voit lähettää: `curl -d "testi" ntfy.sh/<aihe>`.

## Huomioita
- GitHubin ajastus voi viivästyä muutamia minuutteja kuormitetuina aikoina.
- Hälytys lähtee vain kerran kustakin uudesta tuotteesta (`seen.json`).
- Vahti ei osta mitään – varaus tehdään itse linkistä.
- Lopeta: Actions → workflow → Disable workflow.
