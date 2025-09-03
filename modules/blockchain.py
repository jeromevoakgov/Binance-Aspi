"""
Module de validation et suivi des transactions blockchain
Supporte plusieurs blockchains: Solana, Ethereum, Bitcoin, Binance Smart Chain, etc.
"""

import re
import logging
import json
import requests
import os
from datetime import datetime
import base58
import hashlib

class BlockchainValidator:
    """Classe pour valider les adresses et suivre les transactions blockchain"""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.transactions_file = os.path.join(data_dir, 'transactions.json')
        self.load_transactions()
        
        # Définir les modèles regex pour valider les adresses
        self.address_patterns = {
            'SOLANA': re.compile(r'^[1-9A-HJ-NP-Za-km-z]{32,44}$'),
            'ETH': re.compile(r'^0x[a-fA-F0-9]{40}$'),
            'BTC': re.compile(r'^(bc1|[13])[a-zA-HJ-NP-Z0-9]{25,39}$'),
            'BSC': re.compile(r'^0x[a-fA-F0-9]{40}$'),  # Même format qu'ETH
            'POLYGON': re.compile(r'^0x[a-fA-F0-9]{40}$'),  # Même format qu'ETH
            'TRC20': re.compile(r'^T[a-zA-HJ-NP-Z0-9]{33}$'),
            'ARBITRUM': re.compile(r'^0x[a-fA-F0-9]{40}$'),  # Même format qu'ETH
        }
        
        # Explorer URLs pour suivre les transactions
        self.explorer_urls = {
            'SOLANA': 'https://explorer.solana.com/tx/{tx}',
            'ETH': 'https://etherscan.io/tx/{tx}',
            'BTC': 'https://blockstream.info/tx/{tx}',
            'BSC': 'https://bscscan.com/tx/{tx}',
            'POLYGON': 'https://polygonscan.com/tx/{tx}',
            'TRC20': 'https://tronscan.org/#/transaction/{tx}',
            'ARBITRUM': 'https://arbiscan.io/tx/{tx}',
        }
        
    def load_transactions(self):
        """Charge l'historique des transactions"""
        if os.path.exists(self.transactions_file):
            try:
                with open(self.transactions_file, 'r') as f:
                    self.transactions = json.load(f)
            except Exception as e:
                logging.error(f"Erreur lors du chargement des transactions: {e}")
                self.transactions = []
        else:
            self.transactions = []
            
    def save_transactions(self):
        """Sauvegarde l'historique des transactions"""
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            with open(self.transactions_file, 'w') as f:
                json.dump(self.transactions, f)
        except Exception as e:
            logging.error(f"Erreur lors de la sauvegarde des transactions: {e}")
            
    def add_transaction(self, tx_data):
        """
        Ajoute une transaction à l'historique
        
        Args:
            tx_data: Dictionnaire contenant les infos de la transaction
                    (doit contenir au moins: asset, network, address, amount, tx_id)
        """
        if not all(k in tx_data for k in ['asset', 'network', 'address', 'amount']):
            logging.error("Données de transaction incomplètes")
            return False
            
        # Ajouter la date et l'heure
        tx_data['timestamp'] = datetime.now().isoformat()
        
        # Ajouter le statut initial
        if 'status' not in tx_data:
            tx_data['status'] = 'pending'
            
        # Ajouter l'URL de l'explorateur si tx_id est présent
        if 'tx_id' in tx_data and tx_data['network'] in self.explorer_urls:
            explorer_url = self.explorer_urls[tx_data['network']]
            tx_data['explorer_url'] = explorer_url.format(tx=tx_data['tx_id'])
            
        # Ajouter au début de la liste (plus récent en premier)
        self.transactions.insert(0, tx_data)
        
        # Sauvegarder les changements
        self.save_transactions()
        return True
        
    def update_transaction_status(self, tx_id, new_status, confirmations=None):
        """Met à jour le statut d'une transaction"""
        for tx in self.transactions:
            if tx.get('tx_id') == tx_id:
                tx['status'] = new_status
                if confirmations is not None:
                    tx['confirmations'] = confirmations
                tx['last_updated'] = datetime.now().isoformat()
                self.save_transactions()
                return True
        return False
        
    def validate_address(self, address, network):
        """
        Valide une adresse pour un réseau blockchain spécifique
        
        Args:
            address: Adresse à valider
            network: Réseau blockchain (SOLANA, ETH, BTC, etc.)
            
        Returns:
            (is_valid, message)
            is_valid: True si l'adresse est valide, False sinon
            message: Message explicatif si l'adresse est invalide
        """
        if not address:
            return False, "Adresse vide"
            
        if network not in self.address_patterns:
            return False, f"Réseau non supporté: {network}"
            
        pattern = self.address_patterns[network]
        
        if not pattern.match(address):
            return False, f"Format d'adresse invalide pour {network}"
            
        # Vérifications supplémentaires spécifiques par blockchain
        if network == 'SOLANA':
            try:
                # Vérifier que l'adresse est du base58 valide
                base58.b58decode(address)
                return True, "Adresse valide"
            except Exception:
                return False, "Adresse Solana invalide (base58 incorrect)"
                
        elif network == 'ETH' or network == 'BSC' or network == 'POLYGON' or network == 'ARBITRUM':
            # Vérification checksum pour ETH et compatibles
            if address == address.lower() or address == address.upper():
                # Si tout en minuscules ou tout en majuscules, pas de checksum
                return True, "Adresse valide (sans checksum)"
            
            try:
                # Vérification simplifiée du checksum
                address_lower = address.lower()
                address_hash = hashlib.sha3_256(address_lower[2:].encode()).hexdigest()
                
                for i in range(0, 40):
                    if (int(address_hash[i], 16) >= 8 and address[i+2].upper() != address[i+2]) or \
                       (int(address_hash[i], 16) < 8 and address[i+2].lower() != address[i+2]):
                        return False, "Checksum ETH invalide"
                        
                return True, "Adresse valide (avec checksum)"
            except Exception:
                return False, "Erreur lors de la vérification du checksum"
                
        elif network == 'BTC':
            # La validation complète BTC est complexe (nécessite btc-utils)
            # On se contente du regex pour une validation basique
            return True, "Adresse valide"
            
        return True, "Adresse valide"
        
    def check_transaction_status(self, tx_id, network):
        """
        Vérifie le statut d'une transaction sur la blockchain
        
        Args:
            tx_id: ID de la transaction
            network: Réseau blockchain
            
        Returns:
            (status, confirmations, message)
        """
        # Cette fonction pourrait être implémentée avec des appels API spécifiques
        # à chaque blockchain, mais pour simplifier on simule une réponse
        # Dans une implémentation réelle, on utiliserait les API des explorateurs
        
        # Simuler une réponse
        import random
        status_options = ['pending', 'confirmed', 'failed']
        status = random.choice(status_options)
        confirmations = random.randint(0, 12) if status != 'failed' else 0
        
        message = f"Transaction {status}"
        if status == 'confirmed':
            message += f" avec {confirmations} confirmations"
            
        # Dans un cas réel, on mettrait à jour notre base de données
        self.update_transaction_status(tx_id, status, confirmations)
        
        return status, confirmations, message
        
    def get_explorer_url(self, tx_id, network):
        """Obtient l'URL de l'explorateur pour une transaction"""
        if network in self.explorer_urls:
            return self.explorer_urls[network].format(tx=tx_id)
        return None
        
    def get_recent_transactions(self, limit=10, asset=None, network=None, status=None):
        """
        Obtient les transactions récentes avec filtres optionnels
        
        Args:
            limit: Nombre maximum de transactions à retourner
            asset: Filtre par asset (optionnel)
            network: Filtre par réseau (optionnel)
            status: Filtre par statut (optionnel)
            
        Returns:
            Liste des transactions filtrées
        """
        filtered = self.transactions
        
        if asset:
            filtered = [tx for tx in filtered if tx.get('asset') == asset]
            
        if network:
            filtered = [tx for tx in filtered if tx.get('network') == network]
            
        if status:
            filtered = [tx for tx in filtered if tx.get('status') == status]
            
        return filtered[:limit]
