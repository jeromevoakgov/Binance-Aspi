"""
Binance Solana Converter Enhanced - Version consolidée et améliorée
Utilise tous les modules d'amélioration pour une expérience optimale
"""

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import logging
import os
from datetime import datetime
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Modules améliorés
from modules.exceptions import *
from modules.validators import DataValidator, AddressValidator
from modules.thread_manager import get_thread_manager, SafeThreadRunner
from modules.cache_manager import get_cache_manager, get_price_cache
from modules.config_manager import get_config_manager
from modules.analytics import PortfolioAnalyzer
from modules.account_manager import AccountManager
from modules.blockchain import BlockchainValidator
from modules.ui_manager import ThemeManager, UIManager
from modules.multichain_manager import MultichainManager, WithdrawalRequest

# Configuration du logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    filename='logs/converter_enhanced.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class BinanceConverterEnhanced:
    """Convertisseur Binance amélioré avec toutes les optimisations"""
    
    def __init__(self):
        # Initialisation des gestionnaires
        self.config = get_config_manager()
        self.cache = get_price_cache()
        self.thread_manager = get_thread_manager()
        self.thread_runner = SafeThreadRunner(self.thread_manager)
        
        # Modules spécialisés
        self.account_manager = AccountManager()
        self.blockchain_validator = BlockchainValidator()
        self.portfolio_analyzer = PortfolioAnalyzer()
        self.theme_manager = ThemeManager()
        self.ui_manager = UIManager()
        self.multichain_manager = MultichainManager()
        
        # État de l'application
        self.client = None
        self.connected = False
        
        # Interface utilisateur
        self.root = None
        self.setup_ui()
        
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        ui_config = self.config.get_ui_config()
        
        # Fenêtre principale
        self.root = ctk.CTk()
        self.root.title("Binance Converter Enhanced")
        self.root.geometry(f"{ui_config.get('window_width', 1280)}x{ui_config.get('window_height', 900)}")
        
        # Appliquer le thème
        ctk.set_appearance_mode(ui_config.get('theme', 'dark'))
        
        self.create_main_interface()
        
    def create_main_interface(self):
        """Crée l'interface principale"""
        # Barre latérale
        sidebar = ctk.CTkFrame(self.root, width=200)
        sidebar.pack(side="left", fill="y", padx=5, pady=5)
        
        # Titre
        title = ctk.CTkLabel(sidebar, text="Binance\nConverter\nEnhanced", 
                            font=("Arial", 20, "bold"))
        title.pack(pady=20)
        
        # Statut de connexion
        self.status_label = ctk.CTkLabel(sidebar, text="Non connecté ✗", 
                                        text_color="red")
        self.status_label.pack(pady=10)
        
        # Menu
        menu_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        menu_frame.pack(fill="y", expand=True, pady=20)
        
        # Boutons de navigation
        ctk.CTkButton(menu_frame, text="Tableau de bord", 
                     command=self.show_dashboard, width=180).pack(pady=5)
        ctk.CTkButton(menu_frame, text="Retrait Multichain", 
                     command=self.show_multichain_tab, width=180).pack(pady=5)
        ctk.CTkButton(menu_frame, text="Transactions", 
                     command=self.show_transactions, width=180).pack(pady=5)
        ctk.CTkButton(menu_frame, text="Comptes", 
                     command=self.show_accounts, width=180).pack(pady=5)
        ctk.CTkButton(menu_frame, text="Paramètres", 
                     command=self.show_settings, width=180).pack(pady=5)
        
        # Contenu principal
        self.content_frame = ctk.CTkFrame(self.root)
        self.content_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)
        
        # Frame de connexion
        self.create_connection_frame()
        
        # Frames pour chaque section
        self.dashboard_frame = ctk.CTkFrame(self.content_frame)
        self.multichain_frame = ctk.CTkFrame(self.content_frame)
        self.transactions_frame = ctk.CTkFrame(self.content_frame)
        self.accounts_frame = ctk.CTkFrame(self.content_frame)
        self.settings_frame = ctk.CTkFrame(self.content_frame)
        
        # Afficher le dashboard par défaut
        self.show_dashboard()
        
    def create_connection_frame(self):
        """Crée le frame de connexion API"""
        conn_frame = ctk.CTkFrame(self.content_frame)
        conn_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(conn_frame, text="Connexion API Binance", 
                    font=("Arial", 14)).pack(pady=5)
        
        # Champs de saisie
        form_frame = ctk.CTkFrame(conn_frame, fg_color="transparent")
        form_frame.pack(pady=10)
        
        self.api_key_entry = ctk.CTkEntry(form_frame, width=300, show="*", 
                                         placeholder_text="API Key")
        self.api_key_entry.grid(row=0, column=0, padx=5, pady=5)
        
        self.secret_key_entry = ctk.CTkEntry(form_frame, width=300, show="*", 
                                            placeholder_text="Secret Key")
        self.secret_key_entry.grid(row=0, column=1, padx=5, pady=5)
        
        connect_btn = ctk.CTkButton(form_frame, text="Connecter", 
                                   command=self.connect_to_binance, width=150)
        connect_btn.grid(row=0, column=2, padx=5, pady=5)
        
    def connect_to_binance(self):
        """Se connecte à l'API Binance avec validation"""
        try:
            # Validation des clés
            api_key = DataValidator.validate_api_key(self.api_key_entry.get())
            secret_key = DataValidator.validate_api_key(self.secret_key_entry.get())
            
            # Connexion dans un thread
            self.thread_runner.run_api_operation(
                self._connect_api, "Connexion Binance",
                self._on_connection_result, api_key, secret_key
            )
            
        except ValidationError as e:
            messagebox.showerror("Erreur de validation", str(e))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur inattendue: {e}")
            
    def _connect_api(self, api_key: str, secret_key: str):
        """Connexion API dans un thread"""
        try:
            client = Client(api_key, secret_key, {"timeout": 30})
            
            # Test de connexion
            account_info = client.get_account()
            
            # Synchronisation du temps
            server_time = client.get_server_time()["serverTime"]
            client.timestamp_offset = server_time - int(time.time() * 1000)
            
            return client, account_info
            
        except BinanceAPIException as e:
            raise APIConnectionError(f"Erreur API Binance: {e.message}", e.code)
        except Exception as e:
            raise APIConnectionError(f"Erreur de connexion: {str(e)}")
            
    def _on_connection_result(self, result_type: str, message: str, data):
        """Callback pour le résultat de connexion"""
        if result_type == 'success':
            self.client, account_info = data
            self.connected = True
            self.multichain_manager.client = self.client  # Connecter le gestionnaire multichain
            self.status_label.configure(text="Connecté ✓", text_color="green")
            self.refresh_dashboard()
            messagebox.showinfo("Succès", "Connexion réussie à Binance!")
            logging.info("Connexion Binance réussie")
        else:
            self.status_label.configure(text="Erreur ✗", text_color="red")
            messagebox.showerror("Erreur de connexion", message)
            logging.error(f"Erreur de connexion: {message}")
            
    def show_dashboard(self):
        """Affiche le tableau de bord"""
        self._hide_all_frames()
        self.dashboard_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        if self.connected:
            self.refresh_dashboard()
            
    def refresh_dashboard(self):
        """Actualise le tableau de bord"""
        if not self.connected:
            return
            
        # Nettoyer le frame
        for widget in self.dashboard_frame.winfo_children():
            widget.destroy()
            
        # En-tête
        header = ctk.CTkLabel(self.dashboard_frame, text="Tableau de bord", 
                             font=("Arial", 18, "bold"))
        header.pack(pady=10)
        
        # Charger les soldes dans un thread
        self.thread_runner.run_api_operation(
            self._get_balances, "Récupération des soldes",
            self._on_balances_loaded
        )
        
    def _get_balances(self):
        """Récupère les soldes depuis Binance"""
        if not self.client:
            raise APIConnectionError("Client non initialisé")
            
        account = self.client.get_account()
        balances = {b["asset"]: float(b["free"]) 
                   for b in account["balances"] if float(b["free"]) > 0}
        
        return balances
        
    def _on_balances_loaded(self, result_type: str, message: str, balances):
        """Callback pour l'affichage des soldes"""
        if result_type != 'success':
            return
            
        # Créer le tableau des soldes
        table_frame = ctk.CTkScrollableFrame(self.dashboard_frame, height=400)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # En-têtes
        headers = ["Asset", "Montant", "Valeur USD", "Adresse", "Réseau", "Action"]
        for i, header in enumerate(headers):
            ctk.CTkLabel(table_frame, text=header, font=("Arial", 12, "bold")).grid(
                row=0, column=i, padx=5, pady=5, sticky="w")
        
        # Lignes de soldes
        row = 1
        for asset, amount in balances.items():
            if amount <= 0:
                continue
                
            # Calculer la valeur USD avec cache
            usd_value = self.cache.get_usd_value(asset, amount)
            usd_display = f"${usd_value:.2f}" if usd_value else "N/A"
            
            # Colonnes
            ctk.CTkLabel(table_frame, text=asset).grid(row=row, column=0, padx=5, pady=2)
            ctk.CTkLabel(table_frame, text=f"{amount:.8f}").grid(row=row, column=1, padx=5, pady=2)
            ctk.CTkLabel(table_frame, text=usd_display).grid(row=row, column=2, padx=5, pady=2)
            
            # Champ adresse
            address_entry = ctk.CTkEntry(table_frame, width=200)
            address_entry.grid(row=row, column=3, padx=5, pady=2)
            
            # Menu réseau
            networks = self.config.get_enabled_networks()
            network_var = tk.StringVar(value=networks[0] if networks else "")
            network_menu = ctk.CTkComboBox(table_frame, values=networks, 
                                          variable=network_var, width=100)
            network_menu.grid(row=row, column=4, padx=5, pady=2)
            
            # Bouton retrait
            withdraw_btn = ctk.CTkButton(
                table_frame, text="Retirer", width=80,
                command=lambda a=asset, addr=address_entry, net=network_var, amt=amount: 
                    self.withdraw_crypto(a, addr.get(), net.get(), amt)
            )
            withdraw_btn.grid(row=row, column=5, padx=5, pady=2)
            
            row += 1
            
    def withdraw_crypto(self, asset: str, address: str, network: str, amount: float):
        """Effectue un retrait de cryptomonnaie"""
        try:
            # Validation
            validated_address = AddressValidator.validate_address(address, network)
            validated_amount = DataValidator.validate_amount(str(amount))
            
            # Retrait dans un thread
            self.thread_runner.run_api_operation(
                self._perform_withdrawal, f"Retrait {asset}",
                self._on_withdrawal_result, asset, validated_address, network, float(validated_amount)
            )
            
        except (ValidationError, InvalidAddressError, InvalidAmountError) as e:
            messagebox.showerror("Erreur de validation", str(e))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur inattendue: {e}")
            
    def _perform_withdrawal(self, asset: str, address: str, network: str, amount: float):
        """Effectue le retrait dans un thread"""
        if not self.client:
            raise APIConnectionError("Client non initialisé")
            
        try:
            result = self.client.withdraw(
                coin=asset,
                address=address,
                amount=amount,
                network=network
            )
            
            # Enregistrer la transaction
            tx_data = {
                'asset': asset,
                'network': network,
                'address': address,
                'amount': amount,
                'tx_id': result.get('id'),
                'status': 'pending'
            }
            self.blockchain_validator.add_transaction(tx_data)
            
            return result
            
        except BinanceAPIException as e:
            raise WithdrawalError(asset, amount, network, f"Erreur Binance: {e.message}")
            
    def _on_withdrawal_result(self, result_type: str, message: str, data):
        """Callback pour le résultat de retrait"""
        if result_type == 'success':
            messagebox.showinfo("Succès", "Retrait effectué avec succès!")
            self.refresh_dashboard()  # Actualiser les soldes
        else:
            messagebox.showerror("Erreur de retrait", message)
            
    def show_transactions(self):
        """Affiche l'historique des transactions"""
        self._hide_all_frames()
        self.transactions_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Nettoyer et recréer le contenu
        for widget in self.transactions_frame.winfo_children():
            widget.destroy()
            
        ctk.CTkLabel(self.transactions_frame, text="Historique des transactions", 
                    font=("Arial", 18, "bold")).pack(pady=10)
        
        # Récupérer les transactions
        transactions = self.blockchain_validator.get_recent_transactions(limit=20)
        
        if not transactions:
            ctk.CTkLabel(self.transactions_frame, text="Aucune transaction récente").pack(pady=20)
            return
            
        # Tableau des transactions
        table_frame = ctk.CTkScrollableFrame(self.transactions_frame, height=500)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # En-têtes
        headers = ["Date", "Asset", "Montant", "Réseau", "Statut"]
        for i, header in enumerate(headers):
            ctk.CTkLabel(table_frame, text=header, font=("Arial", 12, "bold")).grid(
                row=0, column=i, padx=5, pady=5)
        
        # Lignes de transactions
        for i, tx in enumerate(transactions, 1):
            date = tx.get('timestamp', '').split('T')[0]
            asset = tx.get('asset', '')
            amount = f"{float(tx.get('amount', 0)):.8f}"
            network = tx.get('network', '')
            status = tx.get('status', 'unknown')
            
            ctk.CTkLabel(table_frame, text=date).grid(row=i, column=0, padx=5, pady=2)
            ctk.CTkLabel(table_frame, text=asset).grid(row=i, column=1, padx=5, pady=2)
            ctk.CTkLabel(table_frame, text=amount).grid(row=i, column=2, padx=5, pady=2)
            ctk.CTkLabel(table_frame, text=network).grid(row=i, column=3, padx=5, pady=2)
            
            # Couleur du statut
            status_color = "green" if status == "confirmed" else "orange" if status == "pending" else "red"
            ctk.CTkLabel(table_frame, text=status, text_color=status_color).grid(
                row=i, column=4, padx=5, pady=2)
                
    def show_accounts(self):
        """Affiche la gestion des comptes"""
        self._hide_all_frames()
        self.accounts_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Nettoyer et recréer le contenu
        for widget in self.accounts_frame.winfo_children():
            widget.destroy()
            
        ctk.CTkLabel(self.accounts_frame, text="Gestion des comptes", 
                    font=("Arial", 18, "bold")).pack(pady=10)
        
        # Liste des comptes
        accounts = self.account_manager.list_accounts()
        
        if accounts:
            for account in accounts:
                account_frame = ctk.CTkFrame(self.accounts_frame)
                account_frame.pack(fill="x", padx=10, pady=5)
                
                name = account.get('name', '')
                status = "Actif" if account.get('is_active', False) else "Inactif"
                
                ctk.CTkLabel(account_frame, text=f"{name} - {status}").pack(side="left", padx=10, pady=5)
        else:
            ctk.CTkLabel(self.accounts_frame, text="Aucun compte enregistré").pack(pady=20)
            
    def show_settings(self):
        """Affiche les paramètres"""
        self._hide_all_frames()
        self.settings_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Nettoyer et recréer le contenu
        for widget in self.settings_frame.winfo_children():
            widget.destroy()
            
        ctk.CTkLabel(self.settings_frame, text="Paramètres", 
                    font=("Arial", 18, "bold")).pack(pady=10)
        
        # Thème
        theme_frame = ctk.CTkFrame(self.settings_frame)
        theme_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(theme_frame, text="Thème:").pack(side="left", padx=10, pady=10)
        
        theme_var = tk.StringVar(value=self.config.get_ui_config().get('theme', 'dark'))
        theme_menu = ctk.CTkComboBox(theme_frame, values=["light", "dark"], 
                                    variable=theme_var, command=self._change_theme)
        theme_menu.pack(side="left", padx=10, pady=10)
        
    def _change_theme(self, theme: str):
        """Change le thème de l'application"""
        self.config.set_ui_theme(theme)
        ctk.set_appearance_mode(theme)
        
    def show_multichain_tab(self):
        """Affiche l'onglet retrait multichain"""
        self._hide_all_frames()
        self.multichain_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.create_multichain_interface()
        
    def create_multichain_interface(self):
        """Crée l'interface de retrait multichain"""
        # Nettoyer le frame
        for widget in self.multichain_frame.winfo_children():
            widget.destroy()
            
        # En-tête
        header_frame = ctk.CTkFrame(self.multichain_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header_frame, text="Retrait Multichain Groupé", 
                    font=("Arial", 18, "bold")).pack(side="left")
        
        # Statistiques
        stats = self.multichain_manager.get_withdrawal_summary()
        stats_text = f"En attente: {stats['pending']} | Terminés: {stats['completed']} | Échoués: {stats['failed']}"
        ctk.CTkLabel(header_frame, text=stats_text, 
                    font=("Arial", 12)).pack(side="right")
        
        # Frame principal avec deux colonnes
        main_frame = ctk.CTkFrame(self.multichain_frame)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Colonne gauche - Ajout de retraits
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        ctk.CTkLabel(left_frame, text="Ajouter des retraits", 
                    font=("Arial", 14, "bold")).pack(pady=10)
        
        # Formulaire d'ajout
        form_frame = ctk.CTkFrame(left_frame)
        form_frame.pack(fill="x", padx=10, pady=10)
        
        # Asset
        ctk.CTkLabel(form_frame, text="Cryptomonnaie:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.mc_asset_entry = ctk.CTkEntry(form_frame, width=100, placeholder_text="BTC")
        self.mc_asset_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Montant
        ctk.CTkLabel(form_frame, text="Montant:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.mc_amount_entry = ctk.CTkEntry(form_frame, width=100, placeholder_text="0.001")
        self.mc_amount_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Adresse
        ctk.CTkLabel(form_frame, text="Adresse:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.mc_address_entry = ctk.CTkEntry(form_frame, width=300, placeholder_text="Adresse de destination")
        self.mc_address_entry.grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky="ew")
        
        # Réseau
        ctk.CTkLabel(form_frame, text="Réseau:").grid(row=1, column=3, padx=5, pady=5, sticky="w")
        networks = self.config.get_enabled_networks()
        self.mc_network_var = tk.StringVar(value=networks[0] if networks else "")
        self.mc_network_menu = ctk.CTkComboBox(form_frame, values=networks, 
                                              variable=self.mc_network_var, width=100)
        self.mc_network_menu.grid(row=1, column=4, padx=5, pady=5)
        
        # Priorité
        ctk.CTkLabel(form_frame, text="Priorité:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.mc_priority_var = tk.StringVar(value="Normale")
        priority_menu = ctk.CTkComboBox(form_frame, values=["Haute", "Normale", "Basse"], 
                                       variable=self.mc_priority_var, width=100)
        priority_menu.grid(row=2, column=1, padx=5, pady=5)
        
        # Boutons d'action
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.grid(row=2, column=2, columnspan=3, padx=5, pady=10)
        
        ctk.CTkButton(button_frame, text="Ajouter", command=self.add_multichain_withdrawal, 
                     width=100).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Optimiser", command=self.optimize_withdrawals, 
                     width=100).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Exécuter Tout", command=self.execute_all_withdrawals, 
                     width=100, fg_color="green").pack(side="left", padx=5)
        
        # Colonne droite - Liste des retraits
        right_frame = ctk.CTkFrame(main_frame)
        right_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)
        
        ctk.CTkLabel(right_frame, text="Retraits en attente", 
                    font=("Arial", 14, "bold")).pack(pady=10)
        
        # Tableau des retraits en attente
        self.mc_table_frame = ctk.CTkScrollableFrame(right_frame, height=300)
        self.mc_table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Boutons de gestion
        control_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        control_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(control_frame, text="Actualiser", command=self.refresh_multichain_table, 
                     width=100).pack(side="left", padx=5)
        ctk.CTkButton(control_frame, text="Tout Supprimer", command=self.clear_all_withdrawals, 
                     width=100, fg_color="red").pack(side="right", padx=5)
        
        # Barre de progression
        self.mc_progress_frame = ctk.CTkFrame(self.multichain_frame)
        self.mc_progress_frame.pack(fill="x", padx=10, pady=5)
        
        self.mc_progress_label = ctk.CTkLabel(self.mc_progress_frame, text="Prêt")
        self.mc_progress_label.pack(pady=5)
        
        # Charger les retraits existants
        self.refresh_multichain_table()
        
    def add_multichain_withdrawal(self):
        """Ajoute un retrait à la queue multichain"""
        try:
            asset = self.mc_asset_entry.get().strip().upper()
            amount = float(self.mc_amount_entry.get().strip())
            address = self.mc_address_entry.get().strip()
            network = self.mc_network_var.get()
            
            priority_map = {"Haute": 1, "Normale": 2, "Basse": 3}
            priority = priority_map.get(self.mc_priority_var.get(), 2)
            
            if self.multichain_manager.add_withdrawal(asset, address, network, amount, priority):
                # Vider les champs
                self.mc_asset_entry.delete(0, tk.END)
                self.mc_amount_entry.delete(0, tk.END)
                self.mc_address_entry.delete(0, tk.END)
                
                self.refresh_multichain_table()
                messagebox.showinfo("Succès", f"Retrait ajouté: {amount} {asset} vers {network}")
            else:
                messagebox.showerror("Erreur", "Impossible d'ajouter le retrait")
                
        except ValueError:
            messagebox.showerror("Erreur", "Montant invalide")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
            
    def refresh_multichain_table(self):
        """Actualise le tableau des retraits"""
        # Nettoyer le tableau
        for widget in self.mc_table_frame.winfo_children():
            widget.destroy()
            
        withdrawals = self.multichain_manager.pending_withdrawals
        
        if not withdrawals:
            ctk.CTkLabel(self.mc_table_frame, text="Aucun retrait en attente").pack(pady=20)
            return
            
        # En-têtes
        headers = ["Asset", "Montant", "Réseau", "Priorité", "Action"]
        for i, header in enumerate(headers):
            ctk.CTkLabel(self.mc_table_frame, text=header, 
                        font=("Arial", 12, "bold")).grid(row=0, column=i, padx=5, pady=5)
        
        # Lignes de retraits
        for i, withdrawal in enumerate(withdrawals, 1):
            priority_text = {1: "Haute", 2: "Normale", 3: "Basse"}.get(withdrawal.priority, "Normale")
            
            ctk.CTkLabel(self.mc_table_frame, text=withdrawal.asset).grid(row=i, column=0, padx=5, pady=2)
            ctk.CTkLabel(self.mc_table_frame, text=f"{withdrawal.amount:.8f}").grid(row=i, column=1, padx=5, pady=2)
            ctk.CTkLabel(self.mc_table_frame, text=withdrawal.network).grid(row=i, column=2, padx=5, pady=2)
            ctk.CTkLabel(self.mc_table_frame, text=priority_text).grid(row=i, column=3, padx=5, pady=2)
            
            # Bouton supprimer
            ctk.CTkButton(self.mc_table_frame, text="Suppr", width=60, 
                         command=lambda idx=i-1: self.remove_withdrawal(idx)).grid(row=i, column=4, padx=5, pady=2)
                         
    def remove_withdrawal(self, index: int):
        """Supprime un retrait de la queue"""
        try:
            if 0 <= index < len(self.multichain_manager.pending_withdrawals):
                withdrawal = self.multichain_manager.pending_withdrawals.pop(index)
                self.refresh_multichain_table()
                messagebox.showinfo("Supprimé", f"Retrait supprimé: {withdrawal.amount} {withdrawal.asset}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la suppression: {e}")
            
    def optimize_withdrawals(self):
        """Optimise l'ordre des retraits"""
        self.multichain_manager.optimize_withdrawals()
        self.refresh_multichain_table()
        messagebox.showinfo("Optimisé", "Retraits optimisés par frais et priorité")
        
    def clear_all_withdrawals(self):
        """Supprime tous les retraits en attente"""
        if messagebox.askyesno("Confirmation", "Supprimer tous les retraits en attente ?"):
            count = self.multichain_manager.cancel_pending_withdrawals()
            self.refresh_multichain_table()
            messagebox.showinfo("Supprimé", f"{count} retraits supprimés")
            
    def execute_all_withdrawals(self):
        """Exécute tous les retraits en attente"""
        if not self.multichain_manager.pending_withdrawals:
            messagebox.showwarning("Aucun retrait", "Aucun retrait en attente")
            return
            
        if not messagebox.askyesno("Confirmation", 
                                  f"Exécuter {len(self.multichain_manager.pending_withdrawals)} retraits ?"):
            return
            
        # Configurer les callbacks
        self.multichain_manager.on_withdrawal_complete = self._on_withdrawal_complete
        self.multichain_manager.on_batch_complete = self._on_batch_complete
        
        # Exécuter dans un thread
        self.thread_runner.run_api_operation(
            self.multichain_manager.execute_batch_withdrawals, 
            "Exécution retraits multichain",
            self._on_multichain_result,
            progress_callback=self._on_withdrawal_progress
        )
        
    def _on_withdrawal_progress(self, completed: int, total: int, result):
        """Callback de progression des retraits"""
        progress_text = f"Progression: {completed}/{total} - "
        if result.success:
            progress_text += f"✅ {result.request.asset} réussi"
        else:
            progress_text += f"❌ {result.request.asset} échoué"
            
        self.mc_progress_label.configure(text=progress_text)
        
    def _on_withdrawal_complete(self, result):
        """Callback pour chaque retrait terminé"""
        if result.success:
            logging.info(f"Retrait réussi: {result.request.amount} {result.request.asset} (TX: {result.tx_id})")
        else:
            logging.error(f"Retrait échoué: {result.request.amount} {result.request.asset} - {result.error_message}")
            
    def _on_batch_complete(self, stats):
        """Callback pour le batch terminé"""
        success_rate = stats['success_rate']
        message = f"Batch terminé: {stats['success']} réussis, {stats['failed']} échoués\n"
        message += f"Taux de réussite: {success_rate:.1f}%\n"
        message += f"Temps d'exécution: {stats['execution_time']:.2f}s"
        
        if success_rate >= 80:
            messagebox.showinfo("Batch Terminé", message)
        else:
            messagebox.showwarning("Batch Terminé avec Erreurs", message)
            
    def _on_multichain_result(self, result_type: str, message: str, stats):
        """Callback pour le résultat du batch multichain"""
        self.mc_progress_label.configure(text="Terminé")
        self.refresh_multichain_table()  # Actualiser la table
        
        if result_type == 'success':
            logging.info(f"Batch multichain terminé: {stats}")
        else:
            logging.error(f"Erreur batch multichain: {message}")
            
    def _hide_all_frames(self):
        """Cache tous les frames de contenu"""
        for frame in [self.dashboard_frame, self.multichain_frame, self.transactions_frame, 
                     self.accounts_frame, self.settings_frame]:
            frame.pack_forget()
            
    def run(self):
        """Lance l'application"""
        try:
            logging.info("Démarrage de Binance Converter Enhanced")
            self.root.mainloop()
        except Exception as e:
            logging.error(f"Erreur critique: {e}")
            messagebox.showerror("Erreur critique", f"Une erreur critique s'est produite: {e}")
        finally:
            self.thread_manager.shutdown()

def main():
    """Point d'entrée principal"""
    try:
        # Créer les répertoires nécessaires
        for directory in ['logs', 'data', 'config']:
            os.makedirs(directory, exist_ok=True)
            
        # Lancer l'application
        app = BinanceConverterEnhanced()
        app.run()
        
    except Exception as e:
        logging.error(f"Erreur au démarrage: {e}")
        print(f"Erreur au démarrage: {e}")

if __name__ == "__main__":
    main()
