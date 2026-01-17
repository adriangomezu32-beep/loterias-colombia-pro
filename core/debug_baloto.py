# core/debug_baloto.py
import requests

URLS = [
    "https://www.baloto.com/filtro-historico-de-resultados",
    "https://www.baloto.com/resultados/",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-CO,es;q=0.9,en;q=0.8",
    "Referer": "https://www.baloto.com/",
}

def probar():
    out = []
    for url in URLS:
        try:
            r = requests.get(url, headers=HEADERS, timeout=30, allow_redirects=True)
            txt = r.text or ""
            out.append({
                "url": url,
                "status": r.status_code,
                "final_url": r.url,
                "len": len(txt),
                "tiene_resultado_sorteo": ("resultado sorteo" in txt.lower()),
                "tiene_historico": ("hist" in txt.lower()),
                "inicio": txt[:400].replace("\n", " ")  # primer pedazo
            })
        except Exception as e:
            out.append({"url": url, "error": str(e)})
    return out

if __name__ == "__main__":
    from pprint import pprint
    pprint(probar())
