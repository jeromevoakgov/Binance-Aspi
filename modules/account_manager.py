"""
Module de gestion multi-comptes pour Binance Solana Converter Pro
Permet de gérer plusieurs profils API Binance
"""

import json
import os
import logging
from datetime import datetime
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class AccountManager:
    """Gestionnaire de comptes Binance"""
    
    def __init__(self, config_dir='config'):
        self.config_dir = config_dir
        self.accounts_file = os.path.join(config_dir, 'accounts.json')
        self.accounts = {}
        self.active_account = None
        self.encryption_key = None
        self.load_accounts()
        
    def generate_encryption_key(self, password, salt=None):
        """Génère une clé de chiffrement à partir d'un mot de passe"""
        if salt is None:
            salt = os.urandom(16)  # Salt aléatoire pour la sécurité
        
        self.salt = salt  # Stocker le salt pour le déchiffrement
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        self.encryption_key = key
        return key, salt
        
    def encrypt_data(self, data):
        """Chiffre des données avec la clé actuelle"""
        if not self.encryption_key:
            raise ValueError("Clé de chiffrement non définie")
            
        fernet = Fernet(self.encryption_key)
        return fernet.encrypt(data.encode()).decode()
        
    def decrypt_data(self, encrypted_data):
        """Déchiffre des données avec la clé actuelle"""
        if not self.encryption_key:
            raise ValueError("Clé de chiffrement non définie")
            
        fernet = Fernet(self.encryption_key)
        return fernet.decrypt(encrypted_data.encode()).decode()
        
    def load_accounts(self):
        """Charge les comptes depuis le fichier"""
        if os.path.exists(self.accounts_file):
            try:
                with open(self.accounts_file, 'r') as f:
                    self.accounts = json.load(f)
                logging.info("Comptes chargés avec succès")
            except Exception as e:
                logging.error(f"Erreur lors du chargement des comptes: {e}")
                self.accounts = {}
        else:
            logging.info("Aucun compte existant")
            self.accounts = {}
            
    def save_accounts(self):
        """Sauvegarde les comptes dans le fichier"""
        try:
            os.makedirs(self.config_dir, exist_ok=True)
            with open(self.accounts_file, 'w') as f:
                json.dump(self.accounts, f)
            logging.info("Comptes sauvegardés avec succès")
        except Exception as e:
            logging.error(f"Erreur lors de la sauvegarde des comptes: {e}")
            
    def add_account(self, name, api_key, api_secret, password):
        """
        Ajoute un nouveau compte
        
        Args:
            name: Nom du profil
            api_key: Clé API Binance
            api_secret: Clé secrète API Binance
            password: Mot de passe pour chiffrer les clés
            
        Returns:
            True si le compte a été ajouté, False sinon
        """
        if name in self.accounts:
            logging.error(f"Un compte avec le nom '{name}' existe déjà")
            return False
            
        try:
            # Générer la clé de chiffrement à partir du mot de passe
            key, salt = self.generate_encryption_key(password)
            
            # Chiffrer les clés API
            encrypted_api_key = self.encrypt_data(api_key)
            encrypted_api_secret = self.encrypt_data(api_secret)
            
            # Stocker le compte avec le salt
            self.accounts[name] = {
                'api_key': encrypted_api_key,
                'api_secret': encrypted_api_secret,
                'salt': base64.b64encode(salt).decode(),
                'created_at': datetime.now().isoformat(),
                'last_used': None
            }
            
            self.save_accounts()
            return True
        except Exception as e:
            logging.error(f"Erreur lors de l'ajout du compte: {e}")
            return False
            
    def get_account_credentials(self, name, password):
        """
        Récupère les clés API d'un compte
        
        Args:
            name: Nom du profil
            password: Mot de passe pour déchiffrer les clés
            
        Returns:
            (api_key, api_secret) ou (None, None) en cas d'erreur
        """
        if name not in self.accounts:
            logging.error(f"Compte '{name}' non trouvé")
            return None, None
            
        try:
            # Récupérer le salt stocké
            salt = base64.b64decode(self.accounts[name]['salt'])
            
            # Générer la clé de chiffrement à partir du mot de passe et du salt
            self.generate_encryption_key(password, salt)
            
            # Déchiffrer les clés API
            encrypted_api_key = self.accounts[name]['api_key']
            encrypted_api_secret = self.accounts[name]['api_secret']
            
            api_key = self.decrypt_data(encrypted_api_key)
            api_secret = self.decrypt_data(encrypted_api_secret)
            
            # Mettre à jour la date de dernière utilisation
            self.accounts[name]['last_used'] = datetime.now().isoformat()
            self.save_accounts()
            
            # Définir ce compte comme actif
            self.active_account = name
            
            return api_key, api_secret
        except Exception as e:
            logging.error(f"Erreur lors de la récupération des clés API: {e}")
            return None, None
            
    def remove_account(self, name):
        """
        Supprime un compte
        
        Args:
            name: Nom du profil
            
        Returns:
            True si le compte a été supprimé, False sinon
        """
        if name not in self.accounts:
            logging.error(f"Compte '{name}' non trouvé")
            return False
            
        try:
            del self.accounts[name]
            
            if self.active_account == name:
                self.active_account = None
                
            self.save_accounts()
            return True
        except Exception as e:
            logging.error(f"Erreur lors de la suppression du compte: {e}")
            return False
            
    def list_accounts(self):
        """
        Liste tous les comptes
        
        Returns:
            Liste de dictionnaires contenant les informations des comptes
        """
        account_list = []
        
        for name, data in self.accounts.items():
            account_info = {
                'name': name,
                'created_at': data.get('created_at'),
                'last_used': data.get('last_used'),
                'is_active': (name == self.active_account)
            }
            account_list.append(account_info)
            
        return account_list
        
    def get_active_account(self):
        """
        Retourne le nom du compte actif
        
        Returns:
            Nom du compte actif ou None
        """
        return self.active_account
