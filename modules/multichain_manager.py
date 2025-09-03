"""
Module de gestion des retraits multichain groupés
Permet d'effectuer des retraits simultanés vers plusieurs réseaux blockchain
"""

import threading
import time
import logging
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
from .exceptions import *
from .validators import DataValidator, AddressValidator
from .thread_manager import get_thread_manager
from .config_manager import get_config_manager

@dataclass
class WithdrawalRequest:
    """Représente une demande de retrait"""
    asset: str
    address: str
    network: str
    amount: float
    priority: int = 1  # 1=haute, 2=normale, 3=basse
    max_retries: int = 3
    retry_delay: int = 5  # secondes
    
    def __post_init__(self):
        # Validation automatique lors de la création
        self.asset = DataValidator.validate_asset_symbol(self.asset)
        self.address = AddressValidator.validate_address(self.address, self.network)
        self.amount = float(DataValidator.validate_amount(str(self.amount)))

@dataclass
class WithdrawalResult:
    """Résultat d'un retrait"""
    request: WithdrawalRequest
    success: bool
    tx_id: Optional[str] = None
    error_message: Optional[str] = None
    execution_time: float = 0.0
    retry_count: int = 0

class MultichainManager:
    """Gestionnaire de retraits multichain groupés"""
    
    def __init__(self, binance_client=None):
        self.client = binance_client
        self.config = get_config_manager()
        self.thread_manager = get_thread_manager()
        
        # État des retraits
        self.pending_withdrawals: List[WithdrawalRequest] = []
        self.completed_withdrawals: List[WithdrawalResult] = []
        self.failed_withdrawals: List[WithdrawalResult] = []
        
        # Configuration
        self.max_concurrent_withdrawals = 3
        self.batch_delay = 2  # secondes entre chaque batch
        
        # Callbacks
        self.on_withdrawal_complete = None
        self.on_batch_complete = None
        self.on_progress_update = None
        
    def add_withdrawal(self, asset: str, address: str, network: str, 
                      amount: float, priority: int = 1) -> bool:
        """
        Ajoute un retrait à la queue
        
        Args:
            asset: Cryptomonnaie à retirer
            address: Adresse de destination
            network: Réseau blockchain
            amount: Montant à retirer
            priority: Priorité (1=haute, 2=normale, 3=basse)
            
        Returns:
            True si ajouté avec succès
        """
        try:
            withdrawal = WithdrawalRequest(
                asset=asset,
                address=address,
                network=network,
                amount=amount,
                priority=priority
            )
            
            self.pending_withdrawals.append(withdrawal)
            logging.info(f"Retrait ajouté: {amount} {asset} vers {network}")
            return True
            
        except (ValidationError, InvalidAddressError, InvalidAmountError) as e:
            logging.error(f"Erreur validation retrait: {e}")
            return False
    
    def add_batch_withdrawals(self, withdrawals: List[Dict[str, Any]]) -> int:
        """
        Ajoute plusieurs retraits en lot
        
        Args:
            withdrawals: Liste de dictionnaires avec les paramètres de retrait
            
        Returns:
            Nombre de retraits ajoutés avec succès
        """
        added_count = 0
        
        for withdrawal_data in withdrawals:
            try:
                if self.add_withdrawal(
                    asset=withdrawal_data['asset'],
                    address=withdrawal_data['address'],
                    network=withdrawal_data['network'],
                    amount=withdrawal_data['amount'],
                    priority=withdrawal_data.get('priority', 2)
                ):
                    added_count += 1
            except Exception as e:
                logging.error(f"Erreur ajout retrait batch: {e}")
                
        return added_count
    
    def get_optimal_network_for_asset(self, asset: str) -> Optional[str]:
        """
        Trouve le réseau optimal pour un asset (frais les plus bas)
        
        Args:
            asset: Asset à analyser
            
        Returns:
            Nom du réseau optimal ou None
        """
        networks = self.config.get_enabled_networks()
        network_configs = []
        
        for network in networks:
            config = self.config.get_network_config(network)
            if config and config.get('enabled', True):
                network_configs.append((network, config.get('min_withdrawal_fee', 999)))
        
        if not network_configs:
            return None
            
        # Trier par frais croissants
        network_configs.sort(key=lambda x: x[1])
        return network_configs[0][0]
    
    def optimize_withdrawals(self) -> None:
        """Optimise l'ordre des retraits pour minimiser les frais"""
        if not self.pending_withdrawals:
            return
            
        # Grouper par asset
        asset_groups = {}
        for withdrawal in self.pending_withdrawals:
            asset = withdrawal.asset
            if asset not in asset_groups:
                asset_groups[asset] = []
            asset_groups[asset].append(withdrawal)
        
        # Optimiser chaque groupe
        optimized_withdrawals = []
        
        for asset, withdrawals in asset_groups.items():
            # Trier par priorité puis par montant (plus gros d'abord)
            withdrawals.sort(key=lambda w: (w.priority, -w.amount))
            
            # Suggérer le réseau optimal si pas spécifié
            optimal_network = self.get_optimal_network_for_asset(asset)
            
            for withdrawal in withdrawals:
                # Si le réseau n'est pas optimal, logger une suggestion
                if optimal_network and withdrawal.network != optimal_network:
                    network_config = self.config.get_network_config(withdrawal.network)
                    optimal_config = self.config.get_network_config(optimal_network)
                    
                    current_fee = network_config.get('min_withdrawal_fee', 0)
                    optimal_fee = optimal_config.get('min_withdrawal_fee', 0)
                    
                    if optimal_fee < current_fee:
                        logging.info(f"Suggestion: {asset} via {optimal_network} "
                                   f"(frais: {optimal_fee}) au lieu de {withdrawal.network} "
                                   f"(frais: {current_fee})")
                
                optimized_withdrawals.append(withdrawal)
        
        self.pending_withdrawals = optimized_withdrawals
        logging.info(f"Retraits optimisés: {len(optimized_withdrawals)} dans la queue")
    
    def execute_single_withdrawal(self, withdrawal: WithdrawalRequest) -> WithdrawalResult:
        """
        Exécute un retrait unique
        
        Args:
            withdrawal: Demande de retrait
            
        Returns:
            Résultat du retrait
        """
        start_time = time.time()
        retry_count = 0
        
        while retry_count <= withdrawal.max_retries:
            try:
                if not self.client:
                    raise APIConnectionError("Client Binance non initialisé")
                
                # Effectuer le retrait
                result = self.client.withdraw(
                    coin=withdrawal.asset,
                    address=withdrawal.address,
                    amount=withdrawal.amount,
                    network=withdrawal.network
                )
                
                execution_time = time.time() - start_time
                
                logging.info(f"Retrait réussi: {withdrawal.amount} {withdrawal.asset} "
                           f"vers {withdrawal.network} (TX: {result.get('id')})")
                
                return WithdrawalResult(
                    request=withdrawal,
                    success=True,
                    tx_id=result.get('id'),
                    execution_time=execution_time,
                    retry_count=retry_count
                )
                
            except Exception as e:
                retry_count += 1
                error_msg = str(e)
                
                if retry_count <= withdrawal.max_retries:
                    logging.warning(f"Retrait échoué (tentative {retry_count}): {error_msg}. "
                                  f"Nouvelle tentative dans {withdrawal.retry_delay}s")
                    time.sleep(withdrawal.retry_delay)
                else:
                    logging.error(f"Retrait définitivement échoué après {retry_count-1} tentatives: {error_msg}")
                    
                    execution_time = time.time() - start_time
                    return WithdrawalResult(
                        request=withdrawal,
                        success=False,
                        error_message=error_msg,
                        execution_time=execution_time,
                        retry_count=retry_count - 1
                    )
    
    def execute_batch_withdrawals(self, progress_callback=None) -> Dict[str, Any]:
        """
        Exécute tous les retraits en attente par batch
        
        Args:
            progress_callback: Fonction appelée pour chaque progression
            
        Returns:
            Statistiques d'exécution
        """
        if not self.pending_withdrawals:
            return {"total": 0, "success": 0, "failed": 0, "execution_time": 0}
        
        start_time = time.time()
        
        # Optimiser l'ordre des retraits
        self.optimize_withdrawals()
        
        total_withdrawals = len(self.pending_withdrawals)
        completed_count = 0
        
        logging.info(f"Démarrage batch de {total_withdrawals} retraits")
        
        # Traitement par batch avec limite de concurrence
        with ThreadPoolExecutor(max_workers=self.max_concurrent_withdrawals) as executor:
            
            # Soumettre tous les retraits
            future_to_withdrawal = {
                executor.submit(self.execute_single_withdrawal, withdrawal): withdrawal
                for withdrawal in self.pending_withdrawals
            }
            
            # Traiter les résultats au fur et à mesure
            for future in as_completed(future_to_withdrawal):
                withdrawal = future_to_withdrawal[future]
                
                try:
                    result = future.result()
                    
                    if result.success:
                        self.completed_withdrawals.append(result)
                    else:
                        self.failed_withdrawals.append(result)
                    
                    completed_count += 1
                    
                    # Callback de progression
                    if progress_callback:
                        progress_callback(completed_count, total_withdrawals, result)
                    
                    # Callback de retrait terminé
                    if self.on_withdrawal_complete:
                        self.on_withdrawal_complete(result)
                    
                    # Délai entre retraits pour éviter la surcharge
                    if completed_count < total_withdrawals:
                        time.sleep(self.batch_delay)
                        
                except Exception as e:
                    logging.error(f"Erreur inattendue lors du retrait: {e}")
                    
                    # Créer un résultat d'échec
                    failed_result = WithdrawalResult(
                        request=withdrawal,
                        success=False,
                        error_message=f"Erreur inattendue: {str(e)}"
                    )
                    self.failed_withdrawals.append(failed_result)
                    completed_count += 1
        
        # Vider la queue des retraits en attente
        self.pending_withdrawals.clear()
        
        execution_time = time.time() - start_time
        success_count = len(self.completed_withdrawals)
        failed_count = len(self.failed_withdrawals)
        
        stats = {
            "total": total_withdrawals,
            "success": success_count,
            "failed": failed_count,
            "execution_time": execution_time,
            "success_rate": (success_count / total_withdrawals * 100) if total_withdrawals > 0 else 0
        }
        
        logging.info(f"Batch terminé: {success_count} réussis, {failed_count} échoués "
                    f"en {execution_time:.2f}s (taux de réussite: {stats['success_rate']:.1f}%)")
        
        # Callback de batch terminé
        if self.on_batch_complete:
            self.on_batch_complete(stats)
        
        return stats
    
    def get_withdrawal_summary(self) -> Dict[str, Any]:
        """
        Obtient un résumé des retraits
        
        Returns:
            Dictionnaire avec les statistiques
        """
        return {
            "pending": len(self.pending_withdrawals),
            "completed": len(self.completed_withdrawals),
            "failed": len(self.failed_withdrawals),
            "total_processed": len(self.completed_withdrawals) + len(self.failed_withdrawals)
        }
    
    def clear_history(self) -> None:
        """Efface l'historique des retraits"""
        self.completed_withdrawals.clear()
        self.failed_withdrawals.clear()
        logging.info("Historique des retraits effacé")
    
    def cancel_pending_withdrawals(self) -> int:
        """
        Annule tous les retraits en attente
        
        Returns:
            Nombre de retraits annulés
        """
        cancelled_count = len(self.pending_withdrawals)
        self.pending_withdrawals.clear()
        logging.info(f"{cancelled_count} retraits en attente annulés")
        return cancelled_count
    
    def get_network_distribution(self) -> Dict[str, int]:
        """
        Obtient la distribution des retraits par réseau
        
        Returns:
            Dictionnaire réseau -> nombre de retraits
        """
        distribution = {}
        
        for withdrawal in self.pending_withdrawals:
            network = withdrawal.network
            distribution[network] = distribution.get(network, 0) + 1
        
        return distribution
    
    def get_asset_distribution(self) -> Dict[str, float]:
        """
        Obtient la distribution des montants par asset
        
        Returns:
            Dictionnaire asset -> montant total
        """
        distribution = {}
        
        for withdrawal in self.pending_withdrawals:
            asset = withdrawal.asset
            distribution[asset] = distribution.get(asset, 0) + withdrawal.amount
        
        return distribution
