# Guide d'intégration des données CNOP RDC dans Flutter (`pharmaflow`)

Ce projet Python (`pharmacie_scrapper`) collecte et structure les fiches de médicaments du site de l'Ordre National des Pharmaciens de RDC (CNOP). Il génère un fichier **`medicaments_rdc.json`** et un fichier **`medicaments_rdc.csv`**.

Ce guide détaille comment héberger ces données et les intégrer directement dans votre application mobile **Flutter (Dart)** pour **`pharmaflow`**.

---

## 🛠️ 1. Génération des données

Exécutez le script Python pour récupérer ou mettre à jour la base de données des médicaments :
```bash
python -m pip install requests
python scraper.py
```
Cela produit le fichier **`medicaments_rdc.json`** à la racine.

---

## ☁️ 2. Solutions d'Hébergement (Dev & Prod)

### A. En Développement (Local)
- **Option 1 (API Locale FastAPI)** : Lancez un serveur FastAPI (voir section API ci-dessous) sur votre PC.
  - Sur l'émulateur Android : pointez vers `http://10.0.2.2:8000`.
  - Sur un appareil physique (Android/iOS) : pointez vers l'IP locale de votre machine sur le Wi-Fi (ex: `http://192.168.1.50:8000`).
- **Option 2 (Asset Local - Recommandé pour mobile)** : Intégrez directement `medicaments_rdc.json` dans les assets de l'application Flutter (idéal pour un fonctionnement 100% hors-ligne, sans latence réseau).

### B. En Production
1. **Hébergement Statique (Gratuit & Simple)** :
   - Uploadez `medicaments_rdc.json` sur **GitHub Pages**, **Vercel**, **Netlify** ou **Supabase Storage**. Votre app Flutter pourra télécharger le fichier JSON brut via une simple requête HTTP GET.
2. **Backend as a Service (Supabase / Firebase)** :
   - Importez `medicaments_rdc.json` dans une table **Supabase** (PostgreSQL) ou **Firestore**. Supabase offre un SDK Flutter natif (`supabase_flutter`) très performant.
3. **API Cloud (FastAPI / Render)** :
   - Déployez l'API Python sur **Render.com** (offre gratuite) ou **Railway.app**.

---

## 📱 3. Intégration dans Flutter (`pharmaflow`) (Dart pur)

### Étape 1 : Modèle de Données Dart (`medicament.dart`)

Créez une classe modèle pour structurer vos données de médicaments :

```dart
class Medicament {
  final String url;
  final String nomCommercial;
  final String dciDosage;
  final String formePharmaceutique;
  final String classeTherapeutique;
  final String statutOrdonnance;
  final String statutActivite;
  final String numeroAmm;
  final String dateEmission;
  final String dateExpiration;
  final String deviseTarif;
  final String fabricant;
  final String distributeur;
  final String paysOrigine;
  final String conditionnement;

  Medicament({
    required this.url,
    required this.nomCommercial,
    required this.dciDosage,
    required this.formePharmaceutique,
    required this.classeTherapeutique,
    required this.statutOrdonnance,
    required this.statutActivite,
    required this.numeroAmm,
    required this.dateEmission,
    required this.dateExpiration,
    required this.deviseTarif,
    required this.fabricant,
    required this.distributeur,
    required this.paysOrigine,
    required this.conditionnement,
  });

  factory Medicament.fromJson(Map<String, dynamic> json) {
    return Medicament(
      url: json['url'] ?? '',
      nomCommercial: json['nom_commercial'] ?? '',
      dciDosage: json['dci_dosage'] ?? '',
      formePharmaceutique: json['forme_pharmaceutique'] ?? '',
      classeTherapeutique: json['classe_therapeutique'] ?? '',
      statutOrdonnance: json['statut_ordonnance'] ?? '',
      statutActivite: json['statut_activite'] ?? '',
      numeroAmm: json['numero_amm'] ?? '',
      dateEmission: json['date_emission'] ?? '',
      dateExpiration: json['date_expiration'] ?? '',
      deviseTarif: json['devise_tarif'] ?? '',
      fabricant: json['fabricant'] ?? '',
      distributeur: json['distributeur'] ?? '',
      paysOrigine: json['pays_origine'] ?? '',
      conditionnement: json['conditionnement'] ?? '',
    );
  }
}
```

---

### Étape 2 : Service de Récupération (API ou Asset Local)

#### Option A : Via une API REST (ou fichier JSON statique hébergé)
Ajoutez `http` dans `pubspec.yaml` :
```yaml
dependencies:
  flutter:
    sdk: flutter
  http: ^1.2.0
```

Service Dart :
```dart
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'medicament.dart';

class MedicamentService {
  static const String baseUrl = 'http://10.0.2.2:8000'; // Émulateur Android

  static Future<List<Medicament>> fetchMedicaments({String query = '', int page = 1}) async {
    try {
      final uri = Uri.parse('$baseUrl/medicaments?q=$query&page=$page&limit=20');
      final response = await http.get(uri);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final List list = data['data'] ?? [];
        return list.map((item) => Medicament.fromJson(item)).toList();
      } else {
        throw Exception('Erreur de chargement: ${response.statusCode}');
      }
    } catch (e) {
      print('Erreur réseau: $e');
      return [];
    }
  }
}
```

#### Option B : 100% Hors-ligne (Chargement depuis les Assets Flutter)
1. Copiez `medicaments_rdc.json` dans le dossier `assets/` de votre projet `pharmaflow`.
2. Déclarez-le dans `pubspec.yaml` :
   ```yaml
   flutter:
     assets:
       - assets/medicaments_rdc.json
   ```
3. Chargez et filtrez en Dart :
   ```dart
   import 'dart:convert';
   import 'package:flutter/services.dart';
   import 'medicament.dart';

   class LocalMedicamentService {
     static List<Medicament>? _cache;

     static Future<List<Medicament>> chargerTous() async {
       if (_cache != null) return _cache!;
       final String jsonString = await rootBundle.loadString('assets/medicaments_rdc.json');
       final List<dynamic> list = json.decode(jsonString);
       _cache = list.map((item) => Medicament.fromJson(item)).toList();
       return _cache!;
     }

     static Future<List<Medicament>> rechercher(String query) async {
       final medicaments = await chargerTous();
       if (query.isEmpty) return medicaments.take(50).toList();
       
       final q = query.toLowerCase();
       return medicaments.where((m) =>
         m.nomCommercial.toLowerCase().contains(q) ||
         m.dciDosage.toLowerCase().contains(q) ||
         m.fabricant.toLowerCase().contains(q)
       ).take(50).toList();
     }
   }
   ```
