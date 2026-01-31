"""
Gestor de Categorias
Gere operações relacionadas com categorias de eventos
"""

from models.categoria import Categoria
from services.persistencia import ServicoPersistencia

class GestorCategorias:
    """
    Classe responsável pela gestão de categorias
    """
    
    def __init__(self, servico_persistencia):
        """
        Inicializa o gestor de categorias
        
        Parâmetros:
            servico_persistencia: instância do serviço de persistência
        """
        self._persistencia = servico_persistencia
        self._categorias = {}
        self._proximo_id = 1
        self._carregar_categorias()
        self._criar_categorias_padrao()
    
    def _carregar_categorias(self):
        """Carrega categorias do ficheiro de persistência"""
        dados = self._persistencia.carregar('categorias.json')
        if dados:
            for cat_dict in dados:
                categoria = Categoria(
                    cat_dict['id'],
                    cat_dict['nome'],
                    cat_dict['descricao']
                )
                self._categorias[categoria.get_id()] = categoria
                if categoria.get_id() >= self._proximo_id:
                    self._proximo_id = categoria.get_id() + 1
    
    def _guardar_categorias(self):
        """Guarda categorias no ficheiro de persistência"""
        dados = [cat.para_dicionario() for cat in self._categorias.values()]
        self._persistencia.guardar('categorias.json', dados)
    
    def _criar_categorias_padrao(self):
        """Cria categorias padrão se não existirem"""
        if len(self._categorias) == 0:
            categorias_padrao = [
                ("Trabalho", "Eventos relacionados com trabalho"),
                ("Estudo", "Eventos de estudo e formação"),
                ("Saúde", "Consultas e atividades de saúde"),
                ("Lazer", "Atividades de lazer e entretenimento"),
                ("Família", "Eventos familiares")
            ]
            
            for nome, descricao in categorias_padrao:
                self.criar_categoria(nome, descricao)
    
    def criar_categoria(self, nome, descricao=""):
        """
        Cria uma nova categoria
        
        Parâmetros:
            nome: nome da categoria
            descricao: descrição da categoria
            
        Retorna:
            A categoria criada
            
        Lança exceção se o nome já existir
        """
        # Verifica se o nome já existe
        for categoria in self._categorias.values():
            if categoria.get_nome().lower() == nome.lower():
                raise ValueError("Já existe uma categoria com esse nome")
        
        categoria = Categoria(self._proximo_id, nome, descricao)
        self._categorias[self._proximo_id] = categoria
        self._proximo_id += 1
        
        self._guardar_categorias()
        return categoria
    
    def obter_categoria(self, id_categoria):
        """
        Obtém uma categoria pelo ID
        
        Parâmetros:
            id_categoria: identificador da categoria
            
        Retorna:
            A categoria ou None se não existir
        """
        return self._categorias.get(id_categoria)
    
    def listar_categorias(self):
        """
        Lista todas as categorias
        
        Retorna:
            Lista com todas as categorias
        """
        return list(self._categorias.values())
    
    def atualizar_categoria(self, id_categoria, nome=None, descricao=None):
        """
        Atualiza uma categoria
        
        Parâmetros:
            id_categoria: identificador da categoria
            nome: novo nome (opcional)
            descricao: nova descrição (opcional)
            
        Retorna:
            True se a atualização foi bem sucedida, False caso contrário
        """
        categoria = self._categorias.get(id_categoria)
        if not categoria:
            return False
        
        if nome:
            categoria.set_nome(nome)
        if descricao is not None:
            categoria.set_descricao(descricao)
        
        self._guardar_categorias()
        return True
    
    def eliminar_categoria(self, id_categoria):
        """
        Elimina uma categoria
        
        Parâmetros:
            id_categoria: identificador da categoria
            
        Retorna:
            True se a eliminação foi bem sucedida, False caso contrário
        """
        if id_categoria in self._categorias:
            del self._categorias[id_categoria]
            self._guardar_categorias()
            return True
        return False
