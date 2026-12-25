import os
from datetime import date, timedelta

import requests
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

load_dotenv()

# ================= KONFIGURACJA =================
# DANE APLIKACJI (KONEKTORA) Z PANELU POLAR - wartości w .env
CLIENT_ID = os.getenv("POLAR_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("POLAR_CLIENT_SECRET", "")

# TOKEN I ID Z auth_script.py
ACCESS_TOKEN = os.getenv("POLAR_ACCESS_TOKEN", "")
USER_ID = os.getenv("POLAR_USER_ID", "")

BASE_URL = "https://www.polaraccesslink.com"
TIMEOUT_S = 30
HEADERS = {
    "Accept": "application/json",
    "Authorization": f"Bearer {ACCESS_TOKEN}"
}
# ================================================

# Inicjalizacja serwera MCP
mcp = MCPServer("Polar API Connector")


@mcp.tool()
def get_sleep_data() -> str:
    """
    Pobiera najnowsze dane o śnie użytkownika z Polar API (czas trwania, ocena snu, ciągłość).
    Używaj tego, gdy użytkownik pyta, jak spał, ile spał lub o jakość snu.
    """
    url = f"{BASE_URL}/v3/users/sleep"
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT_S)
        if response.status_code == 200:
            # AccessLink zwraca listę pod kluczem "nights", od najstarszej nocy
            nights = response.json().get("nights", [])
            if not nights:
                return "Brak zapisanych danych o śnie w ostatnim czasie."

            latest = max(nights, key=lambda n: n.get("date", ""))
            date_str = latest.get("date")
            sleep_score = latest.get("sleep_score")
            # API nie ma pola z całkowitym czasem snu, to suma faz w sekundach
            asleep_s = sum(latest.get(k) or 0 for k in ("light_sleep", "deep_sleep", "rem_sleep"))
            duration_hours = round(asleep_s / 3600, 1)

            return f"Dane o śnie z {date_str}: Czas snu to ok. {duration_hours}h. Wynik snu (Sleep Score): {sleep_score}/100."
        elif response.status_code == 204:
            return "Brak zapisanych danych o śnie w ostatnim czasie."
        else:
            return f"Błąd podczas pobierania danych o śnie: {response.status_code}"
    except Exception as e:
        return f"Błąd połączenia: {str(e)}"


@mcp.tool()
def get_nightly_recharge() -> str:
    """
    Pobiera status Nightly Recharge (regeneracja AUN - Autonomicznego Układu Nerwowego).
    Używaj tego, gdy użytkownik pyta o regenerację, status AUN, czy jest wypoczęty do treningu.
    """
    url = f"{BASE_URL}/v3/users/nightly-recharge"
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT_S)
        if response.status_code == 200:
            data = response.json()
            recharges = data.get("recharges", [])
            if not recharges:
                return "Brak najnowszych danych Nightly Recharge."

            # lista idzie od najstarszej nocy, [0] dawało noc sprzed ~4 tygodni
            latest = max(recharges, key=lambda r: r.get("date", ""))
            date = latest.get("date")
            status = latest.get("nightly_recharge_status")
            ans_charge = latest.get("ans_charge")

            return f"Status Nightly Recharge z {date}: Ogólna regeneracja: {status}. Wskaźnik AUN (Autonomicznego Układu Nerwowego): {ans_charge}."
        else:
            return f"Błąd podczas pobierania Nightly Recharge: {response.status_code}"
    except Exception as e:
        return f"Błąd połączenia: {str(e)}"


@mcp.tool()
def get_daily_activity() -> str:
    """
    Pobiera dane o dzisiejszej dziennej aktywności z Polar API.
    Zwraca m.in. ilość kroków i spalone kalorie.
    Używaj tego, gdy użytkownik pyta o dzisiejsze kroki, spalone kalorie lub czy dużo się ruszał.
    """
    # Endpoint bez transakcji: transakcja po commicie (PUT) znika z API na zawsze,
    # więc stara wersja zjadała też dni, których nie zdążyła pokazać.
    today = date.today()
    params = {"from": (today - timedelta(days=1)).isoformat(), "to": today.isoformat()}
    try:
        response = requests.get(f"{BASE_URL}/v3/users/activities", headers=HEADERS, params=params, timeout=TIMEOUT_S)
        if response.status_code == 204:
            return "Brak danych o aktywności. Upewnij się, że zsynchronizowałeś zegarek z aplikacją Polar Flow."
        if response.status_code != 200:
            return f"Błąd podczas pobierania aktywności (kod {response.status_code})."

        activities = response.json()
        if not activities:
            return "Brak danych o aktywności z dziś i wczoraj."

        latest = max(activities, key=lambda a: a.get("start_time", ""))
        day = (latest.get("start_time") or "")[:10]
        steps = latest.get("steps", 0)
        calories = latest.get("calories", 0)
        return f"Dzienna aktywność z {day}: {steps} kroków, spalone {calories} kcal."
    except Exception as e:
        return f"Błąd połączenia: {str(e)}"


if __name__ == "__main__":
    mcp.run()
