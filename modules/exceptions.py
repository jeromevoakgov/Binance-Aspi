"""
Module d'exceptions personnalisées pour Binance Solana Converter Pro
Définit des exceptions spécifiques pour une meilleure gestion d'erreurs
"""

class ConverterException(Exception):
    """Exception de base pour le convertisseur"""
    pass

class APIConnectionError(ConverterException):
    """Erreur de connexion à l'API Binance"""
    def __init__(self, message, error_code=None):
        super().__init__(message)
        self.error_code = error_code

class InvalidCredentialsError(ConverterException):
    """Erreur d'authentification avec les clés API"""
    pass

class InsufficientBalanceError(ConverterException):
    """Solde insuffisant pour effectuer l'opération"""
    def __init__(self, asset, required, available):
        self.asset = asset
        self.required = required
        self.available = available
        super().__init__(f"Solde insuffisant pour {asset}: requis {required}, disponible {available}")

class InvalidAddressError(ConverterException):
    """Adresse blockchain invalide"""
    def __init__(self, address, network, reason=None):
        self.address = address
        self.network = network
        self.reason = reason
        message = f"Adresse invalide pour {network}: {address}"
        if reason:
            message += f" - {reason}"
        super().__init__(message)

class InvalidAmountError(ConverterException):
    """Montant invalide"""
    def __init__(self, amount, reason=None):
        self.amount = amount
        self.reason = reason
        message = f"Montant invalide: {amount}"
        if reason:
            message += f" - {reason}"
        super().__init__(message)

class NetworkNotSupportedError(ConverterException):
    """Réseau blockchain non supporté"""
    def __init__(self, network, supported_networks=None):
        self.network = network
        self.supported_networks = supported_networks
        message = f"Réseau non supporté: {network}"
        if supported_networks:
            message += f". Réseaux supportés: {', '.join(supported_networks)}"
        super().__init__(message)

class WithdrawalError(ConverterException):
    """Erreur lors du retrait"""
    def __init__(self, asset, amount, network, reason=None):
        self.asset = asset
        self.amount = amount
        self.network = network
        self.reason = reason
        message = f"Erreur lors du retrait de {amount} {asset} via {network}"
        if reason:
            message += f": {reason}"
        super().__init__(message)

class ConversionError(ConverterException):
    """Erreur lors de la conversion"""
    def __init__(self, from_asset, to_asset, amount, reason=None):
        self.from_asset = from_asset
        self.to_asset = to_asset
        self.amount = amount
        self.reason = reason
        message = f"Erreur lors de la conversion de {amount} {from_asset} vers {to_asset}"
        if reason:
            message += f": {reason}"
        super().__init__(message)

class ConfigurationError(ConverterException):
    """Erreur de configuration"""
    pass

class ValidationError(ConverterException):
    """Erreur de validation des données"""
    def __init__(self, field, value, reason=None):
        self.field = field
        self.value = value
        self.reason = reason
        message = f"Validation échouée pour {field}: {value}"
        if reason:
            message += f" - {reason}"
        super().__init__(message)
