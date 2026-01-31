"""
Gestor de Utilizadores
"""

from models.utilizador import Utilizador
from services.persistencia import ServicoPersistencia

class GestorUtilizadores:
    
    def __init__(self, servico_persistencia):
        self._persistencia = servico_persistencia
        self._utilizadores = {}
        self._proximo_id = 1
        self._carregar_utilizadores()
    
    def _carregar_utilizadores(self):
        """Carrega utilizadores do ficheiro"""
        dados = self._persistencia.carregar('utilizadores.json')
        if dados:
            for utilizador_dict in dados:
                utilizador = Utilizador(
                    utilizador_dict['id'],
                    utilizador_dict['nome'],
                    utilizador_dict['email'],
                    utilizador_dict['password'],
                    utilizador_dict['perfil']
                )
                self._utilizadores[utilizador.get_id()] = utilizador
                if utilizador.get_id() >= self._proximo_id:
                    self._proximo_id = utilizador.get_id() + 1
    
    def _guardar_utilizadores(self):
        """Guarda utilizadores no ficheiro"""
        dados = [utilizador.para_dicionario() for utilizador in self._utilizadores.values()]
        self._persistencia.guardar('utilizadores.json', dados)
    
    def registar_utilizador(self, nome, email, password, perfil="normal"):
        """
        Regista um novo utilizador no sistema
        
        Valida se o email já existe antes de criar.
        Gera ID único automaticamente.
        Guarda dados automaticamente após criação.
        
        Parâmetros:
            nome: nome do utilizador (str)
            email: email do utilizador - deve ser único (str)
            password: palavra-passe (str)
            perfil: tipo de perfil - "normal" ou "admin" (str, padrão: "normal")
            
        Retorna:
            Utilizador: O objeto utilizador criado
            
        Lança:
            ValueError: se o email já estiver registado
        """
        # Verifica se o email já existe (validação de regra de negócio)
        for utilizador in self._utilizadores.values():
            if utilizador.get_email() == email:
                raise ValueError("Email já registado no sistema")
        
        # Cria o novo utilizador com ID auto-incrementado
        utilizador = Utilizador(self._proximo_id, nome, email, password, perfil)
        self._utilizadores[self._proximo_id] = utilizador
        self._proximo_id += 1
        
        # Persiste os dados automaticamente
        self._guardar_utilizadores()
        return utilizador
    
    def autenticar(self, email, password):
        """
        Autentica um utilizador no sistema
        
        Verifica se existe um utilizador com o email e password fornecidos.
        Usado no processo de login.
        
        Parâmetros:
            email: email do utilizador (str)
            password: palavra-passe (str)
            
        Retorna:
            Utilizador: O objeto utilizador se autenticação bem sucedida
            None: se email não existir ou password incorreta
        """
        # Percorre todos os utilizadores
        for utilizador in self._utilizadores.values():
            # Verifica email e password
            if utilizador.get_email() == email and utilizador.verificar_password(password):
                return utilizador
        return None
    
    def obter_utilizador(self, id_utilizador):
        """
        Obtém um utilizador pelo ID
        
        Parâmetros:
            id_utilizador: identificador do utilizador
            
        Retorna:
            O utilizador ou None se não existir
        """
        return self._utilizadores.get(id_utilizador)
    
    def listar_utilizadores(self):
        """
        Lista todos os utilizadores
        
        Retorna:
            Lista com todos os utilizadores
        """
        return list(self._utilizadores.values())
    
    def atualizar_utilizador(self, id_utilizador, nome=None, email=None, password=None):
        """
        Atualiza dados de um utilizador
        
        Parâmetros:
            id_utilizador: identificador do utilizador
            nome: novo nome (opcional)
            email: novo email (opcional)
            password: nova password (opcional)
            
        Retorna:
            True se a atualização foi bem sucedida, False caso contrário
        """
        utilizador = self._utilizadores.get(id_utilizador)
        if not utilizador:
            return False
        
        if nome:
            utilizador.set_nome(nome)
        if email:
            utilizador.set_email(email)
        if password:
            utilizador.set_password(password)
        
        self._guardar_utilizadores()
        return True
