"""
Módulo de Modelos
Exporta as classes de domínio do sistema
"""

from .utilizador import Utilizador
from .categoria import Categoria
from .evento import Evento

__all__ = ['Utilizador', 'Categoria', 'Evento']
