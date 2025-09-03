# 🚀 Binance Crypto Converter Enhanced

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)]()

**Application avancée de conversion et retrait de cryptomonnaies avec interface moderne et fonctionnalités multichain.**

## ✨ Fonctionnalités Principales

### 🔄 **Retrait Multichain Groupé**
- **Gestion de queue** : Ajout/suppression de retraits en lot
- **Optimisation automatique** : Tri par frais et priorité
- **Exécution parallèle** : Pool de threads avec retry automatique
- **Suivi temps réel** : Barre de progression et statistiques live

### 🎨 **Interface Moderne**
- **Design CustomTkinter** : Interface élégante et responsive
- **Thèmes** : Mode sombre/clair
- **Navigation intuitive** : Onglets organisés
- **Graphiques intégrés** : Analytics et visualisations

### 🔐 **Sécurité Avancée**
- **Chiffrement AES** : Clés API stockées de manière sécurisée
- **Validation stricte** : Vérification des adresses blockchain
- **Logging complet** : Traçabilité de toutes les opérations
- **Gestion d'erreurs** : Exceptions personnalisées

### 🏗️ **Architecture Modulaire**
- **11 modules spécialisés** : Code organisé et maintenable
- **Cache intelligent** : Optimisation des performances
- **Thread management** : Opérations asynchrones sécurisées
- **Configuration externalisée** : Paramètres flexibles

## 🛠️ Installation

### Prérequis
- **Python 3.8+** (Testé avec Python 3.13.7)
- **Windows 10/11** (Support principal)
- **Connexion Internet** pour l'API Binance

### Installation Automatique

1. **Cloner le repository**
   ```bash
   git clone https://github.com/votre-username/binance-crypto-converter-enhanced.git
   cd binance-crypto-converter-enhanced
   ```

2. **Lancer l'installation automatique**
   ```batch
   install_enhanced.bat
   ```
   
   Ou manuellement :
   ```bash
   python install_dependencies.py
   ```

### Installation Manuelle

1. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

2. **Créer les répertoires nécessaires**
   ```bash
   mkdir logs
   ```

## 🚀 Utilisation

### Démarrage Rapide

```batch
run_enhanced.bat
```

Ou directement :
```bash
python binance_converter_enhanced.py
```

### Configuration Initiale

1. **Première connexion** : Entrez vos clés API Binance
2. **Sélection du thème** : Choisissez entre mode sombre/clair
3. **Configuration réseau** : Activez les réseaux souhaités

### Retrait Multichain

1. **Accéder à l'onglet** "Retrait Multichain"
2. **Ajouter des retraits** : Asset, montant, adresse, réseau, priorité
3. **Optimiser** (optionnel) : Réorganise par frais croissants
4. **Exécuter** : Lance tous les retraits simultanément

## 📊 Réseaux Supportés

| Réseau | Asset Examples | Validation |
|--------|---------------|------------|
| **Bitcoin (BTC)** | BTC | Base58 + Checksum |
| **Ethereum (ETH)** | ETH, USDT, USDC | EIP-55 Checksum |
| **Binance Smart Chain (BSC)** | BNB, BUSD | EIP-55 Checksum |
| **Polygon (MATIC)** | MATIC, USDC | EIP-55 Checksum |
| **Solana (SOL)** | SOL, USDC | Base58 Validation |
| **Avalanche (AVAX)** | AVAX | EIP-55 Checksum |
| **Arbitrum (ARB)** | ARB, ETH | EIP-55 Checksum |
| **Optimism (OP)** | OP, ETH | EIP-55 Checksum |

## 🧪 Tests

### Exécuter les tests
```bash
run_tests.bat
```

Ou manuellement :
```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

### Tests Inclus
- ✅ **Validation des données** : Montants, adresses, réseaux
- ✅ **Gestionnaire multichain** : Ajout, suppression, optimisation
- ✅ **Imports des modules** : Vérification des dépendances
- ✅ **Création d'objets** : Tests de base des classes

## 📦 Déploiement

### Créer un package de distribution
```bash
python deploy.py
```

Génère automatiquement :
- **Package source** (.zip)
- **Exécutable** (PyInstaller)
- **Installateur Windows** (.bat)
- **Notes de version** (.md)

## 🔧 Configuration

### Structure des fichiers
```
binance-crypto-converter-enhanced/
├── binance_converter_enhanced.py    # Application principale
├── modules/                         # Modules spécialisés
│   ├── exceptions.py               # Gestion d'erreurs
│   ├── validators.py               # Validation des données
│   ├── multichain_manager.py       # Retraits groupés
│   ├── cache_manager.py            # Cache intelligent
│   └── ...                         # Autres modules
├── tests/                          # Tests unitaires
├── logs/                           # Fichiers de log
├── requirements.txt                # Dépendances Python
└── README.md                       # Documentation
```

### Variables d'environnement (optionnel)
```bash
BINANCE_API_KEY=your_api_key
BINANCE_SECRET_KEY=your_secret_key
```

## 🛡️ Sécurité

### Bonnes Pratiques
- **Clés API** : Permissions limitées (retrait uniquement)
- **Adresses** : Toujours vérifier avant confirmation
- **Montants** : Commencer par de petits tests
- **Réseaux** : Vérifier la compatibilité asset/réseau

### Permissions API Binance Requises
- ✅ **Enable Reading** (Lecture des soldes)
- ✅ **Enable Withdrawals** (Retraits)
- ❌ **Enable Trading** (Non requis)
- ❌ **Enable Futures** (Non requis)

## 📈 Performances

### Optimisations
- **Cache** : Prix et soldes mis en cache (5 min)
- **Threads** : Pool limité à 3 retraits simultanés
- **Retry** : 3 tentatives automatiques avec délai
- **Validation** : Pré-validation avant API calls

### Limites Recommandées
- **Retraits simultanés** : Maximum 10
- **Fréquence** : Délai de 2s entre retraits
- **Montants** : Respecter les minimums Binance

## 🤝 Contribution

### Développement
1. **Fork** le repository
2. **Créer une branche** : `git checkout -b feature/nouvelle-fonctionnalite`
3. **Commit** : `git commit -m "Ajout nouvelle fonctionnalité"`
4. **Push** : `git push origin feature/nouvelle-fonctionnalite`
5. **Pull Request** : Créer une PR détaillée

### Standards de Code
- **PEP 8** : Style Python standard
- **Type hints** : Annotations de type
- **Docstrings** : Documentation des fonctions
- **Tests** : Couverture des nouvelles fonctionnalités

## 📝 Changelog

### v2025.01.03 - Latest
- ✨ **Nouveau** : Retrait multichain groupé
- 🔧 **Amélioré** : Architecture modulaire complète
- 🎨 **Nouveau** : Interface CustomTkinter moderne
- 🛡️ **Amélioré** : Sécurité et validation renforcées
- 📊 **Nouveau** : Analytics et graphiques intégrés

[Voir le changelog complet](CHANGELOG.md)

## 📄 License

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 🆘 Support

### Issues GitHub
Pour signaler un bug ou demander une fonctionnalité : [Issues](https://github.com/votre-username/binance-crypto-converter-enhanced/issues)

### Documentation
- **README Détaillé** : [README_ENHANCED.md](README_ENHANCED.md)
- **API Binance** : [Documentation officielle](https://binance-docs.github.io/apidocs/)

## ⚠️ Disclaimer

**Cet outil est fourni "tel quel" sans garantie. L'utilisation se fait à vos propres risques. Toujours vérifier les transactions avant confirmation. Les développeurs ne sont pas responsables des pertes financières.**

---

<div align="center">

**⭐ Si ce projet vous aide, n'hésitez pas à lui donner une étoile ! ⭐**

Made with ❤️ for the crypto community

</div>
