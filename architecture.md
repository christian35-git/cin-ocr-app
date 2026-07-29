# Architecture — OCR de cartes d'identité malgaches

## 1. Vue d'ensemble

Le projet suit une **Clean Architecture** en couches (inspirée MVC), avec le **Strategy Pattern** comme pilier pour rendre les moteurs OCR interchangeables et extensibles (préparation d'un futur `AIExtractor`, et de futurs types de documents : Passeport, Permis).

**Règle de dépendance** : les couches externes dépendent des couches internes, jamais l'inverse.

```
Infrastructure  →  Application  →  Domaine
(dépend de)         (dépend de)     (ne dépend de rien)
```

---

## 2. Arborescence du projet

```
cin-ocr-app/
├── backend/
│   ├── domain/                      # Cœur métier — aucune dépendance externe
│   │   ├── entities/
│   │   │   ├── person.py            # Entité Person (nom, prénom, sexe, dates...)
│   │   │   ├── document.py          # Entité abstraite Document
│   │   │   └── cin.py               # Entité CIN (hérite de Document)
│   │   ├── value_objects/
│   │   │   ├── cin_number.py        # Value Object avec validation de format
│   │   │   └── date_range.py
│   │   └── exceptions/
│   │       └── domain_exceptions.py # InvalidCINError, DuplicatePersonError...
│   │
│   ├── application/                 # Cas d'usage (orchestration)
│   │   ├── interfaces/              # Ports (abstractions — Dependency Inversion)
│   │   │   ├── i_ocr_strategy.py
│   │   │   ├── i_document_detector.py
│   │   │   ├── i_person_repository.py
│   │   │   └── i_exporter.py
│   │   ├── use_cases/
│   │   │   ├── extract_document_use_case.py
│   │   │   ├── register_person_use_case.py
│   │   │   ├── check_duplicate_use_case.py
│   │   │   ├── get_statistics_use_case.py
│   │   │   └── export_data_use_case.py
│   │   └── dto/
│   │       ├── extraction_result_dto.py
│   │       └── person_dto.py
│   │
│   ├── infrastructure/              # Implémentations concrètes
│   │   ├── ocr/
│   │   │   ├── paddle_ocr_strategy.py     # implémente IOCRStrategy
│   │   │   ├── tesseract_strategy.py      # optionnel
│   │   │   └── ai_extractor_strategy.py   # futur, même interface
│   │   ├── vision/
│   │   │   ├── opencv_card_detector.py    # implémente IDocumentDetector
│   │   │   └── image_preprocessor.py
│   │   ├── parsing/
│   │   │   ├── cin_field_parser.py        # regex/règles → DTO structuré
│   │   │   └── document_factory.py        # Factory : choisit parser/stratégie selon type
│   │   ├── persistence/
│   │   │   ├── sqlite_person_repository.py # implémente IPersonRepository
│   │   │   └── database.py
│   │   └── export/
│   │       ├── pdf_exporter.py            # ReportLab, implémente IExporter
│   │       ├── excel_exporter.py          # Pandas
│   │       └── json_exporter.py
│   │
│   ├── api/                         # Couche présentation (FastAPI)
│   │   ├── controllers/
│   │   │   ├── document_controller.py
│   │   │   ├── person_controller.py
│   │   │   └── statistics_controller.py
│   │   ├── schemas/                 # Pydantic (requêtes/réponses)
│   │   └── main.py
│   │
│   ├── config/
│   │   ├── settings.py
│   │   └── container.py             # Injection de dépendances (assemble les couches)
│   │
│   └── tests/
│       ├── unit/
│       │   ├── domain/
│       │   ├── application/
│       │   └── infrastructure/
│       └── integration/
│
└── frontend/                        # React + Vite
    ├── src/
    │   ├── components/
    │   │   ├── upload/CardUploader.jsx
    │   │   ├── form/PersonForm.jsx
    │   │   └── stats/StatsDashboard.jsx
    │   ├── pages/
    │   │   ├── HomePage.jsx
    │   │   ├── VerifyPage.jsx
    │   │   └── StatsPage.jsx
    │   ├── services/
    │   │   └── apiClient.js
    │   ├── hooks/
    │   │   └── useDocumentExtraction.js
    │   └── App.jsx
    └── vite.config.js
```

---

## 3. Design patterns utilisés

| Pattern | Où | Pourquoi |
|---|---|---|
| **Strategy** | `IOCRStrategy` + `PaddleOCRStrategy`/`TesseractStrategy`/`AIExtractorStrategy` | Changer de moteur OCR sans toucher au reste du code. Prêt pour l'IA. |
| **Factory** | `document_factory.py` | Choisit dynamiquement le bon parser/stratégie selon le type de document (CIN, Passeport, Permis). |
| **Repository** | `IPersonRepository` + `SQLitePersonRepository` | Isole la logique métier de la base de données. Facile de migrer vers PostgreSQL plus tard. |
| **Adapter** | `PDFExporter`, `ExcelExporter`, `JSONExporter` implémentant `IExporter` | Interface unique d'export, peu importe la librairie sous-jacente. |
| **DTO (Data Transfer Object)** | `ExtractionResultDTO`, `PersonDTO` | Transporte les données entre couches sans exposer les entités du domaine. |
| **Dependency Injection** | `config/container.py` | Assemble les implémentations concrètes et les injecte dans les cas d'usage → testabilité maximale. |

---

## 4. Mapping avec SOLID

- **S**ingle Responsibility : chaque use case fait une seule chose (`ExtractDocumentUseCase` n'exporte pas, `ExportDataUseCase` ne détecte pas de carte).
- **O**pen/Closed : ajouter un nouveau moteur OCR = nouvelle classe, zéro modification du code existant.
- **L**iskov Substitution : toute implémentation de `IOCRStrategy` est interchangeable sans casser `DocumentProcessor`.
- **I**nterface Segregation : `IExporter`, `IPersonRepository`, `IOCRStrategy` sont des interfaces fines et spécifiques, pas une interface géante.
- **D**ependency Inversion : les use cases dépendent d'interfaces (`application/interfaces/`), jamais des implémentations (`infrastructure/`).

---

## 5. Flux de traitement (pipeline)

1. **Import** — l'utilisateur charge une photo/scan.
2. **Détection** — `OpenCVCardDetector` localise et redresse la carte.
3. **Prétraitement** — nettoyage d'image (contraste, débruitage) avec Pillow/OpenCV.
4. **Extraction OCR** — la stratégie OCR active (Paddle, Tesseract, ou future IA) lit le texte brut.
5. **Parsing** — `CINFieldParser` structure le texte brut en champs (nom, numéro CIN, dates...).
6. **Validation** — l'utilisateur vérifie/corrige dans le formulaire (frontend React).
7. **Stockage** — sauvegarde via `SQLitePersonRepository`, avec vérification de doublon.
8. **Export** — génération PDF/Excel/JSON à la demande.

---

## 6. Fonctionnalités CRUD et statistiques

- `CheckDuplicateUseCase` : recherche par numéro CIN avant enregistrement.
- `GetStatisticsUseCase` : agrège le nombre total de personnes, répartition hommes/femmes, etc.
- CRUD standard exposé via `PersonController` (Create, Read, Update, Delete) au-dessus du `IPersonRepository`.

---

## 7. Extensibilité prévue

- **Nouveau document** (Passeport, Permis) : nouvelle entité dans `domain/entities/`, nouveau parser dans `infrastructure/parsing/`, enregistré dans `DocumentFactory`. Aucune autre couche à modifier.
- **AIExtractor** : nouvelle classe implémentant `IOCRStrategy`, sélectionnable via configuration (`config/settings.py`) ou injection de dépendances.

---

## 8. Tests

- **Unitaires** : chaque couche testée isolément grâce aux interfaces (mocks pour `IOCRStrategy`, `IPersonRepository`, etc.).
- **Intégration** : pipeline complet testé avec un `FakeOCRStrategy` déterministe pour éviter la dépendance à un vrai modèle OCR dans les tests.
