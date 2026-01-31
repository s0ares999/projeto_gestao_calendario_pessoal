"""
Aplicação Web de Gestão de Calendário Pessoal
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
from services import ServicoPersistencia, GestorUtilizadores, GestorCategorias, GestorEventos

app = Flask(__name__)
app.secret_key = 'chave-secreta-calendario-2026'

# Inicializa os serviços
persistencia = ServicoPersistencia()
gestor_utilizadores = GestorUtilizadores(persistencia)
gestor_categorias = GestorCategorias(persistencia)
gestor_eventos = GestorEventos(persistencia)


@app.route('/')
def index():
    """Página inicial"""
    if 'utilizador_id' in session:
        return redirect(url_for('calendario'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        utilizador = gestor_utilizadores.autenticar(email, password)
        if utilizador:
            session['utilizador_id'] = utilizador.get_id()
            session['utilizador_nome'] = utilizador.get_nome()
            session['utilizador_perfil'] = utilizador.get_perfil()
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('calendario'))
        else:
            flash('Email ou palavra-passe incorretos', 'error')
    
    return render_template('login.html')


@app.route('/registar', methods=['GET', 'POST'])
def registar():
    """Página de registo"""
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        password = request.form.get('password')
        perfil = request.form.get('perfil', 'normal')
        
        try:
            gestor_utilizadores.registar_utilizador(nome, email, password, perfil)
            flash('Registo realizado com sucesso! Faça login.', 'success')
            return redirect(url_for('login'))
        except ValueError as e:
            flash(str(e), 'error')
    
    # Verifica se existem utilizadores (para permitir criar o primeiro admin)
    tem_utilizadores = len(gestor_utilizadores.listar_utilizadores()) > 0
    
    return render_template('registar.html', tem_utilizadores=tem_utilizadores)


@app.route('/logout')
def logout():
    """Termina a sessão"""
    session.clear()
    flash('Sessão terminada', 'info')
    return redirect(url_for('login'))


@app.route('/calendario')
def calendario():
    """Página do calendário"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    eventos = gestor_eventos.listar_eventos()
    categorias = gestor_categorias.listar_categorias()
    
    eventos_dados = []
    for evento in eventos:
        categoria = gestor_categorias.obter_categoria(evento.get_categoria_id())
        eventos_dados.append({
            'id': evento.get_id(),
            'titulo': evento.get_titulo(),
            'descricao': evento.get_descricao(),
            'data_inicio': evento.get_data_inicio().strftime('%d/%m/%Y %H:%M'),
            'data_fim': evento.get_data_fim().strftime('%d/%m/%Y %H:%M'),
            'categoria': categoria.get_nome() if categoria else 'Sem categoria',
            'prioridade': evento.get_prioridade()
        })
    
    return render_template('calendario.html', eventos=eventos_dados, categorias=categorias)


@app.route('/calendario/anual')
@app.route('/calendario/anual/<int:ano>/<int:mes>')
def calendario_anual(ano=None, mes=None):
    """Vista de calendário mensal com navegação"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    from datetime import datetime
    import calendar
    
    # Se não especificado, usar mês e ano atual
    agora = datetime.now()
    if ano is None:
        ano = agora.year
    if mes is None:
        mes = agora.month
    
    # Validar mês e ano
    if mes < 1 or mes > 12:
        mes = agora.month
        ano = agora.year
    
    # Calcular mês anterior e próximo
    mes_anterior = mes - 1
    ano_anterior = ano
    if mes_anterior < 1:
        mes_anterior = 12
        ano_anterior = ano - 1
    
    mes_proximo = mes + 1
    ano_proximo = ano
    if mes_proximo > 12:
        mes_proximo = 1
        ano_proximo = ano + 1
    
    # Obter todos os eventos
    eventos = gestor_eventos.listar_eventos()
    
    # Organizar eventos por data
    eventos_por_data = {}
    for evento in eventos:
        data_key = evento.get_data_inicio().strftime('%Y-%m-%d')
        if data_key not in eventos_por_data:
            eventos_por_data[data_key] = []
        
        categoria = gestor_categorias.obter_categoria(evento.get_categoria_id())
        eventos_por_data[data_key].append({
            'id': evento.get_id(),
            'titulo': evento.get_titulo(),
            'hora': evento.get_data_inicio().strftime('%H:%M'),
            'categoria': categoria.get_nome() if categoria else 'Sem categoria',
            'prioridade': evento.get_prioridade()
        })
    
    # Nomes dos meses
    mes_nomes = [
        'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
        'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
    ]
    
    # Gerar calendário para o mês selecionado
    cal = calendar.monthcalendar(ano, mes)
    semanas = []
    
    for semana in cal:
        dias = []
        for dia in semana:
            if dia == 0:
                dias.append({'numero': '', 'eventos': []})
            else:
                data_key = f"{ano}-{mes:02d}-{dia:02d}"
                eventos_dia = eventos_por_data.get(data_key, [])
                dias.append({
                    'numero': dia,
                    'data_completa': data_key,
                    'eventos': eventos_dia
                })
        semanas.append(dias)
    
    return render_template('calendario_anual.html', 
                         ano=ano, 
                         mes=mes,
                         mes_nome=mes_nomes[mes-1],
                         semanas=semanas,
                         mes_anterior=mes_anterior,
                         ano_anterior=ano_anterior,
                         mes_proximo=mes_proximo,
                         ano_proximo=ano_proximo)



@app.route('/evento/novo', methods=['GET', 'POST'])
def novo_evento():
    """Criar novo evento"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        descricao = request.form.get('descricao')
        data_inicio_str = request.form.get('data_inicio')
        data_fim_str = request.form.get('data_fim')
        categoria_id = int(request.form.get('categoria_id'))
        prioridade = request.form.get('prioridade')
        
        try:
            data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%dT%H:%M')
            data_fim = datetime.strptime(data_fim_str, '%Y-%m-%dT%H:%M')
            
            gestor_eventos.criar_evento(titulo, descricao, data_inicio, data_fim, categoria_id, prioridade)
            flash('Evento criado com sucesso!', 'success')
            return redirect(url_for('calendario'))
        except ValueError as e:
            flash(str(e), 'error')
    
    categorias = gestor_categorias.listar_categorias()
    return render_template('evento_form.html', categorias=categorias, evento=None)


@app.route('/evento/editar/<int:id_evento>', methods=['GET', 'POST'])
def editar_evento(id_evento):
    """Editar evento existente"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    evento = gestor_eventos.obter_evento(id_evento)
    if not evento:
        flash('Evento não encontrado', 'error')
        return redirect(url_for('calendario'))
    
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        descricao = request.form.get('descricao')
        data_inicio_str = request.form.get('data_inicio')
        data_fim_str = request.form.get('data_fim')
        categoria_id = int(request.form.get('categoria_id'))
        prioridade = request.form.get('prioridade')
        
        try:
            data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%dT%H:%M')
            data_fim = datetime.strptime(data_fim_str, '%Y-%m-%dT%H:%M')
            
            gestor_eventos.atualizar_evento(id_evento, titulo, descricao, data_inicio, data_fim, categoria_id, prioridade)
            flash('Evento atualizado com sucesso!', 'success')
            return redirect(url_for('calendario'))
        except ValueError as e:
            flash(str(e), 'error')
    
    categorias = gestor_categorias.listar_categorias()
    evento_dados = {
        'id': evento.get_id(),
        'titulo': evento.get_titulo(),
        'descricao': evento.get_descricao(),
        'data_inicio': evento.get_data_inicio().strftime('%Y-%m-%dT%H:%M'),
        'data_fim': evento.get_data_fim().strftime('%Y-%m-%dT%H:%M'),
        'categoria_id': evento.get_categoria_id(),
        'prioridade': evento.get_prioridade()
    }
    
    return render_template('evento_form.html', categorias=categorias, evento=evento_dados)


@app.route('/evento/eliminar/<int:id_evento>')
def eliminar_evento(id_evento):
    """Eliminar evento"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    if gestor_eventos.eliminar_evento(id_evento):
        flash('Evento eliminado com sucesso!', 'success')
    else:
        flash('Erro ao eliminar evento', 'error')
    
    return redirect(url_for('calendario'))


@app.route('/categorias')
def categorias():
    """Página de gestão de categorias"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    # Apenas administradores podem gerir categorias
    if session.get('utilizador_perfil') != 'admin':
        flash('Apenas administradores podem gerir categorias', 'error')
        return redirect(url_for('calendario'))
    
    categorias_lista = gestor_categorias.listar_categorias()
    
    categorias_dados = [
        {
            'id': cat.get_id(),
            'nome': cat.get_nome(),
            'descricao': cat.get_descricao()
        }
        for cat in categorias_lista
    ]
    
    return render_template('categorias.html', categorias=categorias_dados)


@app.route('/categoria/nova', methods=['GET', 'POST'])
def nova_categoria():
    """Criar nova categoria"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    # Apenas administradores podem criar categorias
    if session.get('utilizador_perfil') != 'admin':
        flash('Apenas administradores podem criar categorias', 'error')
        return redirect(url_for('calendario'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        descricao = request.form.get('descricao')
        
        try:
            gestor_categorias.criar_categoria(nome, descricao)
            flash('Categoria criada com sucesso!', 'success')
            return redirect(url_for('categorias'))
        except ValueError as e:
            flash(str(e), 'error')
    
    return render_template('categoria_form.html', categoria=None)


@app.route('/categoria/editar/<int:id_categoria>', methods=['GET', 'POST'])
def editar_categoria(id_categoria):
    """Editar categoria existente"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    # Apenas administradores podem editar categorias
    if session.get('utilizador_perfil') != 'admin':
        flash('Apenas administradores podem editar categorias', 'error')
        return redirect(url_for('calendario'))
    
    categoria = gestor_categorias.obter_categoria(id_categoria)
    if not categoria:
        flash('Categoria não encontrada', 'error')
        return redirect(url_for('categorias'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        descricao = request.form.get('descricao')
        
        try:
            gestor_categorias.atualizar_categoria(id_categoria, nome, descricao)
            flash('Categoria atualizada com sucesso!', 'success')
            return redirect(url_for('categorias'))
        except ValueError as e:
            flash(str(e), 'error')
    
    return render_template('categoria_form.html', categoria=categoria)


@app.route('/categoria/eliminar/<int:id_categoria>')
def eliminar_categoria(id_categoria):
    """Eliminar categoria"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    # Apenas administradores podem eliminar categorias
    if session.get('utilizador_perfil') != 'admin':
        flash('Apenas administradores podem eliminar categorias', 'error')
        return redirect(url_for('calendario'))
    
    if gestor_categorias.eliminar_categoria(id_categoria):
        flash('Categoria eliminada com sucesso!', 'success')
    else:
        flash('Erro ao eliminar categoria', 'error')
    
    return redirect(url_for('categorias'))


@app.route('/utilizadores')
def utilizadores():
    """Página de gestão de utilizadores (apenas admin)"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    # Apenas administradores podem gerir utilizadores
    if session.get('utilizador_perfil') != 'admin':
        flash('Apenas administradores podem gerir utilizadores', 'error')
        return redirect(url_for('calendario'))
    
    lista_utilizadores = gestor_utilizadores.listar_utilizadores()
    
    utilizadores_dados = [
        {
            'id': u.get_id(),
            'nome': u.get_nome(),
            'email': u.get_email(),
            'perfil': u.get_perfil(),
            'e_admin': u.e_admin()
        }
        for u in lista_utilizadores
    ]
    
    return render_template('utilizadores.html', utilizadores=utilizadores_dados)


@app.route('/utilizador/eliminar/<int:id_utilizador>')
def eliminar_utilizador(id_utilizador):
    """Eliminar utilizador (apenas admin)"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    # Apenas administradores podem eliminar utilizadores
    if session.get('utilizador_perfil') != 'admin':
        flash('Apenas administradores podem eliminar utilizadores', 'error')
        return redirect(url_for('calendario'))
    
    # Não pode eliminar a si próprio
    if id_utilizador == session.get('utilizador_id'):
        flash('Não pode eliminar o seu próprio utilizador', 'error')
        return redirect(url_for('utilizadores'))
    
    if gestor_utilizadores.eliminar_utilizador(id_utilizador):
        flash('Utilizador eliminado com sucesso!', 'success')
    else:
        flash('Erro ao eliminar utilizador', 'error')
    
    return redirect(url_for('utilizadores'))


@app.route('/relatorios')
def relatorios():
    """Página de relatórios e estatísticas"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    # Obter estatísticas
    estatisticas = gestor_eventos.obter_estatisticas()
    total = estatisticas['total']
    
    # Obter categorias para mapear IDs para nomes
    categorias = gestor_categorias.listar_categorias()
    categorias_dict = {cat.get_id(): cat.get_nome() for cat in categorias}
    
    # Converter IDs de categorias para nomes e calcular percentagens
    por_categoria_dados = []
    for cat_id, count in estatisticas['por_categoria'].items():
        nome_cat = categorias_dict.get(cat_id, 'Sem categoria')
        percentagem = (count / total * 100) if total > 0 else 0
        por_categoria_dados.append({
            'nome': nome_cat,
            'count': count,
            'percentagem': percentagem
        })
    
    # Calcular percentagens para prioridades
    por_prioridade_dados = []
    for prioridade in ['alta', 'media', 'baixa']:
        count = estatisticas['por_prioridade'].get(prioridade, 0)
        percentagem = (count / total * 100) if total > 0 else 0
        por_prioridade_dados.append({
            'prioridade': prioridade,
            'count': count,
            'percentagem': percentagem
        })
    
    # Próximos eventos
    proximos_eventos = gestor_eventos.obter_proximos_eventos(5)
    proximos_dados = []
    for evento in proximos_eventos:
        categoria = gestor_categorias.obter_categoria(evento.get_categoria_id())
        proximos_dados.append({
            'titulo': evento.get_titulo(),
            'data_inicio': evento.get_data_inicio().strftime('%d/%m/%Y %H:%M'),
            'categoria': categoria.get_nome() if categoria else 'Sem categoria',
            'prioridade': evento.get_prioridade()
        })
    
    # Eventos do mês atual
    eventos_mes = gestor_eventos.obter_eventos_mes_atual()
    
    return render_template('relatorios.html', 
                         total_eventos=total,
                         por_prioridade=por_prioridade_dados,
                         por_categoria=por_categoria_dados,
                         proximos_eventos=proximos_dados,
                         eventos_mes=len(eventos_mes))


@app.route('/relatorios/periodo', methods=['GET', 'POST'])
def relatorios_periodo():
    """Relatório de eventos por período"""
    if 'utilizador_id' not in session:
        return redirect(url_for('login'))
    
    eventos_periodo = []
    data_inicio_str = ''
    data_fim_str = ''
    
    if request.method == 'POST':
        data_inicio_str = request.form.get('data_inicio')
        data_fim_str = request.form.get('data_fim')
        
        try:
            data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d')
            data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d')
            data_fim = data_fim.replace(hour=23, minute=59, second=59)
            
            eventos = gestor_eventos.obter_eventos_por_periodo(data_inicio, data_fim)
            
            for evento in eventos:
                categoria = gestor_categorias.obter_categoria(evento.get_categoria_id())
                eventos_periodo.append({
                    'titulo': evento.get_titulo(),
                    'descricao': evento.get_descricao(),
                    'data_inicio': evento.get_data_inicio().strftime('%d/%m/%Y %H:%M'),
                    'data_fim': evento.get_data_fim().strftime('%d/%m/%Y %H:%M'),
                    'categoria': categoria.get_nome() if categoria else 'Sem categoria',
                    'prioridade': evento.get_prioridade()
                })
        except ValueError as e:
            flash('Datas inválidas', 'error')
    
    return render_template('relatorios_periodo.html', 
                         eventos=eventos_periodo,
                         data_inicio=data_inicio_str,
                         data_fim=data_fim_str)


if __name__ == '__main__':
    app.run(debug=True, port=5000)


