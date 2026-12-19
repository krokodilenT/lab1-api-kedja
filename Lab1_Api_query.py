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
    except requests.exceptions.RequestException as fel:
        print(f"FEL vid GET {sokvag}: {fel}")
        return None
    # .json() kastar sitt eget fel om svaret inte är giltig JSON, därför
    # får den en egen try/except skild från nätverksfelen.
    try:
        data = svar.json()
    except ValueError as fel:
        print(f"FEL vid GET {sokvag}: svaret var inte giltig JSON ({fel})")
        return None
    if not isinstance(data, dict):
        # Alla steg förväntar sig en dict - t.ex. en ren JSON-sträng
        # ("ok") vore inte hanterbar och visar istället felet här.
        print(f"FEL vid GET {sokvag}: oväntat svarformat:", data)
        return None
    return data


def skicka_json(sokvag, data):
    # Gör en POST med JSON och returnerar JSON-svaret som dict, annars None.
    try:
        svar = requests.post(BAS_URL + sokvag, json=data, timeout=TIMEOUT)
        svar.raise_for_status()
    except requests.exceptions.RequestException as fel:
        print(f"FEL vid POST {sokvag}: {fel}")
        return None
    try:
        svar_data = svar.json()
    except ValueError as fel:
        print(f"FEL vid POST {sokvag}: svaret var inte giltig JSON ({fel})")
        return None
    if not isinstance(svar_data, dict):
        print(f"FEL vid POST {sokvag}: oväntat svarformat:", svar_data)
        return None
    return svar_data


def hamta_token():
    # Steg 1: hämta en kortlivad token från API:et.
    data = skicka_json("/token", {"spelare": "lab1"})  # JUSTERA endpoint/body
    if data is None:
        return None
    token = data.get("token") or ""  # JUSTERA fältnamn + skydd mot null
    if not token:
        print("FEL: inget token-fält i svaret:", data)
    return token


def hamta_ledtrad(token):
    # Steg 2: hämta en ledtråd som vi ska tolka.
    return hamta_json("/ledtrad", {"token": token})  # JUSTERA endpoint


def tolka_ledtrad(text):
    # Plockar ut sista talet ur ledtrådstexten, t.ex.
    # "Fråga 12: siffran är 7" -> "7". Vi tar SISTA talet eftersom
    # ledtråden ofta innehåller andra nummer (frågenummer) före svaret.
    siffror = ""
    senaste = ""
    for tecken in text:
        if tecken.isdigit():
            siffror = siffror + tecken
        elif siffror != "":
            senaste = siffror  # talet är slut - kom ihåg det
            siffror = ""
    if siffror != "":
        senaste = siffror  # texten slutade på ett tal
    if senaste == "":
        return text.strip()  # inget tal hittades - skicka texten rakt av
    return senaste


def skicka_svar(token, id_nummer, svar):
    # Steg 3: skicka in svaret på ledtråden.
    return skicka_json("/svar", {  # JUSTERA endpoint/body
        "token": token,
        "id": id_nummer,
        "svar": svar,
    })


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
    id_nummer = data.get("id") or 0  # JUSTERA fältnamn
    text = data.get("ledtrad") or data.get("text") or ""  # JUSTERA fältnamn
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
        sys.exit(1)  # avslutningskod 1 så att felet syns utanför skriptet
    print("\n=== FLAGGA ===")
    print(flagga)


if __name__ == "__main__":
    main()
