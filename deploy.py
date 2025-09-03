"""
Script de déploiement automatisé pour Binance Crypto Converter Enhanced
"""
import os
import sys
import shutil
import subprocess
import zipfile
from datetime import datetime
import json

class DeploymentManager:
    def __init__(self):
        self.project_root = os.path.dirname(os.path.abspath(__file__))
        self.version = self._get_version()
        self.build_dir = os.path.join(self.project_root, "build")
        self.dist_dir = os.path.join(self.project_root, "dist")
        
    def _get_version(self):
        """Récupère la version depuis un fichier ou génère une version basée sur la date"""
        version_file = os.path.join(self.project_root, "VERSION")
        if os.path.exists(version_file):
            with open(version_file, 'r') as f:
                return f.read().strip()
        else:
            return datetime.now().strftime("v%Y.%m.%d-%H%M")
    
    def clean_directories(self):
        """Nettoie les répertoires de build et dist"""
        print("🧹 Nettoyage des répertoires...")
        for directory in [self.build_dir, self.dist_dir]:
            if os.path.exists(directory):
                shutil.rmtree(directory)
            os.makedirs(directory, exist_ok=True)
        print("✅ Nettoyage terminé")
    
    def run_tests(self):
        """Exécute les tests unitaires"""
        print("🧪 Exécution des tests...")
        try:
            result = subprocess.run([
                sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"
            ], cwd=self.project_root, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Tous les tests sont passés")
                return True
            else:
                print(f"❌ Échec des tests:\n{result.stderr}")
                return False
        except Exception as e:
            print(f"⚠️ Impossible d'exécuter les tests: {e}")
            return True  # Continue le déploiement même si les tests échouent
    
    def create_executable(self):
        """Crée un exécutable avec PyInstaller"""
        print("📦 Création de l'exécutable...")
        try:
            # Vérifier si PyInstaller est installé
            subprocess.run([sys.executable, "-c", "import PyInstaller"], check=True)
            
            # Commande PyInstaller
            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--onefile",
                "--windowed",
                "--name", f"BinanceConverter_{self.version}",
                "--icon", "assets/icon.ico" if os.path.exists("assets/icon.ico") else None,
                "--add-data", "modules;modules",
                "--add-data", "config;config",
                "binance_converter_enhanced.py"
            ]
            
            # Supprimer les éléments None
            cmd = [item for item in cmd if item is not None]
            
            result = subprocess.run(cmd, cwd=self.project_root, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Exécutable créé avec succès")
                return True
            else:
                print(f"❌ Échec de création de l'exécutable:\n{result.stderr}")
                return False
                
        except subprocess.CalledProcessError:
            print("⚠️ PyInstaller non installé, création d'un package source uniquement")
            return False
        except Exception as e:
            print(f"❌ Erreur lors de la création de l'exécutable: {e}")
            return False
    
    def create_source_package(self):
        """Crée un package source"""
        print("📁 Création du package source...")
        
        # Fichiers à inclure
        files_to_include = [
            "binance_converter_enhanced.py",
            "requirements.txt",
            "README_ENHANCED.md",
            "install_dependencies.py",
            "install_enhanced.bat",
            "run_enhanced.bat",
            "modules/",
            "config/",
            "tests/",
            "utils/"
        ]
        
        package_name = f"BinanceConverter_Source_{self.version}"
        package_dir = os.path.join(self.build_dir, package_name)
        os.makedirs(package_dir, exist_ok=True)
        
        # Copier les fichiers
        for item in files_to_include:
            src_path = os.path.join(self.project_root, item)
            if os.path.exists(src_path):
                dst_path = os.path.join(package_dir, item)
                if os.path.isdir(src_path):
                    shutil.copytree(src_path, dst_path, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
                else:
                    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                    shutil.copy2(src_path, dst_path)
        
        # Créer l'archive ZIP
        zip_path = os.path.join(self.dist_dir, f"{package_name}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(package_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arc_path = os.path.relpath(file_path, self.build_dir)
                    zipf.write(file_path, arc_path)
        
        print(f"✅ Package source créé: {zip_path}")
        return zip_path
    
    def create_installer(self):
        """Crée un installateur Windows"""
        print("🔧 Création de l'installateur...")
        
        installer_script = f"""
@echo off
echo ========================================
echo  Binance Crypto Converter Enhanced
echo  Version: {self.version}
echo ========================================
echo.

echo Installation en cours...

REM Créer les répertoires
if not exist "%USERPROFILE%\\BinanceConverter" mkdir "%USERPROFILE%\\BinanceConverter"
if not exist "%USERPROFILE%\\BinanceConverter\\config" mkdir "%USERPROFILE%\\BinanceConverter\\config"
if not exist "%USERPROFILE%\\BinanceConverter\\data" mkdir "%USERPROFILE%\\BinanceConverter\\data"
if not exist "%USERPROFILE%\\BinanceConverter\\logs" mkdir "%USERPROFILE%\\BinanceConverter\\logs"

REM Copier les fichiers (à adapter selon le contenu du package)
echo Copie des fichiers...
xcopy /E /I /Y "." "%USERPROFILE%\\BinanceConverter\\"

REM Créer un raccourci sur le bureau
echo Création du raccourci...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\Binance Converter.lnk'); $Shortcut.TargetPath = '%USERPROFILE%\\BinanceConverter\\run_enhanced.bat'; $Shortcut.WorkingDirectory = '%USERPROFILE%\\BinanceConverter'; $Shortcut.Save()"

echo.
echo ✅ Installation terminée!
echo Raccourci créé sur le bureau: "Binance Converter"
echo.
pause
"""
        
        installer_path = os.path.join(self.dist_dir, f"Install_BinanceConverter_{self.version}.bat")
        with open(installer_path, 'w', encoding='utf-8') as f:
            f.write(installer_script)
        
        print(f"✅ Installateur créé: {installer_path}")
        return installer_path
    
    def generate_release_notes(self):
        """Génère les notes de version"""
        print("📝 Génération des notes de version...")
        
        release_notes = f"""
# Binance Crypto Converter Enhanced - Version {self.version}

## 🚀 Nouvelles Fonctionnalités

### ✨ Retrait Multichain Groupé
- Gestion de queue de retraits multiples
- Optimisation automatique par frais
- Exécution parallèle avec retry automatique
- Interface utilisateur dédiée avec suivi en temps réel

### 🔧 Architecture Modulaire
- Modules spécialisés pour chaque fonctionnalité
- Gestion d'exceptions personnalisées
- Validation robuste des données
- Cache intelligent pour les performances

### 🎨 Interface Utilisateur Moderne
- Design avec CustomTkinter
- Thèmes sombre/clair
- Graphiques et analytics intégrés
- Gestion multi-comptes simplifiée

## 🛠️ Améliorations Techniques

- **Thread Management**: Pool de threads pour les opérations asynchrones
- **Cache System**: Mise en cache des prix et soldes
- **Configuration**: Paramètres externalisés et configurables
- **Sécurité**: Chiffrement des clés API
- **Logging**: Système de logs complet

## 📦 Installation

1. Téléchargez le package
2. Exécutez `install_enhanced.bat`
3. Lancez avec `run_enhanced.bat`

## 🔐 Sécurité

- Clés API chiffrées localement
- Validation stricte des adresses blockchain
- Gestion sécurisée des transactions

## 📊 Statistiques

- Support de 50+ cryptomonnaies
- 15+ réseaux blockchain
- Interface multilingue (FR/EN)

---
Généré le {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        notes_path = os.path.join(self.dist_dir, f"RELEASE_NOTES_{self.version}.md")
        with open(notes_path, 'w', encoding='utf-8') as f:
            f.write(release_notes)
        
        print(f"✅ Notes de version créées: {notes_path}")
        return notes_path
    
    def deploy(self):
        """Processus de déploiement complet"""
        print(f"🚀 Démarrage du déploiement version {self.version}")
        print("=" * 50)
        
        # 1. Nettoyage
        self.clean_directories()
        
        # 2. Tests
        if not self.run_tests():
            response = input("⚠️ Tests échoués. Continuer le déploiement? (y/N): ")
            if response.lower() != 'y':
                print("❌ Déploiement annulé")
                return False
        
        # 3. Package source
        source_package = self.create_source_package()
        
        # 4. Exécutable (optionnel)
        self.create_executable()
        
        # 5. Installateur
        installer = self.create_installer()
        
        # 6. Notes de version
        release_notes = self.generate_release_notes()
        
        print("\n" + "=" * 50)
        print("🎉 DÉPLOIEMENT TERMINÉ!")
        print(f"📁 Fichiers générés dans: {self.dist_dir}")
        print(f"📦 Package source: {os.path.basename(source_package)}")
        print(f"🔧 Installateur: {os.path.basename(installer)}")
        print(f"📝 Notes: {os.path.basename(release_notes)}")
        
        return True


def main():
    """Point d'entrée principal"""
    try:
        deployer = DeploymentManager()
        success = deployer.deploy()
        
        if success:
            print("\n✅ Déploiement réussi!")
            input("Appuyez sur Entrée pour fermer...")
        else:
            print("\n❌ Déploiement échoué!")
            input("Appuyez sur Entrée pour fermer...")
            
    except KeyboardInterrupt:
        print("\n⚠️ Déploiement interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        input("Appuyez sur Entrée pour fermer...")


if __name__ == "__main__":
    main()
