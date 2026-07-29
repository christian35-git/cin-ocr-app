# OCR CIN Madagascar

Application de reconnaissance optique de caractères (OCR) pour les cartes
d'identité nationales (CIN) malgaches, avec génération automatique de
formulaires, gestion CRUD et statistiques.

## Architecture

Clean Architecture en couches (Domaine → Application → Infrastructure/API),
avec Strategy Pattern pour le moteur OCR. Voir `architecture.md` pour le
détail complet (diagrammes, mapping SOLID, arborescence commentée).

```
backend/domain/          # Entités métier, aucune dépendance externe
backend/application/     # Interfaces (ports) + cas d'usage
backend/infrastructure/  # PaddleOCR, OpenCV, SQLite, exports PDF/Excel/JSON
backend/api/              # FastAPI (contrôleurs, point d'entrée)
backend/config/           # Settings + Container (injection de dépendances)
backend/tests/             # Tests unitaires (doublures, sans dépendances lourdes)
```

## Démarrage rapide

### Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # puis éditer AUTH_SECRET_KEY / ADMIN_PASSWORD
uvicorn api.main:app --reload
```

L'API est disponible sur `http://localhost:8000`, documentation interactive
sur `http://localhost:8000/docs`.

**Authentification** : toutes les routes sauf `/health` et `/api/auth/login`
exigent un token JWT (`Authorization: Bearer <token>`). Un seul compte
administrateur, configuré via les variables d'environnement
`ADMIN_USERNAME` / `ADMIN_PASSWORD` (par défaut `admin` / `admin123` en
développement local — **à changer avant tout déploiement**). Voir
`backend/.env.example`.

### Tests

```bash
cd backend
pytest tests/unit -v
```

Les tests unitaires n'installent ni PaddleOCR ni OpenCV : ils utilisent des
doublures (`FakeOCRStrategy`, `InMemoryPersonRepository`) respectant les
mêmes interfaces que les implémentations réelles — c'est tout l'intérêt du
Strategy Pattern et du Repository Pattern.

Pour utiliser le vrai moteur PaddleOCR au lieu du mode `FAKE`, changer
`ocr_engine` dans `backend/config/settings.py` sur `OCREngine.PADDLE`
(nécessite `pip install paddleocr paddlepaddle`).

### Frontend

```bash
cd frontend
npm install
npm run dev       # démarre le serveur de dev sur http://localhost:5173
npm run build     # build de production
npm test          # suite de tests Vitest + React Testing Library
```

## Endpoints principaux

| Méthode | Route | Description |
|---|---|---|
| POST | `/api/auth/login` | Connexion, retourne un token JWT (route publique) |
| POST | `/api/documents/extract` | Upload d'une image, retourne les champs extraits |
| GET | `/api/documents/export/{format}` | Export `pdf`, `excel` ou `json` |
| POST | `/api/people` | Enregistrer une personne (vérifie les doublons) |
| GET | `/api/people` | Lister les personnes (pagination) |
| GET | `/api/people/{id}` | Récupérer une personne |
| PUT | `/api/people/{id}` | Modifier une personne |
| DELETE | `/api/people/{id}` | Supprimer une personne |
| GET | `/api/people/check-duplicate/{cin}` | Vérifier un doublon |
| GET | `/api/statistics` | Total, répartition hommes/femmes |

## Points d'extension prévus

- **Nouveau moteur OCR** : implémenter `IOCRStrategy` dans
  `infrastructure/ocr/`, l'enregistrer dans `Container._build_ocr_strategy`.
  Un stub `AIExtractorStrategy` est déjà en place pour un futur modèle IA.
- **Nouveau type de document** (Passeport, Permis) : nouvelle entité dans
  `domain/entities/`, nouveau parser enregistré dans
  `infrastructure/parsing/document_factory.py`.

## À faire ensuite

- Frontend React + Vite (upload, formulaire de vérification, dashboard stats)
- Tests d'intégration bout-en-bout avec de vraies images de CIN
- Authentification si l'application est exposée publiquement
