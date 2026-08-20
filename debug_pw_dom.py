import json
from playwright.sync_api import sync_playwright

URL = "https://ordredespharmaciens.cd/medicaments/e960bd9f-a8b6-4975-a32e-9cedda060205"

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
        page.goto(URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)

        # Arborescence des sections de détail
        # Cherchons les dl/dt/dd et les div avec label
        arbre = page.evaluate("""() => {
            const out = [];
            function walk(el, depth) {
                if (depth > 22) return;
                const tag = el.tagName.toLowerCase();
                const cls = (el.className && typeof el.className === 'string') ? el.className.slice(0,50) : '';
                const txt = (el.childNodes.length === 1 && el.childNodes[0].nodeType === 3) ? el.innerText.trim().slice(0,45) : '';
                out.push('  '.repeat(depth) + tag + (cls ? '[' + cls + ']' : '') + (txt ? ' => ' + JSON.stringify(txt) : ''));
                for (const c of el.children) walk(c, depth+1);
            }
            // zone principale après le header
            const main = document.querySelector('main') || document.body;
            for (const c of main.children) walk(c, 0);
            return out.join('\\n');
        }""")
        print("=== ARBORESCENCE <main> ===")
        print(arbre[:6000])
        browser.close()

if __name__ == "__main__":
    main()