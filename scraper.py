"""
Script de scraping et de collecte des médicaments du CNOP RDC.
Interroge l'API officielle sous-jacente du site de l'Ordre National des Pharmaciens de RDC
et exporte les données au format CSV et JSON, avec gestion de la reprise et du rate limiting.
"""

import csv
import json
import os
import time
import requests

# URL de l'API publique des médicaments du CNOP RDC
API_URL = "https://ordredespharmaciens.cd/api/public/medicines"
FICHIER_CSV = "medicaments_rdc.csv"
FICHIER_JSON = "medicaments_rdc.json"

# En-têtes HTTP pour simuler un navigateur réel et éviter les blocages de base
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
}

def map_item(item):
    """
    Mappe un objet brut provenant de l'API vers le dictionnaire standardisé attendu
    pour les exports CSV et JSON.
    """
    # Combinaison de la DCI et du dosage si présents
    active_ing = item.get("activeIngredient") or ""
    dosage = item.get("dosage") or ""
    if active_ing and dosage:
        dci_dosage = f"{active_ing} - {dosage}"
    else:
        dci_dosage = active_ing or dosage

    # Normalisation du statut d'activité
    status = item.get("status", "")
    if status.lower() == "active":
        statut_activite = "Actif"
    elif status.lower() == "inactive":
        statut_activite = "Inactif"
    else:
        statut_activite = status

    # Normalisation du statut de prescription (ordonnance)
    pres_status = item.get("prescriptionStatus", "")
    if "prescription" in pres_status.lower() or pres_status.lower() == "prescription_required":
        statut_ordonnance = "Sur ordonnance"
    else:
        statut_ordonnance = pres_status

    return {
        "url": f"https://ordredespharmaciens.cd/medicaments/{item.get('id', '')}",
        "nom_commercial": item.get("name", ""),
        "dci_dosage": dci_dosage,
        "forme_pharmaceutique": item.get("pharmaceuticalFormRaw") or item.get("pharmaceuticalForm", ""),
        "classe_therapeutique": item.get("therapeuticCategoryRaw") or item.get("therapeuticCategory", ""),
        "statut_ordonnance": statut_ordonnance,
        "statut_activite": statut_activite,
        "numero_amm": item.get("ammNumber", ""),
        "date_emission": item.get("ammDate", ""),
        "date_expiration": item.get("ammExpiryDate", ""),
        "devise_tarif": item.get("priceCurrency", ""),
        "fabricant": item.get("manufacturer", ""),
        "distributeur": item.get("distributor", ""),
        "pays_origine": item.get("countryOfOrigin", ""),
        "conditionnement": item.get("packageSize", ""),
    }

def sauvegarder_donnees(medicaments):
    """
    Sauvegarde la liste des médicaments collectés dans les fichiers CSV et JSON.
    """
    if not medicaments:
        return
    fieldnames = list(medicaments[0].keys())
    
    # Export CSV compatible Excel (UTF-8)
    with open(FICHIER_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(medicaments)
        
    # Export JSON indenté et non échappé en ASCII
    with open(FICHIER_JSON, "w", encoding="utf-8") as f:
        json.dump(medicaments, f, indent=4, ensure_ascii=False)

def scraper_catalogue():
    """
    Fonction principale de parcours paginé de l'API avec gestion des erreurs,
    du rate limiting (HTTP 429) et reprise automatique.
    """
    medicaments = []
    
    # Reprise automatique si le fichier JSON existe déjà
    if os.path.exists(FICHIER_JSON):
        try:
            with open(FICHIER_JSON, "r", encoding="utf-8") as f:
                medicaments = json.load(f)
            print(f"[LOAD] Reprise avec {len(medicaments)} médicaments déjà existants.")
        except Exception:
            pass

    start_time = time.time()
    print("[START] Reprise du scraping de l'API CNOP RDC...")
    
    total_pages = 64
    total = 6302

    # Déterminer la page de départ en fonction des médicaments déjà collectés (100 par page)
    start_page = (len(medicaments) // 100) + 1
    if start_page > total_pages:
        start_page = total_pages

    print(f"[INFO] Reprise à partir de la page {start_page}/{total_pages} (Total collecté jusqu'ici: {len(medicaments)}).")

    page_num = start_page
    while page_num <= total_pages:
        params = {"page": page_num, "limit": 100, "sortBy": "name", "sortOrder": "ASC"}
        success = False
        retries = 5
        
        # Boucle de tentative avec gestion des erreurs et du rate limit (HTTP 429)
        while retries > 0 and not success:
            try:
                resp = requests.get(API_URL, headers=HEADERS, params=params, timeout=30)
                if resp.status_code == 200:
                    result = resp.json()
                    items = result.get("data", {}).get("data", [])
                    
                    # Éviter les doublons si la page a déjà été partiellement récupérée
                    existing_urls = {m["url"] for m in medicaments}
                    nouveaux = 0
                    for item in items:
                        m = map_item(item)
                        if m["url"] not in existing_urls:
                            medicaments.append(m)
                            nouveaux += 1
                            
                    print(f"[PAGE] Page {page_num}/{total_pages} traitée ({nouveaux} nouveaux / {len(items)} items). Total : {len(medicaments)}/{total}")
                    success = True
                elif resp.status_code == 429:
                    print(f"[ATTENTE] Rate limit (429) détecté sur la page {page_num}. Pause de 20 secondes...")
                    time.sleep(20)
                    retries -= 1
                else:
                    print(f"[AVERTISSEMENT] Page {page_num} - Statut HTTP {resp.status_code}. Nouvelle tentative...")
                    time.sleep(5)
                    retries -= 1
            except Exception as e:
                print(f"[ERREUR] Erreur réseau sur la page {page_num}: {e}. Nouvelle tentative...")
                time.sleep(5)
                retries -= 1

        if not success:
            print(f"[ERREUR] Échec définitif de la page {page_num} après plusieurs essais.")

        # Sauvegarde incrémentale toutes les 2 pages pour sécuriser la progression
        if page_num % 2 == 0 or page_num == total_pages:
            sauvegarder_donnees(medicaments)
            print(f"[SAVE] Sauvegarde intermédiaire effectuée ({len(medicaments)} médicaments).")

        page_num += 1
        time.sleep(2.5) # Pause de courtoisie entre chaque requête pour préserver l'API

    elapsed = time.time() - start_time
    if medicaments:
        sauvegarder_donnees(medicaments)
        print(f"\n[SUCCES] Succes total : {len(medicaments)} médicaments enregistrés dans {FICHIER_CSV} et {FICHIER_JSON}.")
        print(f"[TEMPS] Temps écoulé : {elapsed:.2f} secondes ({elapsed/60:.2f} minutes).")
    else:
        print("[ERREUR] Aucun médicament collecté.")

if __name__ == "__main__":
    scraper_catalogue()
