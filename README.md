# 📅 Sistema de Gestão de Calendário Pessoal

Projeto de Programação Orientada a Objetos desenvolvido em Python com Flask.

## 🎯 Funcionalidades

- **Gestão de Utilizadores**: Registo, login e autenticação
- **Gestão de Eventos**: Criar, editar, visualizar e eliminar eventos
- **Gestão de Categorias**: Organizar eventos por categorias personalizadas
- **Validações**: Verificação de datas, sobreposição de eventos
- **Persistência**: Dados guardados em ficheiros JSON
- **Interface Web**: Interface moderna e intuitiva

## 🏗️ Arquitetura POO

### Modelos (models/)
- **Utilizador**: Representa utilizadores com encapsulamento de dados
- **Evento**: Gestão de eventos com validações
- **Categoria**: Classificação de eventos

### Serviços (services/)
- **ServicoPersistencia**: Responsável por guardar/carregar dados
- **GestorUtilizadores**: Lógica de gestão de utilizadores
- **GestorCategorias**: Lógica de gestão de categorias
- **GestorEventos**: Lógica de gestão de eventos

### Aplicação (app.py)
- Interface web Flask com rotas e templates

## 🚀 Como Executar

1. Instalar dependências:
```bash
pip install -r requirements.txt
```

2. Executar a aplicação:
```bash
python app.py
```

3. Aceder à aplicação:
```
http://localhost:5000
```

## 📋 Requisitos Implementados

✅ Gestão de utilizadores com registo e login
✅ Gestão de eventos com todos os atributos requeridos
✅ Validação de datas (fim > início)
✅ Deteção de sobreposição de eventos
✅ Gestão de categorias personalizadas
✅ Persistência em ficheiros
✅ Interface web funcional e moderna
✅ Princípios POO (Encapsulamento, Abstração, Modularidade)
✅ Tratamento de exceções

## 📁 Estrutura do Projeto

```
projeto_gestao_calendario_pessoal/
├── app.py                    # Aplicação Flask
├── requirements.txt          # Dependências
├── models/                   # Classes de domínio
│   ├── utilizador.py        # Utilizador
│   ├── evento.py            # Evento
│   └── categoria.py         # Categoria
├── services/                 # Lógica de negócio
│   ├── persistencia.py
│   ├── gestor_utilizadores.py
│   ├── gestor_categorias.py
│   └── gestor_eventos.py
├── templates/                # Templates HTML
│   ├── base.html
│   ├── login.html
│   ├── registar.html
│   ├── calendario.html
│   ├── evento_form.html
│   ├── categorias.html
│   └── categoria_form.html
└── dados/                    # Ficheiros JSON (criado automaticamente)
```

## 🔐 Primeiro Acesso

1. Aceda à página de registo
2. Crie um utilizador
3. Faça login
4. As categorias padrão serão criadas automaticamente

## 💡 Conceitos POO Utilizados

- **Encapsulamento**: Atributos privados com getters/setters
- **Abstração**: Separação entre modelos e serviços
- **Modularidade**: Código organizado em módulos independentes
- **Tratamento de Exceções**: Validações com ValueError e IOError
- **Reutilização**: Classes e métodos reutilizáveis
