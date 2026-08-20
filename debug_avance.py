import requests
from bs4 import BeautifulSoup

url = "https://ordredespharmaciens.cd/medicaments"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

resp = requests.get(url, headers=headers)
print("Status code :", resp.status_code)
print("Longueur du HTML :", len(resp.text))
print("Extrait du début du HTML :\n")
print(resp.text[:1500])
print("\n---")

soup = BeautifulSoup(resp.text, "html.parser")
anchors = soup.find_all("a")
print(f"Nombre de balises <a> : {len(anchors)}")
for a in anchors[:20]:
    href = a.get("href")
    texte = a.get_text(strip=True)
    print(f"href={href!r:50} | texte={texte!r}")