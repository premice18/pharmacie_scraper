import json
from playwright.sync_api import sync_playwright

BASE_URL = "https://ordredespharmaciens.cd/medicaments"
UUID_RE = r"\/medicaments\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"

def liens_page(page):
    return page.eval_on_selector_all(
        "a[href*='/medicaments/']",
        f"els => els.map(e => e.href).filter(h => h.match(/{UUID_RE}/))"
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

        vues = {}
        for i in [1, 2, 3, 315, 316, 317, 320]:
            page.goto(f"{BASE_URL}?page={i}", wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(1200)
            liens = liens_page(page)
            vues[i] = liens
            print(f"page {i}: {len(liens)} liens")

        set1, set2, set3 = set(vues[1]), set(vues[2]), set(vues[3])
        print(f"\noverlap p1∩p2: {len(set1 & set2)}")
        print(f"overlap p1∩p3: {len(set1 & set3)}")
        print(f"overlap p2∩p3: {len(set2 & set3)}")
        print(f"nouveaux p3 vs p1∪p2: {len(set3 - (set1 | set2))}")
        print(f"\npremier lien p315: {vues[315][0] if vues[315] else 'NONE'}")
        print(f"premier lien p316: {vues[316][0] if vues[316] else 'NONE'}")
        print(f"premier lien p317: {vues[317][0] if vues[317] else 'NONE'}")
        print(f"premier lien p320: {vues[320][0] if vues[320] else 'NONE'}")
        print(f"compteur p316: ", end="")
        browser.close()

if __name__ == "__main__":
    main()