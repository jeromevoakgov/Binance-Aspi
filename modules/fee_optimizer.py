"""
Module d'optimisation des frais pour Binance Solana Converter Pro
Calcule les chemins de conversion les moins chers entre les cryptomonnaies
"""

import logging
import networkx as nx
import json
import os
from datetime import datetime

class FeeOptimizer:
    """Optimiseur de frais pour les conversions entre cryptomonnaies"""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.fee_data_file = os.path.join(data_dir, 'fee_data.json')
        self.symbol_graph = nx.DiGraph()
        self.last_updated = None
        self.load_fee_data()
        
    def load_fee_data(self):
        """Charge les données de frais existantes"""
        if os.path.exists(self.fee_data_file):
            try:
                with open(self.fee_data_file, 'r') as f:
                    data = json.load(f)
                    self.rebuild_graph(data)
                    if 'last_updated' in data:
                        self.last_updated = datetime.fromisoformat(data['last_updated'])
                    logging.info("Données de frais chargées avec succès")
            except Exception as e:
                logging.error(f"Erreur lors du chargement des données de frais: {e}")
                self.symbol_graph = nx.DiGraph()
        else:
            logging.info("Aucune donnée de frais existante")
            self.symbol_graph = nx.DiGraph()
            
    def save_fee_data(self):
        """Sauvegarde les données de frais"""
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            
            # Convertir le graphe en dictionnaire
            edges = []
            for u, v, data in self.symbol_graph.edges(data=True):
                edges.append({
                    'from': u,
                    'to': v,
                    'fee': data.get('fee', 0),
                    'fee_percent': data.get('fee_percent', 0)
                })
                
            data = {
                'edges': edges,
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.fee_data_file, 'w') as f:
                json.dump(data, f)
                
            logging.info("Données de frais sauvegardées avec succès")
        except Exception as e:
            logging.error(f"Erreur lors de la sauvegarde des données de frais: {e}")
            
    def rebuild_graph(self, data):
        """Reconstruit le graphe à partir des données chargées"""
        self.symbol_graph = nx.DiGraph()
        
        if 'edges' in data:
            for edge in data['edges']:
                self.symbol_graph.add_edge(
                    edge['from'], 
                    edge['to'], 
                    fee=edge.get('fee', 0),
                    fee_percent=edge.get('fee_percent', 0)
                )
            
    def update_fee_data(self, client, symbol_info):
        """Met à jour les données de frais à partir de l'API Binance"""
        if not client:
            logging.error("Client Binance non initialisé")
            return False
            
        try:
            # Reconstruire le graphe
            self.symbol_graph = nx.DiGraph()
            
            # Ajouter les arêtes pour chaque paire de trading
            for symbol, info in symbol_info.items():
                base_asset = info['baseAsset']
                quote_asset = info['quoteAsset']
                
                # Frais de trading standards sur Binance (0.1% ou 0.075% avec BNB)
                # On pourrait raffiner ces valeurs avec les niveaux réels de l'utilisateur
                maker_fee = 0.001  # 0.1%
                taker_fee = 0.001  # 0.1%
                
                # Ajouter les deux directions de conversion
                self.symbol_graph.add_edge(
                    base_asset, 
                    quote_asset, 
                    fee=0,  # Frais fixes (en unités)
                    fee_percent=taker_fee  # Frais en pourcentage
                )
                
                self.symbol_graph.add_edge(
                    quote_asset, 
                    base_asset, 
                    fee=0,  # Frais fixes (en unités)
                    fee_percent=taker_fee  # Frais en pourcentage
                )
                
            self.last_updated = datetime.now()
            self.save_fee_data()
            logging.info("Données de frais mises à jour avec succès")
            return True
        except Exception as e:
            logging.error(f"Erreur lors de la mise à jour des données de frais: {e}")
            return False
            
    def find_optimal_path(self, source, target, amount=1.0):
        """
        Trouve le chemin optimal (le moins cher) pour convertir source en target
        
        Args:
            source: Asset source
            target: Asset cible
            amount: Montant à convertir
            
        Returns:
            (path, total_fee, conversions)
            path: Liste des assets à traverser
            total_fee: Estimation des frais totaux (% de la valeur initiale)
            conversions: Liste détaillée des conversions
        """
        if source == target:
            return [source], 0.0, []
            
        if source not in self.symbol_graph or target not in self.symbol_graph:
            logging.error(f"Asset non trouvé dans le graphe: {source} ou {target}")
            return None, None, None
            
        try:
            # Attribuer un poids à chaque arête basé sur les frais
            # Plus les frais sont élevés, plus le poids est élevé
            for u, v, data in self.symbol_graph.edges(data=True):
                fee_percent = data.get('fee_percent', 0)
                # Ajouter un petit biais pour éviter les chemins trop longs
                self.symbol_graph[u][v]['weight'] = fee_percent + 0.0001
                
            # Trouver le chemin le plus court (le moins cher)
            path = nx.shortest_path(self.symbol_graph, source, target, weight='weight')
            
            # Calculer les frais totaux et les conversions détaillées
            total_fee = 0.0
            remaining = amount
            conversions = []
            
            for i in range(len(path) - 1):
                from_asset = path[i]
                to_asset = path[i+1]
                
                edge_data = self.symbol_graph[from_asset][to_asset]
                fee_percent = edge_data.get('fee_percent', 0)
                fixed_fee = edge_data.get('fee', 0)
                
                # Appliquer les frais
                fee_amount = remaining * fee_percent + fixed_fee
                converted = remaining - fee_amount
                
                # Ajouter à la liste des conversions
                conversions.append({
                    'from': from_asset,
                    'to': to_asset,
                    'amount': remaining,
                    'fee': fee_amount,
                    'converted': converted
                })
                
                # Mettre à jour pour la prochaine conversion
                remaining = converted
                total_fee += fee_percent
                
            return path, total_fee, conversions
        
        except nx.NetworkXNoPath:
            logging.warning(f"Aucun chemin trouvé entre {source} et {target}")
            return None, None, None
        except Exception as e:
            logging.error(f"Erreur lors de la recherche du chemin optimal: {e}")
            return None, None, None
