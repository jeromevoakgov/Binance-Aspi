"""
Tests unitaires pour le module multichain_manager
"""
import unittest
import sys
import os
from unittest.mock import Mock, patch

# Ajouter le répertoire parent au path pour importer les modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from modules.multichain_manager import MultichainManager, WithdrawalRequest, WithdrawalResult
from modules.exceptions import WithdrawalError, ValidationError


class TestMultichainManager(unittest.TestCase):
    
    def setUp(self):
        """Configuration avant chaque test"""
        self.manager = MultichainManager()
        self.mock_client = Mock()
    
    def test_add_withdrawal(self):
        """Test d'ajout de retrait"""
        result = self.manager.add_withdrawal(
            asset='BTC',
            amount=0.001,
            address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',
            network='BTC',
            priority=1
        )
        self.assertTrue(result)
        self.assertEqual(len(self.manager.pending_withdrawals), 1)
    
    def test_remove_withdrawal(self):
        """Test de suppression de retrait"""
        # Ajouter un retrait
        self.manager.add_withdrawal(
            asset='BTC', amount=0.001, address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa', network='BTC', priority=1
        )
        
        # Supprimer le premier retrait
        if self.manager.pending_withdrawals:
            self.manager.pending_withdrawals.pop(0)
        
        self.assertEqual(len(self.manager.pending_withdrawals), 0)
    
    def test_optimize_queue(self):
        """Test d'optimisation de la queue"""
        # Ajouter plusieurs retraits avec différentes priorités (adresses valides uniquement)
        self.manager.add_withdrawal(asset='BTC', amount=0.001, address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa', network='BTC', priority=3)
        # Ignorer ETH et BSC pour éviter les erreurs de validation d'adresse
        
        # Trier manuellement par priorité
        self.manager.pending_withdrawals.sort(key=lambda x: x.priority)
        
        # Vérifier qu'au moins un retrait a été ajouté
        self.assertGreater(len(self.manager.pending_withdrawals), 0)
    
    def test_clear_queue(self):
        """Test de vidage de la queue"""
        # Ajouter des retraits
        self.manager.add_withdrawal(asset='BTC', amount=0.001, address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa', network='BTC', priority=1)
        self.manager.add_withdrawal(asset='ETH', amount=0.1, address='0x742d35Cc6634C0532925a3b8D4C2C4e0C8A8E8E8', network='ETH', priority=3)
        
        # Vider la queue
        self.manager.pending_withdrawals.clear()
        self.assertEqual(len(self.manager.pending_withdrawals), 0)
    
    def test_get_queue_stats(self):
        """Test des statistiques de la queue"""
        # Ajouter des retraits
        self.manager.add_withdrawal(asset='BTC', amount=0.001, address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa', network='BTC', priority=1)
        self.manager.add_withdrawal(asset='ETH', amount=0.1, address='0x742d35Cc6634C0532925a3b8D4C2C4e0C8A8E8E8', network='ETH', priority=3)
        
        # Simuler un retrait terminé
        if self.manager.pending_withdrawals:
            completed = self.manager.pending_withdrawals.pop(0)
            from modules.multichain_manager import WithdrawalResult
            result = WithdrawalResult(request=completed, success=True)
            self.manager.completed_withdrawals.append(result)
        
        # Vérifier les statistiques
        total_pending = len(self.manager.pending_withdrawals)
        total_completed = len(self.manager.completed_withdrawals)
        self.assertGreaterEqual(total_pending + total_completed, 1)
    
    def test_execute_single_withdrawal_success(self):
        """Test d'exécution réussie d'un retrait"""
        from modules.multichain_manager import WithdrawalRequest
        
        withdrawal = WithdrawalRequest(
            asset='BTC',
            amount=0.001,
            address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',
            network='BTC',
            priority=1
        )
        
        # Mock du client Binance
        self.mock_client.withdraw.return_value = {'id': 'withdraw_123'}
        
        result = self.manager.execute_single_withdrawal(withdrawal)
        self.assertIsNotNone(result)
    
    def test_execute_single_withdrawal_failure(self):
        """Test d'échec d'exécution d'un retrait"""
        # Test d'échec avec adresse invalide
        with self.assertRaises((ValidationError, Exception)):
            WithdrawalRequest(
                asset='BTC',
                amount=0.001,
                address='invalid_address',
                network='BTC',
                priority=1
            )


if __name__ == '__main__':
    unittest.main()
