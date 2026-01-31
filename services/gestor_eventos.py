"""
Gestor de Eventos
Gere operações relacionadas com eventos do calendário
"""

from datetime import datetime
from models.evento import Evento
from services.persistencia import ServicoPersistencia

class GestorEventos:
    """
    Classe responsável pela gestão de eventos
    """
    
    def __init__(self, servico_persistencia):
        """
        Inicializa o gestor de eventos
        
        Parâmetros:
            servico_persistencia: instância do serviço de persistência
        """
        self._persistencia = servico_persistencia
        self._eventos = {}
        self._proximo_id = 1
        self._carregar_eventos()
    
    def _carregar_eventos(self):
        """Carrega eventos do ficheiro de persistência"""
        dados = self._persistencia.carregar('eventos.json')
        if dados:
            for evento_dict in dados:
                evento = Evento(
                    evento_dict['id'],
                    evento_dict['titulo'],
                    evento_dict['descricao'],
                    datetime.fromisoformat(evento_dict['data_inicio']),
                    datetime.fromisoformat(evento_dict['data_fim']),
                    evento_dict['categoria_id'],
                    evento_dict['prioridade']
                )
                self._eventos[evento.get_id()] = evento
                if evento.get_id() >= self._proximo_id:
                    self._proximo_id = evento.get_id() + 1
    
    def _guardar_eventos(self):
        """Guarda eventos no ficheiro de persistência"""
        dados = [evento.para_dicionario() for evento in self._eventos.values()]
        self._persistencia.guardar('eventos.json', dados)
    
    def criar_evento(self, titulo, descricao, data_inicio, data_fim, categoria_id, prioridade="media", verificar_sobreposicao=True):
        """
        Cria um novo evento
        
        Parâmetros:
            titulo: título do evento
            descricao: descrição do evento
            data_inicio: data e hora de início
            data_fim: data e hora de fim
            categoria_id: identificador da categoria
            prioridade: nível de prioridade
            verificar_sobreposicao: se True, verifica sobreposições
            
        Retorna:
            O evento criado
            
        Lança exceção se houver sobreposição ou dados inválidos
        """
        # Cria o evento (validação de datas é feita no construtor)
        evento = Evento(self._proximo_id, titulo, descricao, data_inicio, data_fim, categoria_id, prioridade)
        
        # Verifica sobreposição com outros eventos
        if verificar_sobreposicao:
            for evento_existente in self._eventos.values():
                if evento.sobrepoe(evento_existente):
                    raise ValueError(f"Evento sobrepõe-se com: {evento_existente.get_titulo()}")
        
        self._eventos[self._proximo_id] = evento
        self._proximo_id += 1
        
        self._guardar_eventos()
        return evento
    
    def obter_evento(self, id_evento):
        """
        Obtém um evento pelo ID
        
        Parâmetros:
            id_evento: identificador do evento
            
        Retorna:
            O evento ou None se não existir
        """
        return self._eventos.get(id_evento)
    
    def listar_eventos(self):
        """
        Lista todos os eventos
        
        Retorna:
            Lista com todos os eventos ordenados por data
        """
        eventos = list(self._eventos.values())
        eventos.sort(key=lambda e: e.get_data_inicio())
        return eventos
    
    def listar_eventos_por_categoria(self, categoria_id):
        """
        Lista eventos de uma categoria específica
        
        Parâmetros:
            categoria_id: identificador da categoria
            
        Retorna:
            Lista com os eventos da categoria
        """
        eventos = [e for e in self._eventos.values() if e.get_categoria_id() == categoria_id]
        eventos.sort(key=lambda e: e.get_data_inicio())
        return eventos
    
    def listar_eventos_por_periodo(self, data_inicio, data_fim):
        """
        Lista eventos num período específico
        
        Parâmetros:
            data_inicio: data de início do período
            data_fim: data de fim do período
            
        Retorna:
            Lista com os eventos no período
        """
        eventos = [
            e for e in self._eventos.values()
            if e.get_data_inicio() >= data_inicio and e.get_data_fim() <= data_fim
        ]
        eventos.sort(key=lambda e: e.get_data_inicio())
        return eventos
    
    def atualizar_evento(self, id_evento, titulo=None, descricao=None, data_inicio=None, data_fim=None, categoria_id=None, prioridade=None):
        """
        Atualiza um evento
        
        Parâmetros:
            id_evento: identificador do evento
            titulo: novo título (opcional)
            descricao: nova descrição (opcional)
            data_inicio: nova data de início (opcional)
            data_fim: nova data de fim (opcional)
            categoria_id: nova categoria (opcional)
            prioridade: nova prioridade (opcional)
            
        Retorna:
            True se a atualização foi bem sucedida, False caso contrário
        """
        evento = self._eventos.get(id_evento)
        if not evento:
            return False
        
        if titulo:
            evento.set_titulo(titulo)
        if descricao:
            evento.set_descricao(descricao)
        if data_inicio and data_fim:
            evento.set_datas(data_inicio, data_fim)
        if categoria_id:
            evento.set_categoria(categoria_id)
        if prioridade:
            evento.set_prioridade(prioridade)
        
        self._guardar_eventos()
        return True
    
    def eliminar_evento(self, id_evento):
        """
        Elimina um evento
        
        Parâmetros:
            id_evento: identificador do evento
            
        Retorna:
            True se a eliminação foi bem sucedida, False caso contrário
        """
        if id_evento in self._eventos:
            del self._eventos[id_evento]
            self._guardar_eventos()
            return True
        return False
    
    def obter_eventos_por_periodo(self, data_inicio, data_fim):
        """
        Obtém eventos num período específico
        
        Parâmetros:
            data_inicio: data de início do período
            data_fim: data de fim do período
            
        Retorna:
            Lista de eventos no período
        """
        eventos_periodo = []
        for evento in self._eventos.values():
            if (evento.get_data_inicio() >= data_inicio and 
                evento.get_data_inicio() <= data_fim):
                eventos_periodo.append(evento)
        
        return sorted(eventos_periodo, key=lambda e: e.get_data_inicio())
    
    def obter_estatisticas(self):
        """
        Calcula estatísticas sobre os eventos
        
        Retorna:
            Dicionário com estatísticas
        """
        total_eventos = len(self._eventos)
        
        # Contar por prioridade
        por_prioridade = {'alta': 0, 'media': 0, 'baixa': 0}
        for evento in self._eventos.values():
            prioridade = evento.get_prioridade()
            if prioridade in por_prioridade:
                por_prioridade[prioridade] += 1
        
        # Contar por categoria
        por_categoria = {}
        for evento in self._eventos.values():
            cat_id = evento.get_categoria_id()
            por_categoria[cat_id] = por_categoria.get(cat_id, 0) + 1
        
        return {
            'total': total_eventos,
            'por_prioridade': por_prioridade,
            'por_categoria': por_categoria
        }
    
    def obter_eventos_mes_atual(self):
        """
        Obtém eventos do mês atual
        
        Retorna:
            Lista de eventos do mês atual
        """
        from datetime import datetime
        agora = datetime.now()
        inicio_mes = agora.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Último dia do mês
        if agora.month == 12:
            fim_mes = agora.replace(year=agora.year+1, month=1, day=1, hour=23, minute=59, second=59)
        else:
            fim_mes = agora.replace(month=agora.month+1, day=1, hour=23, minute=59, second=59)
        
        return self.obter_eventos_por_periodo(inicio_mes, fim_mes)
    
    def obter_proximos_eventos(self, limite=5):
        """
        Obtém os próximos eventos
        
        Parâmetros:
            limite: número máximo de eventos a retornar
            
        Retorna:
            Lista dos próximos eventos
        """
        from datetime import datetime
        agora = datetime.now()
        
        proximos = [e for e in self._eventos.values() if e.get_data_inicio() >= agora]
        proximos_ordenados = sorted(proximos, key=lambda e: e.get_data_inicio())
        
        return proximos_ordenados[:limite]
