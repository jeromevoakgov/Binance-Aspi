"""
Module de gestion de l'interface utilisateur et des thèmes
Permet de basculer entre les modes clair et sombre
"""

import customtkinter as ctk
import json
import os
import logging

class ThemeManager:
    """Gestionnaire de thèmes pour l'application"""
    
    # Couleurs pour les différents thèmes
    THEMES = {
        "dark": {
            "primary": "#4361ee",
            "success": "#4cc9f0",
            "error": "#ff6b6b",
            "warning": "#ffd166",
            "background": "#1a1a1a",
            "text": "#ffffff",
            "text_secondary": "#b3b3b3"
        },
        "light": {
            "primary": "#3b82f6",
            "success": "#10b981",
            "error": "#ef4444",
            "warning": "#f59e0b",
            "background": "#f9fafb",
            "text": "#111827",
            "text_secondary": "#6b7280"
        },
        "blue": {
            "primary": "#0ea5e9",
            "success": "#34d399",
            "error": "#f87171",
            "warning": "#fbbf24",
            "background": "#0f172a",
            "text": "#f8fafc",
            "text_secondary": "#cbd5e1"
        }
    }
    
    def __init__(self, config_dir='config'):
        """Initialise le gestionnaire de thèmes"""
        self.config_dir = config_dir
        self.config_file = os.path.join(config_dir, 'theme_config.json')
        self.current_theme = "dark"  # Thème par défaut
        self.load_config()
        
    def load_config(self):
        """Charge la configuration du thème"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    if 'theme' in config and config['theme'] in self.THEMES:
                        self.current_theme = config['theme']
                        logging.info(f"Thème chargé: {self.current_theme}")
            except Exception as e:
                logging.error(f"Erreur lors du chargement de la configuration du thème: {e}")
        else:
            logging.info(f"Utilisation du thème par défaut: {self.current_theme}")
            
    def save_config(self):
        """Sauvegarde la configuration du thème"""
        try:
            os.makedirs(self.config_dir, exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump({'theme': self.current_theme}, f)
            logging.info(f"Configuration du thème sauvegardée: {self.current_theme}")
        except Exception as e:
            logging.error(f"Erreur lors de la sauvegarde de la configuration du thème: {e}")
            
    def get_theme_colors(self):
        """Retourne les couleurs du thème actuel"""
        return self.THEMES.get(self.current_theme, self.THEMES["dark"])
        
    def get_available_themes(self):
        """Retourne la liste des thèmes disponibles"""
        return list(self.THEMES.keys())
        
    def set_theme(self, theme_name):
        """Définit le thème actif"""
        if theme_name in self.THEMES:
            self.current_theme = theme_name
            self.save_config()
            
            # Mettre à jour l'apparence de customtkinter
            appearance_mode = "Dark" if theme_name in ["dark", "blue"] else "Light"
            ctk.set_appearance_mode(appearance_mode)
            
            # Définir le thème de couleur
            if theme_name == "dark":
                ctk.set_default_color_theme("blue")
            elif theme_name == "light":
                ctk.set_default_color_theme("blue")
            elif theme_name == "blue":
                ctk.set_default_color_theme("dark-blue")
                
            return True
        else:
            logging.error(f"Thème inconnu: {theme_name}")
            return False
            
    def toggle_theme(self):
        """Bascule entre le mode clair et sombre"""
        if self.current_theme == "dark":
            self.set_theme("light")
        else:
            self.set_theme("dark")
            
class UIManager:
    """Gestionnaire d'interface utilisateur"""
    
    def __init__(self, root=None):
        self.root = root
        self.theme_manager = ThemeManager()
        self.colors = self.theme_manager.get_theme_colors()
        self.frames = {}  # Pour stocker les références aux différents frames
        
    def set_root(self, root):
        """Définit la fenêtre racine"""
        self.root = root
        
    def get_colors(self):
        """Retourne les couleurs du thème actuel"""
        return self.colors
        
    def update_colors(self):
        """Met à jour les couleurs après un changement de thème"""
        self.colors = self.theme_manager.get_theme_colors()
        
    def create_theme_switch(self, parent):
        """Crée un switch pour basculer entre les thèmes"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        
        # Label pour le texte
        theme_label = ctk.CTkLabel(frame, text="Thème:", font=("Arial", 12))
        theme_label.pack(side="left", padx=(5, 10))
        
        # Menu déroulant pour choisir le thème
        theme_var = ctk.StringVar(value=self.theme_manager.current_theme)
        
        def on_theme_change(choice):
            self.theme_manager.set_theme(choice)
            self.update_colors()
            
        theme_menu = ctk.CTkComboBox(
            frame,
            values=self.theme_manager.get_available_themes(),
            variable=theme_var,
            command=on_theme_change,
            width=120
        )
        theme_menu.pack(side="left")
        
        return frame
        
    def register_frame(self, name, frame):
        """Enregistre un frame pour pouvoir y accéder plus tard"""
        self.frames[name] = frame
        
    def get_frame(self, name):
        """Récupère un frame enregistré"""
        return self.frames.get(name)
        
    def show_frame(self, name):
        """Affiche un frame spécifique"""
        if name in self.frames:
            # Masquer tous les frames
            for frame in self.frames.values():
                frame.pack_forget()
                
            # Afficher le frame demandé
            self.frames[name].pack(fill="both", expand=True)
            return True
        else:
            logging.error(f"Frame inconnu: {name}")
            return False
            
    def create_scrollable_table(self, parent, columns, data=None, height=300, select_callback=None):
        """
        Crée un tableau défilable avec des en-têtes de colonnes
        
        Args:
            parent: Widget parent
            columns: Liste de tuples (id, label, width)
            data: Liste de dictionnaires pour les données initiales
            height: Hauteur du tableau
            select_callback: Fonction appelée lors de la sélection d'une ligne
            
        Returns:
            (frame, treeview) - Le frame contenant le tableau et le treeview
        """
        frame = ctk.CTkFrame(parent)
        
        # Import tkinter.ttk pour Treeview
        import tkinter.ttk as ttk
        
        # Créer le Treeview
        tree = ttk.Treeview(frame, columns=[col[0] for col in columns], show="headings", height=height)
        
        # Configurer les en-têtes
        for col_id, col_label, col_width in columns:
            tree.heading(col_id, text=col_label)
            tree.column(col_id, width=col_width, anchor="center")
            
        # Ajouter une scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Placer les widgets
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Ajouter les données si fournies
        if data:
            for item in data:
                values = [item.get(col[0], "") for col in columns]
                tree.insert("", "end", values=values)
                
        # Configurer le callback de sélection
        if select_callback:
            tree.bind("<<TreeviewSelect>>", lambda e: select_callback(tree.item(tree.selection()[0])["values"] if tree.selection() else None))
            
        return frame, tree
