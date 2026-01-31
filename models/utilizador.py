"""
Modelo de Utilizador
Representa um utilizador do sistema
"""

class Utilizador:
    """Classe que representa um utilizador"""
    
    def __init__(self, id_utilizador, nome, email, password, perfil="normal"):
        """Inicializa um utilizador"""
        self._id = id_utilizador
        self._nome = nome
        self._email = email
        self._password = password
        self._perfil = perfil
    
    # Getters
    def get_id(self):
        return self._id
    
    def get_nome(self):
        return self._nome
    
    def get_email(self):
        return self._email
    
    def get_perfil(self):
        return self._perfil
    
    # Setters
    def set_nome(self, nome):
        self._nome = nome
    
    def set_email(self, email):
        self._email = email
    
    def set_password(self, password):
        self._password = password
    
    # Métodos de negócio
    def verificar_password(self, password):
        """Verifica se a password está correta"""
        return self._password == password
    
    def e_admin(self):
        """Verifica se é administrador"""
        return self._perfil == "admin"
    
    # Serialização
    def para_dicionario(self):
        """Converte para dicionário"""
        return {
            'id': self._id,
            'nome': self._nome,
            'email': self._email,
            'password': self._password,
            'perfil': self._perfil
        }
    
    def __str__(self):
        return f"Utilizador({self._nome}, {self._email})"
