"""
Module de cache pour Binance Solana Converter Pro
Gère la mise en cache des prix et données API pour optimiser les performances
"""

import time
import threading
import json
import os
from typing import Any, Optional, Dict, Tuple
from datetime import datetime, timedelta

class CacheManager:
    """Gestionnaire de cache thread-safe avec expiration"""
    
    def __init__(self, default_ttl: int = 300, cache_file: str = None):
        """
        Initialise le gestionnaire de cache
        
        Args:
            default_ttl: Durée de vie par défaut en secondes (5 minutes)
            cache_file: Fichier pour persister le cache (optionnel)
        """
        self.default_ttl = default_ttl
        self.cache_file = cache_file
        self.cache: Dict[str, Tuple[Any, float]] = {}  # key -> (value, expiry_time)
        self.lock = threading.RLock()
        
        # Charger le cache depuis le fichier si spécifié
        if cache_file:
            self._load_cache()
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Récupère une valeur du cache
        
        Args:
            key: Clé de cache
            default: Valeur par défaut si non trouvée ou expirée
            
        Returns:
            Valeur cachée ou valeur par défaut
        """
        with self.lock:
            if key not in self.cache:
                return default
                
            value, expiry_time = self.cache[key]
            
            # Vérifier l'expiration
            if time.time() > expiry_time:
                del self.cache[key]
                return default
                
            return value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Stocke une valeur dans le cache
        
        Args:
            key: Clé de cache
            value: Valeur à stocker
            ttl: Durée de vie en secondes (utilise default_ttl si None)
        """
        ttl = ttl or self.default_ttl
        expiry_time = time.time() + ttl
        
        with self.lock:
            self.cache[key] = (value, expiry_time)
            
        # Sauvegarder si un fichier est configuré
        if self.cache_file:
            self._save_cache()
    
    def delete(self, key: str) -> bool:
        """
        Supprime une entrée du cache
        
        Args:
            key: Clé à supprimer
            
        Returns:
            True si supprimée, False si non trouvée
        """
        with self.lock:
            if key in self.cache:
                del self.cache[key]
                return True
            return False
    
    def clear(self) -> None:
        """Vide tout le cache"""
        with self.lock:
            self.cache.clear()
            
        if self.cache_file:
            self._save_cache()
    
    def cleanup_expired(self) -> int:
        """
        Nettoie les entrées expirées
        
        Returns:
            Nombre d'entrées supprimées
        """
        current_time = time.time()
        expired_keys = []
        
        with self.lock:
            for key, (_, expiry_time) in self.cache.items():
                if current_time > expiry_time:
                    expired_keys.append(key)
                    
            for key in expired_keys:
                del self.cache[key]
                
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Obtient les statistiques du cache
        
        Returns:
            Dictionnaire avec les stats
        """
        with self.lock:
            current_time = time.time()
            total_entries = len(self.cache)
            expired_entries = sum(1 for _, expiry_time in self.cache.values() 
                                if current_time > expiry_time)
            
            return {
                'total_entries': total_entries,
                'active_entries': total_entries - expired_entries,
                'expired_entries': expired_entries,
                'cache_file': self.cache_file
            }
    
    def _load_cache(self) -> None:
        """Charge le cache depuis le fichier"""
        if not os.path.exists(self.cache_file):
            return
            
        try:
            with open(self.cache_file, 'r') as f:
                data = json.load(f)
                
            # Convertir les données et vérifier l'expiration
            current_time = time.time()
            for key, (value, expiry_time) in data.items():
                if current_time <= expiry_time:
                    self.cache[key] = (value, expiry_time)
                    
        except Exception as e:
            print(f"Erreur lors du chargement du cache: {e}")
    
    def _save_cache(self) -> None:
        """Sauvegarde le cache dans le fichier"""
        if not self.cache_file:
            return
            
        try:
            # Créer le répertoire si nécessaire
            os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
            
            # Nettoyer les entrées expirées avant sauvegarde
            self.cleanup_expired()
            
            with open(self.cache_file, 'w') as f:
                json.dump(dict(self.cache), f)
                
        except Exception as e:
            print(f"Erreur lors de la sauvegarde du cache: {e}")

class PriceCache:
    """Cache spécialisé pour les prix des cryptomonnaies"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.price_ttl = 60  # 1 minute pour les prix
        self.balance_ttl = 30  # 30 secondes pour les soldes
    
    def get_price(self, symbol: str) -> Optional[float]:
        """
        Récupère le prix d'un symbole depuis le cache
        
        Args:
            symbol: Symbole (ex: BTCUSDT)
            
        Returns:
            Prix ou None si non trouvé/expiré
        """
        return self.cache_manager.get(f"price_{symbol}")
    
    def set_price(self, symbol: str, price: float) -> None:
        """
        Stocke le prix d'un symbole dans le cache
        
        Args:
            symbol: Symbole
            price: Prix
        """
        self.cache_manager.set(f"price_{symbol}", price, self.price_ttl)
    
    def get_balance(self, asset: str) -> Optional[float]:
        """
        Récupère le solde d'un asset depuis le cache
        
        Args:
            asset: Asset (ex: BTC)
            
        Returns:
            Solde ou None si non trouvé/expiré
        """
        return self.cache_manager.get(f"balance_{asset}")
    
    def set_balance(self, asset: str, balance: float) -> None:
        """
        Stocke le solde d'un asset dans le cache
        
        Args:
            asset: Asset
            balance: Solde
        """
        self.cache_manager.set(f"balance_{asset}", balance, self.balance_ttl)
    
    def get_usd_value(self, asset: str, amount: float) -> Optional[float]:
        """
        Calcule la valeur USD d'un montant avec cache
        
        Args:
            asset: Asset
            amount: Montant
            
        Returns:
            Valeur USD ou None si prix non disponible
        """
        # Stablecoins
        if asset in ['USDT', 'USDC', 'BUSD']:
            return amount
            
        # Essayer la paire directe
        price = self.get_price(f"{asset}USDT")
        if price:
            return amount * price
            
        # Essayer via BTC
        btc_price = self.get_price(f"{asset}BTC")
        usdt_btc_price = self.get_price("BTCUSDT")
        
        if btc_price and usdt_btc_price:
            return amount * btc_price * usdt_btc_price
            
        return None
    
    def invalidate_prices(self) -> None:
        """Invalide tous les prix en cache"""
        # On ne peut pas itérer et modifier en même temps, donc on collecte les clés
        keys_to_delete = []
        for key in self.cache_manager.cache.keys():
            if key.startswith('price_'):
                keys_to_delete.append(key)
                
        for key in keys_to_delete:
            self.cache_manager.delete(key)
    
    def invalidate_balances(self) -> None:
        """Invalide tous les soldes en cache"""
        keys_to_delete = []
        for key in self.cache_manager.cache.keys():
            if key.startswith('balance_'):
                keys_to_delete.append(key)
                
        for key in keys_to_delete:
            self.cache_manager.delete(key)

# Instances globales
_cache_manager = None
_price_cache = None

def get_cache_manager() -> CacheManager:
    """Obtient l'instance globale du gestionnaire de cache"""
    global _cache_manager
    if _cache_manager is None:
        cache_file = os.path.join('data', 'cache.json')
        _cache_manager = CacheManager(cache_file=cache_file)
    return _cache_manager

def get_price_cache() -> PriceCache:
    """Obtient l'instance globale du cache de prix"""
    global _price_cache
    if _price_cache is None:
        _price_cache = PriceCache(get_cache_manager())
    return _price_cache
