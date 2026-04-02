# ============================================================
# app.py — Arquivo principal do sistema PetShop Fatec
# Desenvolvido por: Arthur Silva Cunzolo e Caio Reis
# Disciplina: Programação para Internet (ILP951)
# Tema: Sistema de Gestão de Pet Shop
# ============================================================
# Este arquivo contém todas as rotas do sistema Flask,
# incluindo páginas públicas (login, cadastro, home) e
# páginas protegidas (CRUD de usuários, animais e serviços).
# Os dados são simulados com listas Python (sem banco de dados).
# ============================================================

import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename

# Criação da aplicação Flask
app = Flask(__name__)

# Chave secreta para sessões e flash messages
app.secret_key = 'petshop-manager-chave-secreta-t1-2026'

# ============================================================
# CONFIGURAÇÃO DE UPLOADS
# ============================================================
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB máx

# Cria a pasta de uploads se não existir
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ============================================================
# PERSISTÊNCIA DE DADOS EM ARQUIVO JSON
# Os dados são salvos em dados.json para não serem perdidos
# quando o servidor reiniciar (modo debug)
# ============================================================
DADOS_FILE = os.path.join(app.root_path, 'dados.json')

def carregar_dados():
    """Carrega os dados do arquivo JSON. Retorna None se não existir."""
    if os.path.exists(DADOS_FILE):
        with open(DADOS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def salvar_dados():
    """Salva os dados atuais (usuarios, animais, servicos) no arquivo JSON."""
    dados = {
        'usuarios': usuarios,
        'animais': animais,
        'servicos': servicos
    }
    with open(DADOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def arquivo_permitido(filename):
    """Verifica se a extensão do arquivo é permitida."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def salvar_foto(arquivo, prefixo):
    """Salva o arquivo de foto e retorna o nome ou None."""
    if arquivo and arquivo.filename and arquivo_permitido(arquivo.filename):
        extensao = arquivo.filename.rsplit('.', 1)[1].lower()
        nome_arquivo = f"{prefixo}_{secure_filename(arquivo.filename)}"
        caminho = os.path.join(app.config['UPLOAD_FOLDER'], nome_arquivo)
        arquivo.save(caminho)
        return nome_arquivo
    return None

# ============================================================
# DADOS — Carregados do arquivo JSON ou inicializados com padrão
# ============================================================

# Lista de usuários cadastrados no sistema
# Cada usuário possui um campo 'senha' para autenticação no login
usuarios = [
    {'id': 1, 'nome': 'Arthur Silva Cunzolo', 'email': 'arthurcunzolo13@gmail.com', 'senha': 'Zaq12wsx@!', 'perfil': 'Administrador', 'status': 'Ativo', 'foto': ''},
    {'id': 2, 'nome': 'Caio Reis', 'email': 'caiodenny@gmail.com', 'senha': 'admin123', 'perfil': 'Administrador', 'status': 'Ativo', 'foto': ''},
]

# Lista de animais atendidos pelo pet shop
animais = [
    {'id': 1, 'nome': 'Rex', 'especie': 'Cachorro', 'raca': 'Labrador', 'idade': '3 anos', 'dono': 'Carlos Henrique', 'foto': ''},
    {'id': 2, 'nome': 'Mimi', 'especie': 'Gato', 'raca': 'Siamês', 'idade': '2 anos', 'dono': 'Fernanda Souza', 'foto': ''},
    {'id': 3, 'nome': 'Thor', 'especie': 'Cachorro', 'raca': 'Pastor Alemão', 'idade': '5 anos', 'dono': 'Roberto Alves', 'foto': ''},
    {'id': 4, 'nome': 'Luna', 'especie': 'Gato', 'raca': 'Persa', 'idade': '1 ano', 'dono': 'Juliana Martins', 'foto': ''},
    {'id': 5, 'nome': 'Bob', 'especie': 'Cachorro', 'raca': 'Bulldog', 'idade': '4 anos', 'dono': 'Marcelo Dias', 'foto': ''},
    {'id': 6, 'nome': 'Pipoca', 'especie': 'Hamster', 'raca': 'Sírio', 'idade': '6 meses', 'dono': 'Beatriz Rocha', 'foto': ''},
]

# Lista de serviços oferecidos pelo pet shop
servicos = [
    {'id': 1, 'nome': 'Banho Completo', 'categoria': 'Higiene', 'preco': 'R$ 60,00', 'duracao': '1 hora', 'descricao': 'Banho com shampoo especial, secagem e perfume'},
    {'id': 2, 'nome': 'Tosa Artística', 'categoria': 'Estética', 'preco': 'R$ 80,00', 'duracao': '1h30', 'descricao': 'Tosa personalizada conforme raça e preferência'},
    {'id': 3, 'nome': 'Consulta Veterinária', 'categoria': 'Saúde', 'preco': 'R$ 120,00', 'duracao': '30 min', 'descricao': 'Avaliação clínica geral com veterinário'},
    {'id': 4, 'nome': 'Vacinação', 'categoria': 'Saúde', 'preco': 'R$ 90,00', 'duracao': '20 min', 'descricao': 'Aplicação de vacinas conforme carteirinha'},
    {'id': 5, 'nome': 'Hospedagem (diária)', 'categoria': 'Hospedagem', 'preco': 'R$ 70,00', 'duracao': '24 horas', 'descricao': 'Hospedagem com alimentação e passeios inclusos'},
    {'id': 6, 'nome': 'Adestramento Básico', 'categoria': 'Treinamento', 'preco': 'R$ 150,00', 'duracao': '1 hora', 'descricao': 'Sessão de adestramento com comandos básicos'},
]

# ============================================================
# ROTAS PÚBLICAS (sem necessidade de login)
# ============================================================

@app.route('/')
def index():
    """
    Página inicial — apresenta o Pet Shop e seus serviços.
    Funciona como o site institucional do negócio.
    Usa o template base_publica.html (sem menu do sistema).
    """
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Página de login do sistema.
    GET: exibe o formulário de login.
    POST: verifica se o usuário está cadastrado e se a senha confere.
          Recusa o login caso o e-mail não exista ou a senha esteja incorreta.
    """
    if request.method == 'POST':
        # Obtém os dados do formulário
        email = request.form.get('email')
        senha = request.form.get('senha')

        # Validação dos campos obrigatórios
        if not email or not senha:
            flash('Por favor, preencha todos os campos.', 'danger')
            return redirect(url_for('login'))

        # Consulta se o usuário está cadastrado na lista
        usuario = next((u for u in usuarios if u['email'] == email), None)

        # Se o e-mail não está cadastrado, recusa o login
        if not usuario:
            flash('E-mail não cadastrado. Verifique ou crie uma conta.', 'danger')
            return redirect(url_for('login'))

        # Verifica se a senha está correta
        if usuario.get('senha') != senha:
            flash('Senha incorreta. Tente novamente.', 'danger')
            return redirect(url_for('login'))

        # Verifica se o usuário está ativo
        if usuario.get('status') == 'Inativo':
            flash('Sua conta está inativa. Entre em contato com o administrador.', 'warning')
            return redirect(url_for('login'))

        # Login bem-sucedido — salva dados na sessão
        session['logado'] = True
        session['usuario_email'] = email
        session['usuario_nome'] = usuario['nome']
        flash(f'Bem-vindo(a), {usuario["nome"]}! Login realizado com sucesso.', 'success')
        return redirect(url_for('listar_usuarios'))

    return render_template('login.html')


@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    """
    Página de cadastro de novo usuário.
    GET: exibe o formulário de cadastro.
    POST: valida os campos e redireciona para /login com mensagem de sucesso.
    Acessível sem login.
    """
    if request.method == 'POST':
        # Obtém os dados do formulário
        nome = request.form.get('nome')
        email = request.form.get('email')
        senha = request.form.get('senha')
        confirmar_senha = request.form.get('confirmar_senha')

        # Validação dos campos obrigatórios
        if not nome or not email or not senha or not confirmar_senha:
            flash('Por favor, preencha todos os campos.', 'danger')
            return redirect(url_for('cadastro'))

        # Validação da confirmação de senha
        if senha != confirmar_senha:
            flash('As senhas não coincidem. Tente novamente.', 'danger')
            return redirect(url_for('cadastro'))

        # Verifica se o e-mail já está cadastrado
        email_existente = next((u for u in usuarios if u['email'] == email), None)
        if email_existente:
            flash('Este e-mail já está cadastrado. Faça login ou use outro e-mail.', 'danger')
            return redirect(url_for('cadastro'))

        # Cadastra o novo usuário (com senha salva para validação no login)
        novo_id = max((u['id'] for u in usuarios), default=0) + 1
        usuarios.append({
            'id': novo_id,
            'nome': nome,
            'email': email,
            'senha': senha,
            'perfil': 'Usuário',
            'status': 'Ativo',
            'foto': ''
        })

        flash('Cadastro realizado com sucesso! Faça login para continuar.', 'success')
        return redirect(url_for('login'))

    return render_template('cadastro.html')


@app.route('/logout')
def logout():
    """
    Encerra a sessão do usuário e redireciona para a página de login.
    """
    session.clear()
    flash('Você saiu do sistema. Até logo!', 'info')
    return redirect(url_for('login'))


# ============================================================
# ROTAS PROTEGIDAS — USUÁRIOS (CRUD completo)
# ============================================================

@app.route('/usuarios/listar')
def listar_usuarios():
    """Lista todos os usuários cadastrados no sistema."""
    return render_template('usuarios/listar_usuarios.html', usuarios=usuarios)


@app.route('/usuarios/inserir', methods=['GET', 'POST'])
def inserir_usuario():
    """Formulário para inserir um novo usuário com foto opcional."""
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        perfil = request.form.get('perfil')
        status = request.form.get('status')

        if not nome or not email or not perfil or not status:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('inserir_usuario'))

        # Processar foto
        foto_nome = ''
        if 'foto' in request.files:
            foto_nome = salvar_foto(request.files['foto'], f'usuario') or ''

        novo_id = max((u['id'] for u in usuarios), default=0) + 1
        usuarios.append({
            'id': novo_id,
            'nome': nome,
            'email': email,
            'perfil': perfil,
            'status': status,
            'foto': foto_nome
        })

        flash('Usuário cadastrado com sucesso!', 'success')
        return redirect(url_for('listar_usuarios'))

    return render_template('usuarios/inserir_usuario.html')


@app.route('/usuarios/editar/<int:id>', methods=['GET', 'POST'])
def editar_usuario(id):
    """Formulário para editar um usuário existente."""
    usuario = next((u for u in usuarios if u['id'] == id), None)
    if not usuario:
        flash('Usuário não encontrado.', 'danger')
        return redirect(url_for('listar_usuarios'))

    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        perfil = request.form.get('perfil')
        status = request.form.get('status')

        if not nome or not email or not perfil or not status:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('editar_usuario', id=id))

        # Processar foto (se enviada)
        if 'foto' in request.files and request.files['foto'].filename:
            foto_nome = salvar_foto(request.files['foto'], f'usuario')
            if foto_nome:
                usuario['foto'] = foto_nome

        usuario['nome'] = nome
        usuario['email'] = email
        usuario['perfil'] = perfil
        usuario['status'] = status

        flash('Usuário atualizado com sucesso!', 'success')
        return redirect(url_for('listar_usuarios'))

    return render_template('usuarios/editar_usuario.html', usuario=usuario)


@app.route('/usuarios/excluir/<int:id>')
def excluir_usuario(id):
    """Exclui um usuário pelo ID."""
    global usuarios
    usuario = next((u for u in usuarios if u['id'] == id), None)
    if usuario:
        usuarios = [u for u in usuarios if u['id'] != id]
        flash(f'Usuário "{usuario["nome"]}" excluído com sucesso!', 'success')
    else:
        flash('Usuário não encontrado.', 'danger')
    return redirect(url_for('listar_usuarios'))


# ============================================================
# ROTAS PROTEGIDAS — ANIMAIS (CRUD completo)
# ============================================================

@app.route('/animais/listar')
def listar_animais():
    """Lista todos os animais cadastrados no sistema."""
    return render_template('animais/listar_animais.html', animais=animais)


@app.route('/animais/inserir', methods=['GET', 'POST'])
def inserir_animal():
    """Formulário para inserir um novo animal com foto opcional."""
    if request.method == 'POST':
        nome = request.form.get('nome')
        especie = request.form.get('especie')
        raca = request.form.get('raca')
        idade = request.form.get('idade')
        dono = request.form.get('dono')

        if not nome or not especie or not raca or not idade or not dono:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('inserir_animal'))

        # Processar foto
        foto_nome = ''
        if 'foto' in request.files:
            foto_nome = salvar_foto(request.files['foto'], f'animal') or ''

        novo_id = max((a['id'] for a in animais), default=0) + 1
        animais.append({
            'id': novo_id,
            'nome': nome,
            'especie': especie,
            'raca': raca,
            'idade': idade,
            'dono': dono,
            'foto': foto_nome
        })

        flash('Animal cadastrado com sucesso!', 'success')
        return redirect(url_for('listar_animais'))

    return render_template('animais/inserir_animais.html')


@app.route('/animais/editar/<int:id>', methods=['GET', 'POST'])
def editar_animal(id):
    """Formulário para editar um animal existente."""
    animal = next((a for a in animais if a['id'] == id), None)
    if not animal:
        flash('Animal não encontrado.', 'danger')
        return redirect(url_for('listar_animais'))

    if request.method == 'POST':
        nome = request.form.get('nome')
        especie = request.form.get('especie')
        raca = request.form.get('raca')
        idade = request.form.get('idade')
        dono = request.form.get('dono')

        if not nome or not especie or not raca or not idade or not dono:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('editar_animal', id=id))

        if 'foto' in request.files and request.files['foto'].filename:
            foto_nome = salvar_foto(request.files['foto'], f'animal')
            if foto_nome:
                animal['foto'] = foto_nome

        animal['nome'] = nome
        animal['especie'] = especie
        animal['raca'] = raca
        animal['idade'] = idade
        animal['dono'] = dono

        flash('Animal atualizado com sucesso!', 'success')
        return redirect(url_for('listar_animais'))

    return render_template('animais/editar_animais.html', animal=animal)


@app.route('/animais/excluir/<int:id>')
def excluir_animal(id):
    """Exclui um animal pelo ID."""
    global animais
    animal = next((a for a in animais if a['id'] == id), None)
    if animal:
        animais = [a for a in animais if a['id'] != id]
        flash(f'Animal "{animal["nome"]}" excluído com sucesso!', 'success')
    else:
        flash('Animal não encontrado.', 'danger')
    return redirect(url_for('listar_animais'))


# ============================================================
# ROTAS PROTEGIDAS — SERVIÇOS (CRUD completo)
# ============================================================

@app.route('/servicos/listar')
def listar_servicos():
    """Lista todos os serviços oferecidos pelo pet shop."""
    return render_template('servicos/listar_servicos.html', servicos=servicos)


@app.route('/servicos/inserir', methods=['GET', 'POST'])
def inserir_servico():
    """Formulário para inserir um novo serviço."""
    if request.method == 'POST':
        nome = request.form.get('nome')
        categoria = request.form.get('categoria')
        preco = request.form.get('preco')
        duracao = request.form.get('duracao')
        descricao = request.form.get('descricao')

        if not nome or not categoria or not preco or not duracao:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('inserir_servico'))

        novo_id = max((s['id'] for s in servicos), default=0) + 1
        servicos.append({
            'id': novo_id,
            'nome': nome,
            'categoria': categoria,
            'preco': preco,
            'duracao': duracao,
            'descricao': descricao if descricao else ''
        })

        flash('Serviço cadastrado com sucesso!', 'success')
        return redirect(url_for('listar_servicos'))

    return render_template('servicos/inserir_servicos.html')


@app.route('/servicos/editar/<int:id>', methods=['GET', 'POST'])
def editar_servico(id):
    """Formulário para editar um serviço existente."""
    servico = next((s for s in servicos if s['id'] == id), None)
    if not servico:
        flash('Serviço não encontrado.', 'danger')
        return redirect(url_for('listar_servicos'))

    if request.method == 'POST':
        nome = request.form.get('nome')
        categoria = request.form.get('categoria')
        preco = request.form.get('preco')
        duracao = request.form.get('duracao')
        descricao = request.form.get('descricao')

        if not nome or not categoria or not preco or not duracao:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('editar_servico', id=id))

        servico['nome'] = nome
        servico['categoria'] = categoria
        servico['preco'] = preco
        servico['duracao'] = duracao
        servico['descricao'] = descricao if descricao else ''

        flash('Serviço atualizado com sucesso!', 'success')
        return redirect(url_for('listar_servicos'))

    return render_template('servicos/editar_servicos.html', servico=servico)


@app.route('/servicos/excluir/<int:id>')
def excluir_servico(id):
    """Exclui um serviço pelo ID."""
    global servicos
    servico = next((s for s in servicos if s['id'] == id), None)
    if servico:
        servicos = [s for s in servicos if s['id'] != id]
        flash(f'Serviço "{servico["nome"]}" excluído com sucesso!', 'success')
    else:
        flash('Serviço não encontrado.', 'danger')
    return redirect(url_for('listar_servicos'))


# ============================================================
# ROTA — PÁGINA DA EQUIPE
# ============================================================

@app.route('/equipe')
def equipe():
    """
    Página sobre a equipe de desenvolvimento.
    Exibe foto, nome, e-mail e mini bio de cada integrante.
    Tem layout próprio (não herda de base.html).
    """
    return render_template('sobre_equipe.html')


# ============================================================
# Inicialização do servidor
# ============================================================
if __name__ == '__main__':
    # Executa o servidor em modo debug na porta 5000
    app.run(debug=True, port=5000)
