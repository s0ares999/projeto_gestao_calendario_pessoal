"""
Serviço de Persistência
Responsável por guardar e carregar dados em ficheiros JSON
"""

import json
import os

class ServicoPersistencia:
    """
    Classe que gere a persistência de dados em ficheiros
    """
    
    def __init__(self, diretorio_dados="dados"):
        """
        Inicializa o serviço de persistência
        
        Parâmetros:
            diretorio_dados: pasta onde os ficheiros serão guardados
        """
        self._diretorio = diretorio_dados
        self._criar_diretorio_se_necessario()
    
    def _criar_diretorio_se_necessario(self):
        """Cria o diretório de dados se não existir"""
        if not os.path.exists(self._diretorio):
            os.makedirs(self._diretorio)
    
    def _obter_caminho_ficheiro(self, nome_ficheiro):
        """
        Obtém o caminho completo para um ficheiro
        
        Parâmetros:
            nome_ficheiro: nome do ficheiro
            
        Retorna:
            Caminho completo do ficheiro
        """
        return os.path.join(self._diretorio, nome_ficheiro)
    
    def guardar(self, nome_ficheiro, dados):
        """
        Guarda dados num ficheiro JSON
        
        Parâmetros:
            nome_ficheiro: nome do ficheiro
            dados: dados a guardar (deve ser serializável em JSON)
        """
        caminho = self._obter_caminho_ficheiro(nome_ficheiro)
        try:
            with open(caminho, 'w', encoding='utf-8') as ficheiro:
                json.dump(dados, ficheiro, indent=4, ensure_ascii=False)
        except Exception as e:
            raise IOError(f"Erro ao guardar ficheiro {nome_ficheiro}: {str(e)}")
    
    def carregar(self, nome_ficheiro):
        """
        Carrega dados de um ficheiro JSON
        
        Parâmetros:
            nome_ficheiro: nome do ficheiro
            
        Retorna:
            Dados carregados ou None se o ficheiro não existir
        """
        caminho = self._obter_caminho_ficheiro(nome_ficheiro)
        if not os.path.exists(caminho):
            return None
        
        try:
            with open(caminho, 'r', encoding='utf-8') as ficheiro:
                return json.load(ficheiro)
        except Exception as e:
            raise IOError(f"Erro ao carregar ficheiro {nome_ficheiro}: {str(e)}")
    
    def existe_ficheiro(self, nome_ficheiro):
        """
        Verifica se um ficheiro existe
        
        Parâmetros:
            nome_ficheiro: nome do ficheiro
            
        Retorna:
            True se o ficheiro existir, False caso contrário
        """
        caminho = self._obter_caminho_ficheiro(nome_ficheiro)
        return os.path.exists(caminho)
