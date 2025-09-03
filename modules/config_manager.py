"""
Module de gestion de configuration pour Binance Solana Converter Pro
Centralise tous les paramètres configurables de l'application
"""

import json
import os
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from .exceptions import ConfigurationError

@dataclass
class NetworkConfig:
    """Configuration pour un réseau blockchain"""
    name: str
    display_name: str
    enabled: bool = True
    min_withdrawal_fee: float = 0.0
    max_withdrawal_fee: float = 1000.0
    confirmation_blocks: int = 1
    explorer_url: str = ""

@dataclass
class TradingConfig:
    """Configuration pour le trading"""
    min_trade_amount: float = 0.00000001
    max_trade_amount: float = 1000000.0
    default_slippage: float = 0.001  # 0.1%
    max_slippage: float = 0.05  # 5%
    trading_fee: float = 0.001  # 0.1%

@dataclass
class UIConfig:
    """Configuration de l'interface utilisateur"""
    theme: str = "dark"
    language: str = "fr"
    auto_refresh_interval: int = 30  # secondes
    show_usd_values: bool = True
    decimal_places: int = 8
    window_width: int = 1280
    window_height: int = 900

@dataclass
class SecurityConfig:
    """Configuration de sécurité"""
    session_timeout: int = 3600  # 1 heure
    max_login_attempts: int = 3
    require_2fa: bool = False
    encrypt_local_data: bool = True
    auto_logout: bool = True

@dataclass
class CacheConfig:
    """Configuration du cache"""
    price_cache_ttl: int = 60  # 1 minute
    balance_cache_ttl: int = 30  # 30 secondes
    network_info_cache_ttl: int = 3600  # 1 heure
    max_cache_size: int = 1000
    enable_persistent_cache: bool = True

class ConfigManager:
    """Gestionnaire de configuration centralisé"""
    
    DEFAULT_CONFIG = {
        "networks": {
            "SOLANA": NetworkConfig(
                name="SOLANA",
                display_name="Solana",
                enabled=True,
                min_withdrawal_fee=0.000005,
                max_withdrawal_fee=0.01,
                confirmation_blocks=1,
                explorer_url="https://explorer.solana.com/tx/{tx}"
            ),
            "ETH": NetworkConfig(
                name="ETH",
                display_name="Ethereum",
                enabled=True,
                min_withdrawal_fee=0.005,
                max_withdrawal_fee=0.1,
                confirmation_blocks=12,
                explorer_url="https://etherscan.io/tx/{tx}"
            ),
            "BSC": NetworkConfig(
                name="BSC",
                display_name="Binance Smart Chain",
                enabled=True,
                min_withdrawal_fee=0.0005,
                max_withdrawal_fee=0.01,
                confirmation_blocks=3,
                explorer_url="https://bscscan.com/tx/{tx}"
            ),
            "BTC": NetworkConfig(
                name="BTC",
                display_name="Bitcoin",
                enabled=True,
                min_withdrawal_fee=0.0005,
                max_withdrawal_fee=0.01,
                confirmation_blocks=6,
                explorer_url="https://blockstream.info/tx/{tx}"
            ),
            "POLYGON": NetworkConfig(
                name="POLYGON",
                display_name="Polygon",
                enabled=True,
                min_withdrawal_fee=0.001,
                max_withdrawal_fee=0.1,
                confirmation_blocks=3,
                explorer_url="https://polygonscan.com/tx/{tx}"
            ),
            "ARBITRUM": NetworkConfig(
                name="ARBITRUM",
                display_name="Arbitrum",
                enabled=True,
                min_withdrawal_fee=0.001,
                max_withdrawal_fee=0.05,
                confirmation_blocks=1,
                explorer_url="https://arbiscan.io/tx/{tx}"
            ),
            "TRC20": NetworkConfig(
                name="TRC20",
                display_name="Tron (TRC20)",
                enabled=True,
                min_withdrawal_fee=1.0,
                max_withdrawal_fee=50.0,
                confirmation_blocks=1,
                explorer_url="https://tronscan.org/#/transaction/{tx}"
            )
        },
        "trading": TradingConfig(),
        "ui": UIConfig(),
        "security": SecurityConfig(),
        "cache": CacheConfig()
    }
    
    def __init__(self, config_dir: str = "config"):
        """
        Initialise le gestionnaire de configuration
        
        Args:
            config_dir: Répertoire de configuration
        """
        self.config_dir = config_dir
        self.config_file = os.path.join(config_dir, "app_config.json")
        self.config = {}
        self.load_config()
    
    def load_config(self) -> None:
        """Charge la configuration depuis le fichier"""
        # Commencer avec la configuration par défaut
        self.config = self._serialize_default_config()
        
        # Charger les modifications depuis le fichier
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    
                # Fusionner avec la configuration par défaut
                self._merge_config(self.config, file_config)
                
                logging.info("Configuration chargée avec succès")
            except Exception as e:
                logging.error(f"Erreur lors du chargement de la configuration: {e}")
                raise ConfigurationError(f"Impossible de charger la configuration: {e}")
    
    def save_config(self) -> None:
        """Sauvegarde la configuration dans le fichier"""
        try:
            os.makedirs(self.config_dir, exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
                
            logging.info("Configuration sauvegardée avec succès")
        except Exception as e:
            logging.error(f"Erreur lors de la sauvegarde de la configuration: {e}")
            raise ConfigurationError(f"Impossible de sauvegarder la configuration: {e}")
    
    def get_network_config(self, network: str) -> Optional[Dict[str, Any]]:
        """
        Obtient la configuration d'un réseau
        
        Args:
            network: Nom du réseau
            
        Returns:
            Configuration du réseau ou None si non trouvé
        """
        return self.config.get("networks", {}).get(network)
    
    def get_enabled_networks(self) -> List[str]:
        """
        Obtient la liste des réseaux activés
        
        Returns:
            Liste des noms de réseaux activés
        """
        networks = self.config.get("networks", {})
        return [name for name, config in networks.items() if config.get("enabled", True)]
    
    def set_network_enabled(self, network: str, enabled: bool) -> None:
        """
        Active/désactive un réseau
        
        Args:
            network: Nom du réseau
            enabled: État d'activation
        """
        if "networks" not in self.config:
            self.config["networks"] = {}
            
        if network not in self.config["networks"]:
            raise ConfigurationError(f"Réseau inconnu: {network}")
            
        self.config["networks"][network]["enabled"] = enabled
        self.save_config()
    
    def get_trading_config(self) -> Dict[str, Any]:
        """Obtient la configuration de trading"""
        return self.config.get("trading", {})
    
    def get_ui_config(self) -> Dict[str, Any]:
        """Obtient la configuration de l'interface"""
        return self.config.get("ui", {})
    
    def set_ui_theme(self, theme: str) -> None:
        """
        Définit le thème de l'interface
        
        Args:
            theme: Nom du thème ("light" ou "dark")
        """
        if theme not in ["light", "dark"]:
            raise ConfigurationError(f"Thème invalide: {theme}")
            
        if "ui" not in self.config:
            self.config["ui"] = {}
            
        self.config["ui"]["theme"] = theme
        self.save_config()
    
    def get_security_config(self) -> Dict[str, Any]:
        """Obtient la configuration de sécurité"""
        return self.config.get("security", {})
    
    def get_cache_config(self) -> Dict[str, Any]:
        """Obtient la configuration du cache"""
        return self.config.get("cache", {})
    
    def get_supported_assets(self) -> List[str]:
        """
        Obtient la liste des assets supportés
        
        Returns:
            Liste des symboles d'assets
        """
        # Liste par défaut des assets populaires
        return [
            "BTC", "ETH", "BNB", "SOL", "ADA", "DOT", "LINK", "UNI", "LTC", "BCH",
            "XRP", "DOGE", "MATIC", "AVAX", "ATOM", "FTT", "NEAR", "ALGO", "VET", "ICP",
            "USDT", "USDC", "BUSD", "DAI", "TUSD"
        ]
    
    def get_priority_networks(self) -> List[str]:
        """
        Obtient la liste des réseaux par ordre de priorité (frais croissants)
        
        Returns:
            Liste des réseaux ordonnés par priorité
        """
        return ["TRC20", "BSC", "SOL", "POLYGON", "ARBITRUM", "ETHEREUM", "BTC"]
    
    def reset_to_defaults(self) -> None:
        """Remet la configuration aux valeurs par défaut"""
        self.config = self._serialize_default_config()
        self.save_config()
        logging.info("Configuration remise aux valeurs par défaut")
    
    def _serialize_default_config(self) -> Dict[str, Any]:
        """Sérialise la configuration par défaut en dictionnaire"""
        result = {}
        
        # Sérialiser les réseaux
        result["networks"] = {}
        for name, network_config in self.DEFAULT_CONFIG["networks"].items():
            result["networks"][name] = asdict(network_config)
        
        # Sérialiser les autres sections
        result["trading"] = asdict(self.DEFAULT_CONFIG["trading"])
        result["ui"] = asdict(self.DEFAULT_CONFIG["ui"])
        result["security"] = asdict(self.DEFAULT_CONFIG["security"])
        result["cache"] = asdict(self.DEFAULT_CONFIG["cache"])
        
        return result
    
    def _merge_config(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """
        Fusionne deux configurations (récursif)
        
        Args:
            base: Configuration de base (modifiée en place)
            override: Configuration à fusionner
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value

# Instance globale
_config_manager = None

def get_config_manager() -> ConfigManager:
    """Obtient l'instance globale du gestionnaire de configuration"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager
