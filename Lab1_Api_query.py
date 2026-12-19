# Lab1_Api_query.py
# Löser den tidskritiska API-kedjan på http://10.3.10.104:3000 och
# skriver ut flaggan.
#
# Kedjan enligt swagger-specen (/docs och /openapi.json):
#   1) POST /api/token  -> kortlivad token (måste verifieras inom
#                          verifyWithinMs, ca 5000 ms)
#   2) POST /api/verify -> tokenet skickas i Authorization-rubriken
#                          ("Bearer <token>"); svaret innehåller en
#                          secret som gäller claimWithinMs (ca 2000 ms)
#   3) POST /api/flag   -> tokenet (Bearer) + secret i JSON-kroppen;
#                          svaret innehåller flaggan
# Fönstren är korta, därför går det inte att göra manuellt - hela
# kedjan måste köras av kod, med varje steg direkt efter det förra.

import sys
import requests

BAS_URL = sys.argv[1] if len(sys.argv) > 1 else "http://10.3.10.104:3000"
BAS_URL = BAS_URL.rstrip("/")  # ta bort avslutande / så /api/token inte blir //api/token
TIMEOUT = 10  # sekunder


def skicka_json(sokvag, data=None, rubriker=None):
    # Gör en POST (eventuellt med JSON-kropp och rubriker, t.ex.
    # Authorization) och returnerar JSON-svaret som dict, annars None.
    try:
        svar = requests.post(BAS_URL + sokvag, json=data,
                             headers=rubriker, timeout=TIMEOUT)
        svar.raise_for_status()
    except requests.exceptions.RequestException as fel:
        print(f"FEL vid POST {sokvag}: {fel}")
        # Om servern svarade med en feltext (t.ex. {"error": "token har
        # gått ut"}) skriver vi ut den - den förklarar ofta exakt vad
        # som gick fel.
        fel_svar = getattr(fel, "response", None)
        if fel_svar is not None:
            print("  Servern sa:", fel_svar.text[:300])
        return None
    # .json() kastar sitt eget fel om svaret inte är giltig JSON, därför
    # får den en egen try/except skild från nätverksfelen.
    try:
        svar_data = svar.json()
    except ValueError as fel:
        print(f"FEL vid POST {sokvag}: svaret var inte giltig JSON ({fel})")
        return None
    if not isinstance(svar_data, dict):
        # Alla steg förväntar sig en dict - t.ex. en ren JSON-sträng
        # ("ok") vore inte hanterbar och visar istället felet här.
        print(f"FEL vid POST {sokvag}: oväntat svarformat:", svar_data)
        return None
    return svar_data


def hamta_token():
    # Steg 1: skapa en kortlivad token. Inget behöver skickas med.
    return skicka_json("/api/token")


def verifiera_token(token):
    # Steg 2: verifiera tokenet inom verifyWithinMs och få dess secret.
    # Tokenet skickas i rubriken "Authorization: Bearer <token>".
    return skicka_json("/api/verify",
                       rubriker={"Authorization": "Bearer " + token})


def hamta_flagga(token, secret):
    # Steg 3: växla tokenet + secret mot flaggan, inom claimWithinMs
    # efter verifieringen. Token i rubriken, secret i JSON-kroppen.
    return skicka_json("/api/flag", {"secret": secret},
                       rubriker={"Authorization": "Bearer " + token})


def hitta_flagga(data):
    # Letar efter flaggtext i stil med "FLAG{...}" i ett JSON-svar.
    # Flaggan kan ligga mitt i en längre text (t.ex. "Grattis! Här är
    # flaggan: FLAG{abc}"), därför letar vi efter "FLAG{" i texten och
    # plockar ut ända till nästa }. Svaret kan också vara nästlat
    # (dict inuti dict), så funktionen letar inuti varje värde genom
    # att kalla på sig själv.
    if isinstance(data, str):
        start = data.find("FLAG{")
        if start != -1:
            slut = data.find("}", start)
            if slut != -1:
                return data[start:slut + 1]
        return ""
    if isinstance(data, dict):
        for varde in data.values():
            flagga = hitta_flagga(varde)
            if flagga:
                return flagga
    if isinstance(data, list):
        for varde in data:
            flagga = hitta_flagga(varde)
            if flagga:
                return flagga
    return ""


def kora_kedjan():
    # Kör alla tre steg direkt efter varandra. Svaret från ett steg
    # används direkt i nästa - därför går det inte att göra manuellt.
    print("Steg 1: skapar token ...")
    token_data = hamta_token()
    if token_data is None:
        return None
    token = token_data.get("token") or ""
    if not token:
        print("FEL: inget token-fält i svaret:", token_data)
        return None
    verify_ms = token_data.get("verifyWithinMs") or 0
    claim_ms = token_data.get("claimWithinMs") or 0
    print(f"  Token: {token[:8]}... (verifiera inom {verify_ms} ms,"
          f" claim inom {claim_ms} ms)")
    hint = token_data.get("hint") or ""
    if hint:
        print("  Hint:", hint)

    print("Steg 2: verifierar tokenet ...")
    verify_data = verifiera_token(token)
    if verify_data is None:
        return None
    secret = verify_data.get("secret") or ""
    if not secret:
        print("FEL: ingen secret i svaret:", verify_data)
        return None
    print(f"  Secret: {secret[:8]}...")

    print("Steg 3: hämtar flaggan ...")
    flag_data = hamta_flagga(token, secret)
    if flag_data is None:
        return None
    flagga = hitta_flagga(flag_data)
    if not flagga:
        # Enligt specen ska svaret innehålla "flag". Kommer vi hit saknas
        # flaggtexten - skriv ut svaret så att felet syns direkt.
        print("FEL: ingen flagga i svaret:", flag_data)
    return flagga


def main():
    flagga = kora_kedjan()
    if not flagga:
        # Token gäller bara kort tid - hela kedjan kan ha fallit på att
        # ett tidsfönster stängdes. Kör därför en gång till direkt med
        # en färsk token.
        print("\nProvar igen med en färsk token ...")
        flagga = kora_kedjan()
    if not flagga:
        print("\nKunde inte lösa hela kedjan. Läs felmeddelandena ovan.")
        sys.exit(1)  # avslutningskod 1 så att felet syns utanför skriptet
    print("\n=== FLAGGA ===")
    print(flagga)


if __name__ == "__main__":
    main()
