# Lab1 – flersteps-API

Skriptet `Lab1_Api_query.py` löser API-kedjan på `http://10.3.10.104:3000`
(kräver Tailscale-uppkoppling) och skriver ut flaggan i stil med `FLAG{xxxxx}`.

## Så kör du

Om `requests` redan är installerat på maskinen räcker det att köra
skriptet direkt (så körde jag det - `requirements.txt` innehåller bara
`requests`):

```bash
python3 Lab1_Api_query.py
```

Annars är det rekommenderade sättet en virtuell miljö (och enligt
uppgiften ska det gå att klona repot och göra så här):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 Lab1_Api_query.py
```

Skriptet kan också testa mot en annan adress, t.ex. en lokal testserver:
`python3 Lab1_Api_query.py http://127.0.0.1:8791`

## Kedjan (enligt /docs och /openapi.json)

1. `POST /api/token` - skapar en kortlivad token som måste verifieras
   inom `verifyWithinMs` (ca 5000 ms)
2. `POST /api/verify` - tokenet skickas i `Authorization: Bearer <token>`;
   svaret innehåller en `secret` som gäller `claimWithinMs` (ca 2000 ms)
3. `POST /api/flag` - tokenet (Bearer) + `secret` i JSON-kroppen; svaret
   innehåller flaggan

Varje steg används direkt i nästa, därför går det inte att göra manuellt:
token och secret gäller bara mycket kort tid och sekvensen måste ske i
exakt ordning.

## Framgångskonsten

När hela kedjan lösts och flaggan skrivits ut visas som belöning
krokodilteckningen från den tidigare uppgiften tillsammans med en
"SUCCESS!"-banner. Konsten färgläggs om `colorama` råkar vara
installerad; saknas den skrivs konsten utan färger. `requirements.txt`
innehåller fortfarande bara `requests` - colorama är aldrig ett krav.

## OBS

- Flaggan skrivs ut så snart något av kedjans svar innehåller text i stil
  med `FLAG{...}` - oavsett var i svaret den står.
- I misslyckade fall visar skriptet även serverns eget felmeddelande
  (t.ex. "token har gått ut"), vilket underlättar felsökning.
- Inlämningsmallens filträd skriver `requirements.py`, men instruktionerna
  säger `pip install -r requirements.txt`. Det senare är rätt, därför heter
  filen i repot `requirements.txt`.
