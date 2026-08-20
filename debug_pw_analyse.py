import json
import sys
from playwright.sync_api import sync_playwright

BASE_URL = "https://ordredespharmaciens.cd/medicaments"

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800},
            locale="fr-FR",
        )
        page = context.new_page()
        page.set_default_timeout(30000)

        print(f"Accès à {BASE_URL}...")
        resp = page.goto(BASE_URL, wait_until="networkidle", timeout=60000)
        print(f"Status : {resp.status if resp else 'None'}")
        print(f"Titre page : {page.title()}")

        # Attendre un peu pour le rendu JS
        page.wait_for_timeout(3000)

        # 1. Tous les liens de la page
        print("\n=== LIENS DE LA PAGE (les 60 premiers) ===")
        liens = page.eval_on_selector_all("a", "els => els.map(a => ({text: a.innerText.trim().slice(0,60), href: a.href, id: a.id, cls: a.className}))")
        for l in liens[:60]:
            if l["href"] or l["text"]:
                print(f"text={l['text']!r} href={l['href']!r} id={l['id']!r} cls={str(l['cls'])[:40]!r}")

        # 2. Liens contenant medicament / produit
        print("\n=== LIENS AVEC 'medicament' OU 'produit' ===")
        for l in liens:
            if "medicament" in l["href"].lower() or "produit" in l["href"].lower():
                print(f"text={l['text']!r} href={l['href']!r}")

        # 3. Recherche de liens d'ancrage / boutons de pagination
        print("\n=== STRUCTURE DE PAGINATION ===")
        pagination = page.eval_on_selector_all(".pagination a, [class*=pagination] a, .pager a, nav a", "els => els.map(a => ({text: a.innerText.trim(), href: a.href}))")
        for pg in pagination:
            print(f"pagination: text={pg['text']!r} href={pg['href']!r}")

        # 4. Corps de la page : texte brut pour comprendre la structure
        print("\n=== EXTRAIT DU TEXTE DE LA PAGE ===")
        body_text = page.inner_text("body")
        print(body_text[:2000])

        browser.close()

if __name__ == "__main__":
    main()