# Lab1 – flersteps-API

Skriptet `Lab1_Api_query.py` löser API-kedjan på `http://10.3.10.104:3000`
(kräver Tailscale-uppkoppling) och skriver ut flaggan i stil med `FLAG{xxxxx}`.

## Så kör du

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 Lab1_Api_query.py
```

## Vad skriptet gör

1. Hämtar en kortlivad token från API:et
2. Hämtar en ledtråd och tolkar den
3. Skickar in svaret på ledtråden
4. Hämtar flaggan när hela kedjan godkänts - eller tar den direkt ur
   sista stegets svar om flaggan kommer där

Varje step används direkt i nästa, därför går det inte att göra manuellt:
token gäller bara mycket kort tid och sekvensen måste ske i exakt ordning.

## OBS

- Flaggan skrivs ut så snart något av kedjans svar innehåller text i stil
  med `FLAG{...}` - oavsett vilket steg den kommer i.
- Inlämningsmallens filträd skriver `requirements.py`, men instruktionerna
  säger `pip install -r requirements.txt`. Det senare är rätt, därför heter
  filen i repot `requirements.txt`.
