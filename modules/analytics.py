"""
Module d'analyse et visualisation pour Binance Solana Converter Pro
Permet la création de graphiques et analyses sur le portefeuille
"""

import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timedelta

class PortfolioAnalyzer:
    """Analyse et visualisation du portefeuille"""
    
    def __init__(self, data_dir='data'):
        """Initialise l'analyseur de portefeuille"""
        self.data_dir = data_dir
        self.balances_history_file = os.path.join(data_dir, 'balances_history.json')
        self.load_history()
        
    def load_history(self):
        """Charge l'historique des soldes"""
        if os.path.exists(self.balances_history_file):
            try:
                with open(self.balances_history_file, 'r') as f:
                    self.history = json.load(f)
            except Exception as e:
                print(f"Erreur lors du chargement de l'historique: {e}")
                self.history = {'timestamps': [], 'balances': []}
        else:
            self.history = {'timestamps': [], 'balances': []}
            
    def save_history(self):
        """Sauvegarde l'historique des soldes"""
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            with open(self.balances_history_file, 'w') as f:
                json.dump(self.history, f)
        except Exception as e:
            print(f"Erreur lors de la sauvegarde de l'historique: {e}")
            
    def add_balance_snapshot(self, balances, usd_values):
        """Ajoute un instantané des soldes à l'historique"""
        timestamp = datetime.now().isoformat()
        
        # Ajouter le nouvel instantané
        self.history['timestamps'].append(timestamp)
        self.history['balances'].append({
            'raw': balances,
            'usd': usd_values
        })
        
        # Limiter l'historique à 90 jours
        if len(self.history['timestamps']) > 90:
            self.history['timestamps'] = self.history['timestamps'][-90:]
            self.history['balances'] = self.history['balances'][-90:]
            
        self.save_history()
    
    def create_pie_chart(self, usd_values, figure_size=(6, 4)):
        """Crée un graphique en camembert de la répartition du portefeuille"""
        # Filtrer les valeurs non-nulles
        filtered_values = {k: v for k, v in usd_values.items() if v is not None and v > 0.1}
        
        # Trier par valeur et limiter à 10 éléments, regrouper le reste
        items = sorted(filtered_values.items(), key=lambda x: x[1], reverse=True)
        
        if len(items) > 10:
            top_items = items[:9]
            other_sum = sum(v for _, v in items[9:])
            if other_sum > 0:
                top_items.append(('Autres', other_sum))
            labels = [k for k, _ in top_items]
            sizes = [v for _, v in top_items]
        else:
            labels = [k for k, _ in items]
            sizes = [v for _, v in items]
        
        # Création du graphique
        fig, ax = plt.subplots(figsize=figure_size)
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, 
               shadow=False, wedgeprops={'edgecolor': 'w'})
        ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
        plt.title('Répartition du portefeuille')
        
        return fig

    def create_performance_chart(self, days=30, figure_size=(8, 4)):
        """Crée un graphique d'évolution du portefeuille sur la période spécifiée"""
        if not self.history['timestamps']:
            # Pas d'historique, retourner un graphique vide
            fig, ax = plt.subplots(figsize=figure_size)
            ax.text(0.5, 0.5, 'Pas de données disponibles', 
                   horizontalalignment='center', verticalalignment='center')
            ax.set_xticks([])
            ax.set_yticks([])
            return fig
            
        # Convertir les timestamps en dates
        dates = [datetime.fromisoformat(ts) for ts in self.history['timestamps']]
        
        # Calculer la valeur totale en USD pour chaque jour
        usd_totals = []
        for balance in self.history['balances']:
            total = sum(v for v in balance['usd'].values() if v is not None)
            usd_totals.append(total)
            
        # Créer un dataframe pour faciliter l'analyse
        df = pd.DataFrame({
            'date': dates,
            'total_usd': usd_totals
        })
        
        # Limiter aux derniers jours demandés
        df = df.sort_values('date').tail(days)
        
        # Création du graphique
        fig, ax = plt.subplots(figsize=figure_size)
        sns.lineplot(data=df, x='date', y='total_usd', ax=ax)
        
        # Formatage
        ax.set_title(f'Évolution du portefeuille (USD) - {days} derniers jours')
        ax.set_xlabel('Date')
        ax.set_ylabel('Valeur totale (USD)')
        
        # Rotation des dates pour lisibilité
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        return fig
        
    def embed_chart_in_frame(self, figure, frame):
        """Intègre un graphique matplotlib dans un frame tkinter"""
        canvas = FigureCanvasTkAgg(figure, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        return canvas
