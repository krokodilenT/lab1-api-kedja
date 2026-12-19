# Lab1_Api_query.py
# Löser flersteps-API:t på http://10.3.10.104:3000 och skriver ut flaggan.
#
# IP och port är nu bekräftade i uppgiften: API på http://10.3.10.104:3000
# med swagger-dokumentation på /docs. Endpoints och fältnamn nedan är
# tillsvidare ANTAGANDEN. De justeras så snart den riktiga swagger-specen
# kan hämtas (kör sond_api.py på en Tailscale-uppkopplad dator).

import sys
import requests

BAS_URL = sys.argv[1] if len(sys.argv) > 1 else "http://10.3.10.104:3000"
TIMEOUT = 10  # sekunder


def hamta_json(sokvag, parametrar=None):
    # Gör en GET och returnerar JSON-svaret som dict, annars None.
    try:
        svar = requests.get(BAS_URL + sokvag, params=parametrar, timeout=TIMEOUT)
        svar.raise_for_status()
        return svar.json()
    except requests.exceptions.RequestException as fel:
        print(f"FEL vid GET {sokvag}: {fel}")
        return None


def skicka_json(sokvag, data):
    # Gör en POST med JSON och returnerar JSON-svaret som dict, annars None.
    try:
        svar = requests.post(BAS_URL + sokvag, json=data, timeout=TIMEOUT)
        svar.raise_for_status()
        return svar.json()
    except requests.exceptions.RequestException as fel:
        print(f"FEL vid POST {sokvag}: {fel}")
        return None


def hamta_token():
    # Steg 1: hämta en kortlivad token från API:et.
    data = skicka_json("/token", {"spelare": "lab1"})  # JUSTERA endpoint/body
    if data is None:
        return None
    token = data.get("token") or ""  # skydd mot fält som finns men är null
    if not token:
        print("FEL: inget token-fält i svaret:", data)
    return token


def hamta_ledtrad(token):
    # Steg 2: hämta en ledtråd som vi ska tolka.
    return hamta_json("/ledtrad", {"token": token})  # JUSTERA endpoint


def tolka_ledtrad(text):
    # Plockar ut första talet ur ledtrådstexten, t.ex. "siffran är 7".
    siffror = ""
    for tecken in text:
        if tecken.isdigit():
            siffror = siffror + tecken
        elif siffror != "":
            break  # talet är slut
    if siffror == "":
        return text.strip()  # inget tal hittades - skicka texten rakt av
    return siffror


def skicka_svar(token, id_nummer, svar):
    # Steg 3: skicka in svaret på ledtråden.
    return skicka_json("/svar", {  # JUSTERA endpoint/body
        "token": token,
        "id": id_nummer,
        "svar": svar,
    })


def hitta_flagga(data):
    # Letar efter text i stil med "FLAG{...}" i ett JSON-svar.
    # Svaret kan vara nästlat (dict inuti dict), så funktionen letar också
    # inuti varje värde genom att kalla på sig själv.
    if isinstance(data, str):
        if data.startswith("FLAG{") and data.endswith("}"):
            return data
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


def hamta_flagga(token):
    # Steg 4: när kedjan är klar kan flaggan hämtas.
    data = hamta_json("/flagga", {"token": token})  # JUSTERA endpoint
    if data is None:
        return None
    # Flaggan kan heta t.ex. "flagga" eller "flag" - leta i hela svaret.
    return hitta_flagga(data)


def kora_kedjan():
    # Kör alla steg i rätt ordning. Svaret från ett steg används i nästa.
    print("Steg 1: hämtar token ...")
    token = hamta_token()
    if not token:
        return None

    print("Steg 2: hämtar ledtråd ...")
    data = hamta_ledtrad(token)
    if data is None:
        return None
    id_nummer = data.get("id") or 0
    text = data.get("ledtrad") or data.get("text") or ""
    svar = tolka_ledtrad(text)
    print(f"  Ledtråd: {text!r} -> svar: {svar!r}")

    print("Steg 3: skickar svar ...")
    resultat = skicka_svar(token, id_nummer, svar)
    if resultat is None:
        return None
    print("  API:ets svar:", resultat)

    # Enligt uppgiften får vi flaggan "när hela kedjan är rätt byggd".
    # Därför kan flaggan komma direkt i svaret på sista steget.
    # Leta först här - bara om den inte finns här provar vi /flagga.
    flagga = hitta_flagga(resultat)
    if flagga:
        return flagga

    print("Steg 4: hämtar flaggan ...")
    return hamta_flagga(token)


def main():
    flagga = kora_kedjan()
    if not flagga:
        # Token gäller bara kort tid - hela kedjan kan ha fallit på att
        # token hunnit gå ut. Kör därför en gång till direkt.
        print("\nProvar igen med en färsk token ...")
        flagga = kora_kedjan()
    if not flagga:
        print("\nKunde inte lösa hela kedjan. Läs felmeddelandena ovan.")
        return
    print("\n=== FLAGGA ===")
    print(flagga)


if __name__ == "__main__":
    main()
