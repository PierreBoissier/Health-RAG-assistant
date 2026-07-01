# Health RAG Assistant

Assistant conversationnel qui répond à des questions santé en se basant
**uniquement** sur un corpus de documents indexés (RAG), avec citation des
sources. Projet de portfolio conçu pour être déployé de bout en bout :
Docker en local, Kubernetes en "production".

> ⚠️ **Avertissement** : ce projet est une démo technique/pédagogique. Les
> réponses ne constituent pas un avis médical. Le document fourni dans
> `data/raw/` est un texte d'exemple synthétique, pas une source médicale
> réelle — voir la section [Sources de données](#sources-de-données).

## Architecture

```
                    ┌─────────────┐
   data/raw/  ───▶  │  ingestion  │ ── chunking + embeddings ──▶ ┌─────────┐
 (.txt / .pdf)      └─────────────┘                              │ Qdrant  │
                                                                  └────┬────┘
                                                                       │ retrieval
                    ┌─────────────┐        ┌─────────────┐            │
    utilisateur ──▶ │  frontend   │ ─────▶ │     api     │◀───────────┘
                    │ (Streamlit) │        │  (FastAPI)  │
                    └─────────────┘        └──────┬──────┘
                                                   │ génération + citations
                                            ┌──────▼──────┐
                                            │  LLM         │  (Ollama gratuit
                                            │  provider    │   ou Claude API,
                                            └─────────────┘   au choix)
```

- **ingestion** : charge les documents (`.txt`/`.pdf`), les découpe en chunks
  avec chevauchement (`common/chunking.py`), les vectorise (`common/embeddings.py`,
  modèle multilingue `intfloat/multilingual-e5-base`) et les indexe dans Qdrant.
- **api** (FastAPI) : reçoit une question, récupère les chunks les plus proches
  dans Qdrant, construit un contexte numéroté, et demande au LLM configuré de
  répondre strictement à partir de ce contexte avec citations `[1]`, `[2]`, ...
- **frontend** (Streamlit) : interface de chat qui appelle l'API et affiche les
  sources utilisées.
- **evaluation/** : mesure le *hit rate* du retrieval sur un petit jeu de
  questions étiquetées (`evaluation/testset.json`), pour évaluer la qualité du
  pipeline autrement qu'à l'œil.

## Choix du LLM : gratuit (dev) vs production

`services/api/app/llm.py` définit une interface `LLMProvider` avec deux
implémentations interchangeables via la variable d'env `LLM_PROVIDER` — le
reste du code (`rag.py`) ne dépend d'aucune des deux :

| `LLM_PROVIDER` | Backend | Coût | Où |
|---|---|---|---|
| `ollama` (défaut) | Modèle open-source self-hosted (`qwen2.5:1.5b` par défaut, ~1 Go RAM) tournant dans son propre conteneur | Gratuit, aucune clé API | Dev, démo, portfolio |
| `anthropic` | Claude API | Payant (clé `ANTHROPIC_API_KEY`) | Production (meilleure qualité/latence) |

Basculer en "production" ne demande donc que de changer `LLM_PROVIDER=anthropic`
et de fournir `ANTHROPIC_API_KEY` (dans `.env` ou le `Secret` k8s) — aucun
changement de code.

## Lancer en local (Docker Compose)

```bash
cp .env.example .env        # LLM_PROVIDER=ollama par défaut, pas de clé requise
docker compose up --build -d qdrant ollama
docker compose run --rm ollama-pull    # télécharge le modèle (une seule fois, ~2 Go)
docker compose run --rm ingestion      # indexe data/raw/ dans Qdrant
docker compose up --build -d api frontend
```

- Frontend : http://localhost:8501
- API : http://localhost:8000/docs
- Qdrant : http://localhost:6333/dashboard

Sur CPU, compte quelques secondes à ~1 minute par réponse selon la machine.

Le modèle par défaut (`qwen2.5:1.5b`) est volontairement petit (~1 Go de RAM)
pour tourner sur une machine modeste ou une VM Docker Desktop peu dotée en
mémoire. Si ta machine a plus de RAM disponible (4 Go+ pour la VM Docker
Desktop), tu peux passer à un modèle plus qualitatif, par exemple
`OLLAMA_MODEL=llama3.2` (3B, ~2 Go) ou `mistral` (7B, ~5 Go) dans `.env`
(relance `ollama-pull` après changement). Si tu vois le conteneur `ollama`
tuer son process avec `signal: killed` dans les logs, c'est un OOM : le
modèle choisi est trop gros pour la mémoire allouée — reviens à un modèle
plus petit ou augmente la mémoire de la VM Docker Desktop.

## Déployer sur Kubernetes

Testable en local avec [kind](https://kind.sigs.k8s.io/) ou minikube (pas
besoin de cluster cloud payant pour la démo) :

```bash
kind create cluster
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
cp k8s/secret.example.yaml k8s/secret.yaml   # optionnel si LLM_PROVIDER=ollama, ne pas commit
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/qdrant.yaml
kubectl apply -f k8s/ollama.yaml             # backend LLM gratuit (skip si LLM_PROVIDER=anthropic)
kubectl wait --for=condition=available deployment/ollama -n health-rag --timeout=120s
kubectl create job --from=cronjob/ollama-pull ollama-pull-manual -n health-rag
kubectl apply -f k8s/api.yaml
kubectl apply -f k8s/frontend.yaml
kubectl apply -f k8s/ingestion-cronjob.yaml
kubectl apply -f k8s/ingress.yaml    # nécessite ingress-nginx installé
```

Les images `ghcr.io/pierreboissier/health-rag-*` référencées dans les
manifests sont construites et poussées automatiquement par la CI
(`.github/workflows/ci.yml`) à chaque push sur `main`. Pour un premier test,
tu peux aussi builder les images en local et les charger dans le cluster kind
(`kind load docker-image ...`).

Le pipeline d'ingestion tourne une première fois en `Job` manuel, puis chaque
nuit via le `CronJob` pour absorber de nouveaux documents :

```bash
kubectl create job --from=cronjob/ingestion ingestion-manual-run -n health-rag
```

## Évaluation du RAG

```bash
pip install -r evaluation/requirements.txt
python evaluation/eval_rag.py
```

Calcule le taux de succès du retrieval (le bon document ressort-il dans le
top-k ?) sur `evaluation/testset.json`. À enrichir avec plus de questions et,
idéalement, une métrique de fidélité (faithfulness) via LLM-judge une fois
que le corpus contient de vraies sources.

## Sources de données

Le fichier `data/raw/sample_diabete_type2.txt` est un texte **synthétique**
généré pour que le pipeline tourne de bout en bout sans dépendance externe.
Pour en faire un vrai projet de portfolio, remplace-le par des documents
réels et correctement sourcés, par exemple :

- [HAS](https://www.has-sante.fr) — recommandations de bonne pratique (PDF)
- [OMS / WHO](https://www.who.int) — fiches d'information
- [Orphanet](https://www.orphanet.fr) — maladies rares
- Résumés d'articles [PubMed](https://pubmed.ncbi.nlm.nih.gov/) en open access

Vérifie toujours les conditions de réutilisation de chaque source, et garde
une trace (titre, date, URL) dans les métadonnées de chunk pour que les
citations générées par l'assistant soient vérifiables.

## Roadmap possible

- Reranking des chunks récupérés (ex. cross-encoder) avant génération
- Authentification sur l'API si exposée publiquement
- Dashboard Grafana (latence, coût tokens, hit rate de retrieval)
- Passage à un LLM-judge pour la faithfulness dans `evaluation/`
- Helm chart à la place des manifests bruts si le nombre de services grandit
