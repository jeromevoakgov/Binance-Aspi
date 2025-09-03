"""
Script d'installation automatique des dépendances pour Binance Converter Enhanced
Installe et configure automatiquement toutes les dépendances nécessaires
"""

import subprocess
import sys
import os
import platform
import importlib
from pathlib import Path

class DependencyInstaller:
    """Gestionnaire d'installation des dépendances"""
    
    def __init__(self):
        self.python_version = sys.version_info
        self.platform = platform.system()
        self.required_packages = [
            'python-binance>=1.0.16',
            'customtkinter>=5.1.2',
            'pillow>=9.4.0',
            'matplotlib>=3.7.0',
            'seaborn>=0.12.2',
            'pandas>=1.5.3',
            'numpy>=1.24.1',
            'plotly>=5.13.0',
            'web3>=6.0.0',
            'eth-utils>=2.1.0',
            'pycoingecko>=2.2.0',
            'validators>=0.20.0',
            'base58>=2.1.1',
            'cryptography>=39.0.0',
            'requests>=2.27.1'
        ]
        
        self.optional_packages = [
            'solana>=0.30.2',
            'bitcoin-utils>=0.5.10',
            'chainside-btcpy>=0.6.5'
        ]
        
    def check_python_version(self):
        """Vérifie la version de Python"""
        print(f"Version Python detectee: {self.python_version.major}.{self.python_version.minor}.{self.python_version.micro}")
        
        if self.python_version < (3, 8):
            print("ERREUR: Python 3.8 ou superieur requis")
            print("   Veuillez mettre a jour Python: https://www.python.org/downloads/")
            return False
        
        print("Version Python compatible")
        return True
    
    def check_pip(self):
        """Vérifie et met à jour pip"""
        print("\nVerification de pip...")
        
        try:
            import pip
            print(f"pip detecte: version {pip.__version__}")
        except ImportError:
            print("pip non trouve, installation...")
            subprocess.check_call([sys.executable, "-m", "ensurepip", "--upgrade"])
        
        # Mettre à jour pip
        print("Mise a jour de pip...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
            print("pip mis a jour")
        except subprocess.CalledProcessError as e:
            print(f"Avertissement: Impossible de mettre a jour pip: {e}")
        
        return True
    
    def install_package(self, package):
        """Installe un package spécifique"""
        print(f"Installation de {package}...")
        
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                package, "--upgrade", "--no-warn-script-location"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            print(f"{package} installe avec succes")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Erreur lors de l'installation de {package}")
            if e.stderr:
                print(f"   Details: {e.stderr.decode()}")
            return False
    
    def check_package_installed(self, package_name):
        """Vérifie si un package est installé"""
        try:
            # Extraire le nom du package (avant >=)
            name = package_name.split('>=')[0].split('==')[0]
            importlib.import_module(name.replace('-', '_'))
            return True
        except ImportError:
            return False
    
    def install_required_packages(self):
        """Installe tous les packages requis"""
        print("\nInstallation des dependances requises...")
        
        failed_packages = []
        
        for package in self.required_packages:
            package_name = package.split('>=')[0]
            
            if self.check_package_installed(package_name):
                print(f"{package_name} deja installe")
                continue
            
            if not self.install_package(package):
                failed_packages.append(package)
        
        return failed_packages
    
    def install_optional_packages(self):
        """Installe les packages optionnels"""
        print("\nInstallation des packages optionnels...")
        
        failed_optional = []
        
        for package in self.optional_packages:
            package_name = package.split('>=')[0]
            
            if self.check_package_installed(package_name):
                print(f"{package_name} deja installe")
                continue
            
            print(f"Tentative d'installation de {package} (optionnel)...")
            if not self.install_package(package):
                failed_optional.append(package)
                print(f"{package} non installe (optionnel)")
        
        return failed_optional
    
    def create_directories(self):
        """Crée les répertoires nécessaires"""
        print("\nCreation des repertoires...")
        
        directories = ['logs', 'data', 'config']
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            print(f"Repertoire '{directory}' cree")
    
    def create_desktop_shortcut(self):
        """Crée un raccourci sur le bureau (Windows uniquement)"""
        if self.platform != "Windows":
            return
        
        try:
            import winshell
            from win32com.client import Dispatch
            
            desktop = winshell.desktop()
            path = os.path.join(desktop, "Binance Converter Enhanced.lnk")
            target = os.path.join(os.getcwd(), "run_enhanced.bat")
            wDir = os.getcwd()
            icon = target
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(path)
            shortcut.Targetpath = target
            shortcut.WorkingDirectory = wDir
            shortcut.IconLocation = icon
            shortcut.save()
            
            print("Raccourci cree sur le bureau")
        except Exception as e:
            print(f"Impossible de creer le raccourci: {e}")
    
    def verify_installation(self):
        """Vérifie que l'installation est complète"""
        print("\nVerification de l'installation...")
        
        critical_modules = [
            'binance', 'customtkinter', 'matplotlib', 
            'pandas', 'numpy', 'cryptography', 'requests'
        ]
        
        missing = []
        for module in critical_modules:
            try:
                importlib.import_module(module)
                print(f"OK {module}")
            except ImportError:
                missing.append(module)
                print(f"X {module} manquant")
        
        return len(missing) == 0
    
    def run_installation(self):
        """Lance l'installation complète"""
        print("INSTALLATION BINANCE CONVERTER ENHANCED")
        print("=" * 50)
        
        # Vérifications préliminaires
        if not self.check_python_version():
            return False
        
        if not self.check_pip():
            return False
        
        # Installation des packages
        failed_required = self.install_required_packages()
        failed_optional = self.install_optional_packages()
        
        # Création des répertoires
        self.create_directories()
        
        # Vérification finale
        if self.verify_installation():
            print("\nINSTALLATION REUSSIE!")
            print("Toutes les dependances sont installees")
            print("Repertoires crees")
            
            if failed_optional:
                print(f"\nPackages optionnels non installes: {', '.join(failed_optional)}")
                print("   L'application fonctionnera sans ces packages")
            
            print("\nVous pouvez maintenant lancer l'application:")
            print("   - Double-cliquez sur 'run_enhanced.bat'")
            print("   - Ou executez: python binance_converter_enhanced.py")
            
            # Créer raccourci
            self.create_desktop_shortcut()
            
            return True
        else:
            print("\nINSTALLATION ECHOUEE")
            if failed_required:
                print(f"Packages critiques manquants: {', '.join(failed_required)}")
            print("Veuillez reessayer ou installer manuellement avec:")
            print("   pip install -r requirements.txt")
            return False

def main():
    """Point d'entrée principal"""
    installer = DependencyInstaller()
    
    try:
        success = installer.run_installation()
        
        if success:
            print("\nInstallation terminee avec succes!")
        else:
            print("\nInstallation echouee!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\nInstallation annulee par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\nErreur inattendue: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
