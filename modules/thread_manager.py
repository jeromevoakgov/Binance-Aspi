"""
Module de gestion des threads pour Binance Solana Converter Pro
Fournit un pool de threads sécurisé et une gestion d'erreurs robuste
"""

import threading
import queue
import logging
import time
from concurrent.futures import ThreadPoolExecutor, Future
from typing import Callable, Any, Optional, Dict
from .exceptions import ConverterException

class ThreadManager:
    """Gestionnaire de threads avec pool et gestion d'erreurs"""
    
    def __init__(self, max_workers: int = 5):
        """
        Initialise le gestionnaire de threads
        
        Args:
            max_workers: Nombre maximum de threads simultanés
        """
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.active_tasks: Dict[str, Future] = {}
        self.task_counter = 0
        self.lock = threading.Lock()
        
    def submit_task(self, func: Callable, *args, task_name: Optional[str] = None, 
                   callback: Optional[Callable] = None, error_callback: Optional[Callable] = None, **kwargs) -> str:
        """
        Soumet une tâche au pool de threads
        
        Args:
            func: Fonction à exécuter
            *args: Arguments positionnels
            task_name: Nom de la tâche (optionnel)
            callback: Fonction appelée en cas de succès
            error_callback: Fonction appelée en cas d'erreur
            **kwargs: Arguments nommés
            
        Returns:
            str: ID de la tâche
        """
        with self.lock:
            self.task_counter += 1
            task_id = f"task_{self.task_counter}"
            
        if not task_name:
            task_name = f"{func.__name__}_{task_id}"
            
        # Wrapper pour gérer les callbacks et erreurs
        def task_wrapper():
            try:
                logging.info(f"Démarrage de la tâche: {task_name}")
                result = func(*args, **kwargs)
                
                if callback:
                    try:
                        callback(result)
                    except Exception as e:
                        logging.error(f"Erreur dans le callback de {task_name}: {e}")
                
                logging.info(f"Tâche terminée avec succès: {task_name}")
                return result
                
            except Exception as e:
                logging.error(f"Erreur dans la tâche {task_name}: {e}")
                
                if error_callback:
                    try:
                        error_callback(e)
                    except Exception as callback_error:
                        logging.error(f"Erreur dans le callback d'erreur de {task_name}: {callback_error}")
                
                raise
            finally:
                # Nettoyer la tâche de la liste active
                with self.lock:
                    if task_id in self.active_tasks:
                        del self.active_tasks[task_id]
        
        # Soumettre la tâche
        future = self.executor.submit(task_wrapper)
        
        with self.lock:
            self.active_tasks[task_id] = future
            
        return task_id
    
    def get_task_status(self, task_id: str) -> Optional[str]:
        """
        Obtient le statut d'une tâche
        
        Args:
            task_id: ID de la tâche
            
        Returns:
            str: 'running', 'completed', 'failed', ou None si non trouvée
        """
        with self.lock:
            if task_id not in self.active_tasks:
                return None
                
            future = self.active_tasks[task_id]
            
        if future.done():
            if future.exception():
                return 'failed'
            else:
                return 'completed'
        else:
            return 'running'
    
    def cancel_task(self, task_id: str) -> bool:
        """
        Annule une tâche
        
        Args:
            task_id: ID de la tâche
            
        Returns:
            bool: True si annulée, False sinon
        """
        with self.lock:
            if task_id not in self.active_tasks:
                return False
                
            future = self.active_tasks[task_id]
            
        return future.cancel()
    
    def wait_for_task(self, task_id: str, timeout: Optional[float] = None) -> Any:
        """
        Attend qu'une tâche se termine
        
        Args:
            task_id: ID de la tâche
            timeout: Timeout en secondes
            
        Returns:
            Résultat de la tâche
            
        Raises:
            Exception: Si la tâche échoue
        """
        with self.lock:
            if task_id not in self.active_tasks:
                raise ValueError(f"Tâche {task_id} non trouvée")
                
            future = self.active_tasks[task_id]
            
        return future.result(timeout=timeout)
    
    def get_active_tasks(self) -> Dict[str, str]:
        """
        Obtient la liste des tâches actives
        
        Returns:
            Dict[str, str]: Mapping task_id -> status
        """
        with self.lock:
            return {task_id: self.get_task_status(task_id) 
                   for task_id in self.active_tasks.keys()}
    
    def shutdown(self, wait: bool = True):
        """
        Arrête le gestionnaire de threads
        
        Args:
            wait: Attendre que toutes les tâches se terminent
        """
        logging.info("Arrêt du gestionnaire de threads...")
        self.executor.shutdown(wait=wait)
        
        with self.lock:
            self.active_tasks.clear()

class SafeThreadRunner:
    """Runner de threads avec gestion d'erreurs pour l'interface utilisateur"""
    
    def __init__(self, thread_manager: ThreadManager):
        self.thread_manager = thread_manager
        
    def run_with_ui_callback(self, func: Callable, success_message: str = None, 
                           error_message: str = None, ui_callback: Callable = None,
                           *args, **kwargs) -> str:
        """
        Exécute une fonction dans un thread avec callbacks UI
        
        Args:
            func: Fonction à exécuter
            success_message: Message de succès à afficher
            error_message: Message d'erreur à afficher
            ui_callback: Callback pour mettre à jour l'UI
            *args, **kwargs: Arguments pour la fonction
            
        Returns:
            str: ID de la tâche
        """
        def success_callback(result):
            if success_message and ui_callback:
                ui_callback('success', success_message, result)
            elif ui_callback:
                ui_callback('success', "Opération réussie", result)
                
        def error_callback(error):
            error_msg = error_message or f"Erreur: {str(error)}"
            if ui_callback:
                ui_callback('error', error_msg, error)
                
        return self.thread_manager.submit_task(
            func, *args, 
            callback=success_callback,
            error_callback=error_callback,
            **kwargs
        )
    
    def run_api_operation(self, operation: Callable, operation_name: str,
                         ui_callback: Callable = None, *args, **kwargs) -> str:
        """
        Exécute une opération API avec gestion d'erreurs spécialisée
        
        Args:
            operation: Opération API à exécuter
            operation_name: Nom de l'opération pour les logs
            ui_callback: Callback pour l'UI
            *args, **kwargs: Arguments pour l'opération
            
        Returns:
            str: ID de la tâche
        """
        def wrapped_operation():
            try:
                return operation(*args, **kwargs)
            except ConverterException as e:
                # Erreurs métier - on les remonte telles quelles
                raise
            except Exception as e:
                # Erreurs techniques - on les wrappe
                logging.error(f"Erreur technique dans {operation_name}: {e}")
                raise ConverterException(f"Erreur technique: {str(e)}")
                
        return self.run_with_ui_callback(
            wrapped_operation,
            success_message=f"{operation_name} réussie",
            error_message=f"Erreur lors de {operation_name}",
            ui_callback=ui_callback,
            task_name=operation_name
        )

# Instance globale du gestionnaire de threads
_thread_manager = None

def get_thread_manager() -> ThreadManager:
    """Obtient l'instance globale du gestionnaire de threads"""
    global _thread_manager
    if _thread_manager is None:
        _thread_manager = ThreadManager()
    return _thread_manager

def shutdown_thread_manager():
    """Arrête le gestionnaire de threads global"""
    global _thread_manager
    if _thread_manager:
        _thread_manager.shutdown()
        _thread_manager = None
