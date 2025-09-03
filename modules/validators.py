"""
Module de validation des données pour Binance Solana Converter Pro
Fournit des validateurs robustes pour tous les types de données
"""

import re
import decimal
from typing import Tuple, Optional, List
from .exceptions import ValidationError, InvalidAmountError, InvalidAddressError

class DataValidator:
    """Classe principale de validation des données"""
    
    # Limites par défaut
    MIN_AMOUNT = decimal.Decimal('0.00000001')  # 1 satoshi
    MAX_AMOUNT = decimal.Decimal('1000000')     # 1 million
    
    # Précision maximale (8 décimales)
    MAX_DECIMAL_PLACES = 8
    
    @staticmethod
    def validate_amount(amount_str: str, min_amount: Optional[decimal.Decimal] = None, 
                       max_amount: Optional[decimal.Decimal] = None) -> decimal.Decimal:
        """
        Valide et convertit un montant en Decimal
        
        Args:
            amount_str: Montant sous forme de chaîne
            min_amount: Montant minimum autorisé
            max_amount: Montant maximum autorisé
            
        Returns:
            Decimal: Montant validé
            
        Raises:
            InvalidAmountError: Si le montant est invalide
        """
        if not amount_str or not amount_str.strip():
            raise InvalidAmountError(amount_str, "Montant vide")
        
        try:
            # Nettoyer la chaîne
            cleaned = amount_str.strip().replace(',', '.')
            amount = decimal.Decimal(cleaned)
        except (decimal.InvalidOperation, ValueError):
            raise InvalidAmountError(amount_str, "Format numérique invalide")
        
        # Vérifier que le montant est positif
        if amount <= 0:
            raise InvalidAmountError(amount_str, "Le montant doit être positif")
        
        # Vérifier la précision
        if amount.as_tuple().exponent < -DataValidator.MAX_DECIMAL_PLACES:
            raise InvalidAmountError(amount_str, f"Précision maximale: {DataValidator.MAX_DECIMAL_PLACES} décimales")
        
        # Vérifier les limites
        min_val = min_amount or DataValidator.MIN_AMOUNT
        max_val = max_amount or DataValidator.MAX_AMOUNT
        
        if amount < min_val:
            raise InvalidAmountError(amount_str, f"Montant minimum: {min_val}")
        
        if amount > max_val:
            raise InvalidAmountError(amount_str, f"Montant maximum: {max_val}")
        
        return amount
    
    @staticmethod
    def validate_asset_symbol(symbol: str) -> str:
        """
        Valide un symbole d'asset
        
        Args:
            symbol: Symbole à valider (ex: BTC, ETH)
            
        Returns:
            str: Symbole validé en majuscules
            
        Raises:
            ValidationError: Si le symbole est invalide
        """
        if not symbol or not symbol.strip():
            raise ValidationError("asset_symbol", symbol, "Symbole vide")
        
        cleaned = symbol.strip().upper()
        
        # Vérifier le format (lettres uniquement, 2-10 caractères)
        if not re.match(r'^[A-Z]{2,10}$', cleaned):
            raise ValidationError("asset_symbol", symbol, "Format invalide (2-10 lettres)")
        
        return cleaned
    
    @staticmethod
    def validate_network(network: str, supported_networks: List[str]) -> str:
        """
        Valide un réseau blockchain
        
        Args:
            network: Réseau à valider
            supported_networks: Liste des réseaux supportés
            
        Returns:
            str: Réseau validé
            
        Raises:
            ValidationError: Si le réseau est invalide
        """
        if not network or not network.strip():
            raise ValidationError("network", network, "Réseau vide")
        
        cleaned = network.strip().upper()
        
        if cleaned not in [n.upper() for n in supported_networks]:
            raise ValidationError("network", network, f"Réseaux supportés: {', '.join(supported_networks)}")
        
        return cleaned
    
    @staticmethod
    def validate_api_key(api_key: str) -> str:
        """
        Valide une clé API Binance
        
        Args:
            api_key: Clé API à valider
            
        Returns:
            str: Clé API validée
            
        Raises:
            ValidationError: Si la clé est invalide
        """
        if not api_key or not api_key.strip():
            raise ValidationError("api_key", api_key, "Clé API vide")
        
        cleaned = api_key.strip()
        
        # Vérifier la longueur (les clés Binance font généralement 64 caractères)
        if len(cleaned) < 32 or len(cleaned) > 128:
            raise ValidationError("api_key", "***", "Longueur de clé API invalide")
        
        # Vérifier le format (caractères alphanumériques uniquement)
        if not re.match(r'^[a-zA-Z0-9]+$', cleaned):
            raise ValidationError("api_key", "***", "Format de clé API invalide")
        
        return cleaned
    
    @staticmethod
    def validate_account_name(name: str) -> str:
        """
        Valide un nom de compte
        
        Args:
            name: Nom à valider
            
        Returns:
            str: Nom validé
            
        Raises:
            ValidationError: Si le nom est invalide
        """
        if not name or not name.strip():
            raise ValidationError("account_name", name, "Nom vide")
        
        cleaned = name.strip()
        
        # Vérifier la longueur
        if len(cleaned) < 2 or len(cleaned) > 50:
            raise ValidationError("account_name", name, "Longueur: 2-50 caractères")
        
        # Vérifier le format (lettres, chiffres, espaces, tirets, underscores)
        if not re.match(r'^[a-zA-Z0-9\s\-_]+$', cleaned):
            raise ValidationError("account_name", name, "Caractères autorisés: lettres, chiffres, espaces, -, _")
        
        return cleaned
    
    @staticmethod
    def validate_password(password: str, min_length: int = 8) -> str:
        """
        Valide un mot de passe
        
        Args:
            password: Mot de passe à valider
            min_length: Longueur minimale
            
        Returns:
            str: Mot de passe validé
            
        Raises:
            ValidationError: Si le mot de passe est invalide
        """
        if not password:
            raise ValidationError("password", "***", "Mot de passe vide")
        
        if len(password) < min_length:
            raise ValidationError("password", "***", f"Longueur minimale: {min_length} caractères")
        
        # Vérifier la complexité
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        
        if not (has_upper and has_lower and has_digit):
            raise ValidationError("password", "***", "Doit contenir: majuscule, minuscule, chiffre")
        
        return password

class AddressValidator:
    """Validateur spécialisé pour les adresses blockchain"""
    
    # Patterns regex pour chaque réseau
    ADDRESS_PATTERNS = {
        'SOLANA': re.compile(r'^[1-9A-HJ-NP-Za-km-z]{32,44}$'),
        'ETH': re.compile(r'^0x[a-fA-F0-9]{40}$'),
        'BTC': re.compile(r'^(bc1|[13])[a-zA-HJ-NP-Z0-9]{25,39}$'),
        'BSC': re.compile(r'^0x[a-fA-F0-9]{40}$'),
        'POLYGON': re.compile(r'^0x[a-fA-F0-9]{40}$'),
        'TRC20': re.compile(r'^T[a-zA-HJ-NP-Z0-9]{33}$'),
        'ARBITRUM': re.compile(r'^0x[a-fA-F0-9]{40}$'),
    }
    
    @staticmethod
    def validate_address(address: str, network: str) -> str:
        """
        Valide une adresse blockchain
        
        Args:
            address: Adresse à valider
            network: Réseau blockchain
            
        Returns:
            str: Adresse validée
            
        Raises:
            InvalidAddressError: Si l'adresse est invalide
        """
        if not address or not address.strip():
            raise InvalidAddressError(address, network, "Adresse vide")
        
        cleaned = address.strip()
        
        if network not in AddressValidator.ADDRESS_PATTERNS:
            raise InvalidAddressError(address, network, f"Réseau non supporté: {network}")
        
        pattern = AddressValidator.ADDRESS_PATTERNS[network]
        
        if not pattern.match(cleaned):
            raise InvalidAddressError(address, network, "Format d'adresse invalide")
        
        # Validations spécifiques par réseau
        if network == 'SOLANA':
            return AddressValidator._validate_solana_address(cleaned)
        elif network in ['ETH', 'BSC', 'POLYGON', 'ARBITRUM']:
            return AddressValidator._validate_eth_address(cleaned, network)
        elif network == 'BTC':
            return AddressValidator._validate_btc_address(cleaned)
        elif network == 'TRC20':
            return AddressValidator._validate_tron_address(cleaned)
        
        return cleaned
    
    @staticmethod
    def _validate_solana_address(address: str) -> str:
        """Validation spécifique Solana"""
        try:
            import base58
            base58.b58decode(address)
            return address
        except Exception:
            raise InvalidAddressError(address, "SOLANA", "Encodage base58 invalide")
    
    @staticmethod
    def _validate_eth_address(address: str, network: str) -> str:
        """Validation spécifique Ethereum et compatibles"""
        # Vérification basique du checksum
        if address == address.lower() or address == address.upper():
            return address  # Pas de checksum
        
        try:
            import hashlib
            address_lower = address.lower()
            address_hash = hashlib.sha3_256(address_lower[2:].encode()).hexdigest()
            
            for i in range(0, 40):
                char = address[i + 2]
                if int(address_hash[i], 16) >= 8:
                    if char != char.upper():
                        raise InvalidAddressError(address, network, "Checksum invalide")
                else:
                    if char != char.lower():
                        raise InvalidAddressError(address, network, "Checksum invalide")
            
            return address
        except Exception as e:
            if isinstance(e, InvalidAddressError):
                raise
            raise InvalidAddressError(address, network, "Erreur de validation checksum")
    
    @staticmethod
    def _validate_btc_address(address: str) -> str:
        """Validation spécifique Bitcoin"""
        # Validation basique - une validation complète nécessiterait des libs spécialisées
        return address
    
    @staticmethod
    def _validate_tron_address(address: str) -> str:
        """Validation spécifique Tron"""
        # Validation basique du format
        return address
