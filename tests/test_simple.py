"""
Tests unitaires simplifiés pour vérifier le bon fonctionnement de base
"""
import unittest
import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

class TestBasicFunctionality(unittest.TestCase):
    
    def test_imports(self):
        """Test que tous les modules peuvent être importés"""
        try:
            from modules.exceptions import ValidationError
            from modules.validators import DataValidator
            from modules.multichain_manager import MultichainManager
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Import failed: {e}")
    
    def test_multichain_manager_creation(self):
        """Test de création du gestionnaire multichain"""
        try:
            from modules.multichain_manager import MultichainManager
            manager = MultichainManager()
            self.assertIsNotNone(manager)
            self.assertEqual(len(manager.pending_withdrawals), 0)
        except ImportError as e:
            self.fail(f"MultichainManager creation failed: {e}")
    
    def test_data_validator_basic(self):
        """Test basique du validateur de données"""
        try:
            from modules.validators import DataValidator
            import decimal
            
            # Test montant valide
            result = DataValidator.validate_amount("10.5")
            self.assertIsInstance(result, decimal.Decimal)
            
            # Test montant invalide
            with self.assertRaises(Exception):
                DataValidator.validate_amount("invalid")
                
        except ImportError as e:
            self.fail(f"DataValidator test failed: {e}")
    
    def test_withdrawal_request_creation(self):
        """Test de création d'une demande de retrait avec adresse valide"""
        try:
            from modules.multichain_manager import WithdrawalRequest
            
            # Utiliser une adresse Bitcoin valide
            withdrawal = WithdrawalRequest(
                asset='BTC',
                amount=0.001,
                address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',
                network='BTC',
                priority=1
            )
            
            self.assertEqual(withdrawal.asset, 'BTC')
            self.assertEqual(withdrawal.amount, 0.001)
            self.assertEqual(withdrawal.priority, 1)
            
        except ImportError as e:
            self.fail(f"WithdrawalRequest creation failed: {e}")


if __name__ == '__main__':
    unittest.main()
