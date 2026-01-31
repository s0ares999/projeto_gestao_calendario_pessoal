"""
Modelo de Evento
Representa um evento do calendário
"""

from datetime import datetime

class Evento:
    """Classe que representa um evento"""
    
    def __init__(self, id_evento, titulo, descricao, data_inicio, data_fim, categoria_id, prioridade="media"):
        """Inicializa um evento"""
        self._id = id_evento
        self._titulo = titulo
        self._descricao = descricao
        self._data_inicio = data_inicio
        self._data_fim = data_fim
        self._categoria_id = categoria_id
        self._prioridade = prioridade
        
        # Valida que data fim não seja antes de data início
        if data_fim < data_inicio:
            raise ValueError("A data de fim não pode ser anterior à data de início")
    
    # Getters
    def get_id(self):
        return self._id
    
    def get_titulo(self):
        return self._titulo
    
    def get_descricao(self):
        return self._descricao
    
    def get_data_inicio(self):
        return self._data_inicio
    
    def get_data_fim(self):
        return self._data_fim
    
    def get_categoria_id(self):
        return self._categoria_id
    
    def get_prioridade(self):
        return self._prioridade
    
    # Setters
    def set_titulo(self, titulo):
        self._titulo = titulo
    
    def set_descricao(self, descricao):
        self._descricao = descricao
    
    def set_datas(self, data_inicio, data_fim):
        if data_fim <= data_inicio:
            raise ValueError("A data de fim deve ser posterior à data de início")
        self._data_inicio = data_inicio
        self._data_fim = data_fim
    
    def set_categoria(self, categoria_id):
        self._categoria_id = categoria_id
    
    def set_prioridade(self, prioridade):
        self._prioridade = prioridade
    
    # Método de negócio
    def sobrepoe(self, outro_evento):
        """Verifica se este evento se sobrepõe a outro"""
        return not (self._data_fim <= outro_evento.get_data_inicio() or 
                   self._data_inicio >= outro_evento.get_data_fim())
    
    # Serialização
    def para_dicionario(self):
        """Converte para dicionário"""
        return {
            'id': self._id,
            'titulo': self._titulo,
            'descricao': self._descricao,
            'data_inicio': self._data_inicio.isoformat(),
            'data_fim': self._data_fim.isoformat(),
            'categoria_id': self._categoria_id,
            'prioridade': self._prioridade
        }
    
    def __str__(self):
        return f"Evento({self._titulo})"
