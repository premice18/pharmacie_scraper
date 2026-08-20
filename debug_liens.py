import requests
from bs4 import BeautifulSoup

url = "https://ordredespharmaciens.cd/medicaments"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
resp = requests.get(url, headers=headers)
soup = BeautifulSoup(resp.text, "html.parser")

print("=== TOUS LES LIENS DE LA PAGE ===")
for a in soup.find_all("a", href=True):
    href = a["href"].strip()
    texte = a.get_text(strip=True)
    if texte or "medicament" in href.lower():
        print(f"Texte: {texte[:40]:40} | href: {href}")