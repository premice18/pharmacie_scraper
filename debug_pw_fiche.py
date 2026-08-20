import re
import json
from playwright.sync_api import sync_playwright

BASE_URL = "https://ordredespharmaciens.cd/medicaments"
UUID_RE = r"\/medicaments\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"

def dump(page, label):
    html = page.content()
    with open(f"dump_{label}.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[dump] {label}: {len(html)} octets -> dump_{label}.html")

def compter_liens(page):
    return page.eval_on_selector_all(
        "a[href*='/medicaments/']",
        f"els => els.filter(e => e.href.match(/{UUID_RE}/)).length"
    )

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

        # --- Pagination : tester ?page=2 ---
        for i in [1, 2]:
            url = f"{BASE_URL}?page={i}"
            page.goto(url, wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(2000)
            nb = compter_liens(page)
            print(f"page={i} ({url}) -> {nb} liens medicaments")
            texte = page.inner_text("body")
            m = re.search(r"([\d\s,]+)\s*m[eé]dicaments trouv[eé]s", texte)
            if m:
                print(f"   compteur: {m.group(1).strip()}")
            boutons = page.eval_on_selector_all(
                "button, [role=button], a",
                "els => els.filter(e => /plus|suivant|suivante|next|charger|voir|page/i.test(e.innerText)).map(e => ({t: e.innerText.trim().slice(0,50), tag: e.tagName, cls: String(e.className).slice(0,60)}))"
            )
            print("   boutons pagination:", json.dumps(boutons[:15], ensure_ascii=False))

        # --- Tester scroll infini sur page sans paramètre ---
        page.goto(BASE_URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        avant = compter_liens(page)
        print(f"\n[scroll] liens avant scroll: {avant}")
        for _ in range(30):
            page.mouse.wheel(0, 3000)
            page.wait_for_timeout(400)
        apres = compter_liens(page)
        print(f"[scroll] liens apres scroll: {apres}")

        # --- Extraire une fiche detail ---
        lien = page.eval_on_selector_all(
            "a[href*='/medicaments/']",
            f"els => els.map(e => e.href).find(h => h.match(/{UUID_RE}/))"
        )
        print(f"\nFiche testee: {lien}")
        page.goto(lien, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        print(f"Titre fiche: {page.title()}")
        dump(page, "fiche")
        print("\n=== TEXTE DE LA FICHE ===")
        print(page.inner_text("body")[:3500])
        browser.close()

if __name__ == "__main__":
    main()