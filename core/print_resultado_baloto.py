# core/print_resultado_baloto.py
import re
import requests

URL = "https://www.baloto.com/filtro-historico-de-resultados"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "es-CO,es;q=0.9,en;q=0.8",
    "Referer": "https://www.baloto.com/",
}

r = requests.get(URL, headers=HEADERS, timeout=30)
t = re.sub(r"\s+", " ", r.text)

idx = t.lower().find("resultado sorteo")
print("idx:", idx)

print("\n--- FRAGMENTO ---\n")
print(t[idx:idx+1200])
print("\n--- FIN ---\n")
