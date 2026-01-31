"""
Modelo de Categoria
Representa uma categoria de eventos
"""

class Categoria:
    """Classe que representa uma categoria"""
    
    def __init__(self, id_categoria, nome, descricao=""):
        """Inicializa uma categoria"""
        self._id = id_categoria
        self._nome = nome
        self._descricao = descricao
    
    # Getters
    def get_id(self):
        return self._id
    
    def get_nome(self):
        return self._nome
    
    def get_descricao(self):
        return self._descricao
    
    # Setters
    def set_nome(self, nome):
        self._nome = nome
    
    def set_descricao(self, descricao):
        self._descricao = descricao
    
    # Serialização
    def para_dicionario(self):
        """Converte para dicionário"""
        return {
            'id': self._id,
            'nome': self._nome,
            'descricao': self._descricao
        }
    
    def __str__(self):
        return f"Categoria({self._nome})"
