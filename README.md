# Projet 3 — Application conteneurisée avec ECS Fargate

Déploiement d'une application web conteneurisée sur **AWS ECS Fargate**, avec haute
disponibilité, équilibrage de charge et mise à l'échelle automatique. Toute
l'infrastructure est décrite en code avec **AWS CDK** (Infrastructure as Code).

![Architecture](diagramme.png)

---

## 🎯 Ce que fait le projet

Une petite application **Flask** est empaquetée dans une image **Docker**, publiée
automatiquement dans **ECR**, puis déployée sur un **service ECS Fargate** placé derrière
un **Application Load Balancer**. Le service s'adapte automatiquement à la charge CPU, et
tous les logs remontent dans **CloudWatch**.

L'application expose 3 routes :

| Route | Rôle |
|-------|------|
| `/` | Page d'accueil ; affiche le nom du conteneur qui répond (preuve du load balancing) |
| `/health` | Route de santé appelée par le health check de l'ALB |
| `/load` | Charge le CPU ~15 s pour déclencher l'auto-scaling |

---

## 📁 Structure du projet

```
projet3-ecs-fargate/
├── app/                     # L'application conteneurisée
│   ├── app.py               # Application Flask (3 routes)
│   ├── requirements.txt     # Dépendances (Flask, Gunicorn)
│   ├── Dockerfile           # Recette de l'image Docker
│   └── .dockerignore
├── cdk/                     # L'infrastructure en code (AWS CDK)
│   ├── app.py               # Point d'entrée CDK + étiquetage global
│   ├── la_stack.py          # Définition de toute l'infrastructure
│   ├── requirements.txt     # Dépendances CDK
│   └── cdk.json             # Configuration CDK
├── diagramme.png            # Diagramme d'architecture
└── README.md
```

---

## 🏗️ Architecture (composants CDK)

Le fichier [`cdk/la_stack.py`](cdk/la_stack.py) crée :

- **VPC** avec sous-réseaux **publics** (ALB) et **privés** (tasks Fargate), sur 2 zones
  de disponibilité + 1 NAT Gateway.
- **Cluster ECS** en mode **Fargate** (Container Insights activé pour les métriques).
- **Image Docker** construite depuis `app/` et poussée automatiquement dans **ECR**.
- **Application Load Balancer** public, avec **health check sur `/health`**.
- **Service Fargate** (2 tasks, 256 CPU / 512 Mo) dans les sous-réseaux privés.
- **Auto Scaling** : de **2 à 4 tasks**, cible **50 % de CPU** moyen.
- **CloudWatch Logs** pour les journaux de l'application.
- **Étiquettes** (`Project`, `Owner`, `Environment`, `ManagedBy`) appliquées à toutes
  les ressources.

---

## 🚀 Déploiement

### Prérequis
- AWS CLI configuré (`aws sso login`), région **eu-west-3**
- Docker Desktop démarré (pour construire l'image)
- Node.js + AWS CDK CLI (`npm install -g aws-cdk`)
- Python 3.12+

### Étapes

```bash
cd cdk

# 1) Environnement Python + dépendances
python -m venv .venv
source .venv/Scripts/activate      # Windows (Git Bash)   |  Linux/Mac : source .venv/bin/activate
pip install -r requirements.txt

# 2) Préparer le compte AWS pour CDK (une seule fois par compte/région)
cdk bootstrap

# 3) Vérifier le template généré (optionnel)
cdk synth

# 4) Déployer toute l'infrastructure
cdk deploy
```

À la fin, CDK affiche l'URL publique de l'application (`AppUrl`), par exemple :
```
Projet3EcsFargate.AppUrl = http://Projet3-XXXX.eu-west-3.elb.amazonaws.com
```

---

## 🔥 Démontrer l'auto-scaling

```bash
# Générer de la charge CPU (PowerShell)
1..15 | ForEach-Object { Start-Job { Invoke-WebRequest http://<URL_ALB>/load } }

# Surveiller le nombre de tasks monter (2 -> 4)
aws ecs describe-services --cluster flask-cluster-cdk --services flask-service-cdk \
  --region eu-west-3 --query "services[0].{running:runningCount,desired:desiredCount}"
```

Quand le CPU moyen dépasse 50 %, ECS ajoute des tasks automatiquement (jusqu'à 4). Après
la charge, il revient à 2.

---

## 🧹 Nettoyage

Pour supprimer **toute** l'infrastructure (et arrêter les frais) :

```bash
cd cdk
cdk destroy
```

---

## ✅ Correspondance avec les critères de la grille

| Critère | Où c'est réalisé |
|---------|------------------|
| IaC via AWS CDK / CloudFormation | `cdk/la_stack.py` (CDK génère du CloudFormation) |
| VPC sous-réseaux publics/privés | `ec2.Vpc(...)` avec `SubnetConfiguration` |
| Cluster ECS Fargate | `ecs.Cluster` + `ApplicationLoadBalancedFargateService` |
| Image Docker dans ECR | `ecs.ContainerImage.from_asset("../app")` |
| Application Load Balancer | `public_load_balancer=True` |
| Auto Scaling sur le CPU | `scale_on_cpu_utilization(target=50%)` |
| Logs dans CloudWatch | `ecs.LogDrivers.aws_logs(...)` |
| Application accessible via l'ALB | Output `AppUrl` |
| Ressources étiquetées | `cdk.Tags.of(app).add(...)` dans `cdk/app.py` |
| Code infra + app sur GitHub | Ce dépôt |
