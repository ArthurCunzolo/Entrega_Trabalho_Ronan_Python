# ============================================================

# app.py — Arquivo principal do sistema PetShop Fatec

# Desenvolvido por: Arthur Silva Cunzolo

# Disciplina: Programação para Internet (ILP951)

# Tema: Sistema de Gestão de Pet Shop

# ============================================================

# Este arquivo contém todas as rotas do sistema Flask,

# incluindo páginas públicas (login, cadastro, home) e

# páginas protegidas (CRUD de usuários, animais e serviços).

# Os dados são simulados com listas Python (sem banco de dados).

# ============================================================

# Importação de bibliotecas padrão do Python

import os # Biblioteca para interagir com o sistema operacional (caminhos de arquivos, leitura de pastas)
import json # Biblioteca para manipulação (leitura/escrita) de arquivos no formato JSON

# Importação de módulos essenciais do framework Flask para criar a aplicação web:

# Flask: classe principal que inicializa a aplicação web.

# render_template: renderiza (gera) arquivos HTML para enviar ao navegador do usuário.

# request: contém todos os dados enviados pelo cliente ao servidor (ex: dados de um formulário).

# redirect: redireciona o usuário para outra URL/página.

# url_for: constrói URLs dinamicamente para funções especificadas.

# flash: usado para exibir mensagens flutuantes temporárias para o usuário (ex: "Sucesso!", "Erro!").

# session: armazena informações críticas do usuário logado (permanece ativa durante a navegação).

from flask import Flask, render_template, request, redirect, url_for, flash, session

# Importação útil para limpar e validar nomes de arquivos por questões de segurança (usado no upload de fotos).

from werkzeug.utils import secure_filename

# Criação e inicialização da aplicação Flask.

# O "**name**" é uma variável do Python que indica à aplicação onde procurar os seus recursos (como assets estáticos e templates CSS/HTML).

app = Flask(**name**)

# Chave secreta criptografada (Secret Key) vital para a segurança do sistema.

# Ela é obrigatória para habilitar o uso de 'session' e 'flash messages', mantendo a troca de informações protegida contra violações.

app.secret_key = 'petshop-manager-chave-secreta-t1-2026'

# ============================================================

# CONFIGURAÇÃO DE UPLOADS DE ARQUIVOS

# ============================================================

# Define o caminho completo onde arquivos enviados no sistema serão salvos fisicamente (a pasta 'static/uploads').

UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')

# Conjunto (Set) contendo apenas os formatos (extensões) de arquivos de imagem que o negócio aceita por segurança.

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Registra a pasta de upload nas configurações de ambiente da nossa aplicação Flask.

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Define um limite de segurança rígido para o tamanho máximo de arquivo a ser recebido pelo servidor.

# (5 _ 1024 _ 1024) resulta em exatos 5 Megabytes (MB). Isso impede malwares ou ataques que enviam arquivos imensos.

app.config['MAX_CONTENT_LENGTH'] = 5 _ 1024 _ 1024 # 5MB máx

# Garante a criação da pasta de uploads no diretório do projeto caso ela ainda não exista.

# "exist_ok=True" significa que o sistema ignorará o comando silenciosamente se a pasta já tiver sido criada.

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ============================================================

# PERSISTÊNCIA DE DADOS EM ARQUIVO JSON

# Os dados são salvos em dados.json para não serem perdidos

# quando o servidor reiniciar (modo debug)

# ============================================================

# Define o caminho para o arquivo "dados.json" que agirá como banco de dados simulado.

DADOS_FILE = os.path.join(app.root_path, 'dados.json')

def carregar_dados():
"""
Função: carregar_dados
Objetivo: Tentar ler o arquivo JSON local se ele existir e retornar seu conteúdo transformado em formato Python.
Retorno: Dicionário com dados populados (se lido) ou None (se o arquivo não existir ou não tiver dados).
""" # Verifica primeiro se o arquivo de armazenamento base "dados.json" existe.
if os.path.exists(DADOS_FILE): # Abre o arquivo JSON em modo leitura ('r') utilizando padrão universal de acentuação ('utf-8').
with open(DADOS_FILE, 'r', encoding='utf-8') as f: # Converte o conteúdo textual JSON diretamente em variáveis (dicionários e listas) Python.
return json.load(f) # Se nem mesmo o arquivo existe, o carregamento fracassa silenciosamente.
return None

def salvar_dados():
"""
Função: salvar_dados
Objetivo: Capturar as informações das variáveis globais em memória (usuários, animais, serviços)
e regravá-las integralmente no "dados.json".
""" # Une as 3 listas base do sistema em um unificado "Grande Dicionário"
dados = {
'usuarios': usuarios,
'animais': animais,
'servicos': servicos
} # Abre (ou até mesmo cria se necessário) em modo de reescrita ('w') com acentuação devida o arquivo "dados.json".
with open(DADOS_FILE, 'w', encoding='utf-8') as f: # Pega a estrutura interna montada acima e serializa para o bloco de texto JSON no disco rígido. # ensure_ascii=False assegura que caracteres latinos (como "ç" ou "ã") apareçam corretamente no documento. # indent=2 formata o arquivo com pulos de linha e recuos para manter o documento agradável de ler visualmente.
json.dump(dados, f, ensure_ascii=False, indent=2)

def arquivo_permitido(filename):
"""
Função: arquivo_permitido
Parâmetros: - filename (str): Nome do arquivo que o usuário tentou realizar upload.
Objetivo: Validar se o arquivo possui um nome seguro e extensão correspondente ao que permitimos.
Regra de negócio: Apenas imagens na lista ALLOWED_EXTENSIONS passarão no teste. Bloqueia tentativas de .exe, .php, etc.
Retorno: Retorna Verdadeiro se compatível com nossas extensões. Retorna Falso caso contrário.
""" # Realiza duas etapas de validação obrigatórias: # 1. Há a presença de um caracter de divisão de extensão de sistema '.' inserido no nome? # 2. Particionando o nome de trás-para-frente na direita garantimos que o final após o '.'. # Em seguida colocamos em caixa-baixa isolando a extensão (.lower()) para evitar problemas com (ex: .PNG vs .png), e vemos se figura no nosso catálogo reservado.
return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def salvar*foto(arquivo, prefixo):
"""
Função: salvar_foto
Parâmetros: - arquivo: O objeto do arquivo proveniente de um "request.files" enviado via formulário frontend HTML. - prefixo (str): Texto utilizado para nominar arquivos evitando com que se cruzem. Ex: "usuario*", "animal\_".
Objetivo: Validar, renomear de forma segura, e armazenar a imagem na pasta de uploads oficial criada.
Retorno: O nome final gravado da imagem (como string) ou None (em caso de bloqueio ou erro).
""" # Só damos sequência se os dados chegaram em ordem, e o sistema julgar o tipo do documento confiável.
if arquivo and arquivo.filename and arquivo_permitido(arquivo.filename): # Apanha a terminação da extensão real do documento enviado.
extensao = arquivo.filename.rsplit('.', 1)[1].lower()

        # Constrói o nome seguro (secure_filename trata os espaços e pontuações do navegador).
        # Resultado ex. para upload de "Cão ViraLata.jpg" torna-se => "animal_Cao_ViraLata.jpg"
        nome_arquivo = f"{prefixo}_{secure_filename(arquivo.filename)}"

        # Junta a pastinha raiz estática definida acima + Arquivo para ter a rota completa baseada no S.O do servidor.
        caminho = os.path.join(app.config['UPLOAD_FOLDER'], nome_arquivo)

        # Realiza fisicamente o salvamento salvando de forma concreta imagem de quem enviou.
        arquivo.save(caminho)

        # Devolve apenas o texto em String para atrelarmos no nosso BD Simulado.
        return nome_arquivo

    # Se não houver arquivo real entregue, retorna None.
    return None

# ============================================================

# DADOS — Carregados do arquivo JSON ou inicializados com padrão

# ============================================================

# Lista de usuários simulando o Banco de dados estrutural.

# Regra Crítica: Cada usuário possui um campo 'senha' e 'email' de extrema importância para uso na autenticação.

usuarios = [
{'id': 1, 'nome': 'Arthur Silva Cunzolo', 'email': 'arthurcunzolo13@gmail.com', 'senha': 'Zaq12wsx@!', 'perfil': 'Administrador', 'status': 'Ativo', 'foto': ''},
]

# Lista contendo os animais base persistentes para testes funcionais em CRUD.

animais = [
{'id': 1, 'nome': 'Rex', 'especie': 'Cachorro', 'raca': 'Labrador', 'idade': '3 anos', 'dono': 'Carlos Henrique', 'foto': ''},
{'id': 2, 'nome': 'Mimi', 'especie': 'Gato', 'raca': 'Siamês', 'idade': '2 anos', 'dono': 'Fernanda Souza', 'foto': ''},
{'id': 3, 'nome': 'Thor', 'especie': 'Cachorro', 'raca': 'Pastor Alemão', 'idade': '5 anos', 'dono': 'Roberto Alves', 'foto': ''},
{'id': 4, 'nome': 'Luna', 'especie': 'Gato', 'raca': 'Persa', 'idade': '1 ano', 'dono': 'Juliana Martins', 'foto': ''},
{'id': 5, 'nome': 'Bob', 'especie': 'Cachorro', 'raca': 'Bulldog', 'idade': '4 anos', 'dono': 'Marcelo Dias', 'foto': ''},
{'id': 6, 'nome': 'Pipoca', 'especie': 'Hamster', 'raca': 'Sírio', 'idade': '6 meses', 'dono': 'Beatriz Rocha', 'foto': ''},
]

# Lista representando os serviços e produtos para listagens interativas no software.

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

# Rotas definem quais caminhos digitados no navegador vão exibir cada parte do software.

# ============================================================

# Decorator "@app.route" atachado dizendo que a URL raiz '/' (Página mãe) ativará a função a seguir.

@app.route('/')
def index():
"""
Função (Rota): index ('/')
Objetivo: Renderizar e apresentar a landing page (página inicial) do Pet Shop, oferecendo vitrines e detalhes.
Retorno: Um documento visual convertido (Renderizado) pelo Flask sendo o correspondente ao arquivo index.html
Observação: Essa rota não impõe nenhum tipo de requisição a sessão e login. É visível para o público em geral da Web.
"""
return render_template('index.html')

# Decorator declarando a rota em '/login' e aceitando duas formas de conversa web com navegador (GET: Puxar e POST: Enviar)

@app.route('/login', methods=['GET', 'POST'])
def login():
"""
Função (Rota): login
Objetivo: Coletar e validar integridade de dados do usuário tentando entrar ao sistema (autenticação).
Fluxo de Trabalho: - GET: Exibe visualmente apenas o formulário sem ações (navegador está solicitando a leitura visual da tela). - POST: Capturar inserções do formulário HTML, cruzar dados com as listas, validar falhas e liberar entrada.
Regras de Negócio: E-mail obrigatório, senhas deverão casar exatamente com DB e usuários 'Inativo' não podem logar.
Retorno: Redireciona para listar usuários ao ter sucesso ou renderiza novamente a tela de Login propagando erros de rejeição.
"""
if request.method == 'POST': # Captura os dados digitados e enviados ocultamente (POST) pelos inputs (names="email"/"senha") inseridos do HTML
email = request.form.get('email')
senha = request.form.get('senha')

        # Validação obrigatória da interface de usuário que tentou submeter algo em branco (Tratamento)
        if not email or not senha:
            # Exibe instantaneamente aviso de risco (danger) na tela.
            flash('Por favor, preencha todos os campos.', 'danger')
            return redirect(url_for('login'))

        # Procura nos usuários (nosso DB fictício) o primeiro (next) que for equivalente aquele e-mail digitado agindo como query.
        # Caso nenhum se aliste nos pré-requisitos, atratá a variável como None (Inexistente).
        usuario = next((u for u in usuarios if u['email'] == email), None)

        # Regra do Negócio: Recusa o acesso avisando inconsistência caso não seja achado cadastro pra conta
        if not usuario:
            flash('E-mail não cadastrado. Verifique ou crie uma conta.', 'danger')
            return redirect(url_for('login'))

        # Regra do Negócio: O usuário com aquele Email existe, contudo, a sua senha está em desacordo com seu registro no cadastro.
        if usuario.get('senha') != senha:
            flash('Senha incorreta. Tente novamente.', 'danger')
            return redirect(url_for('login'))

        # Regra do Negócio: Analiza na raiz dos dados da matriz do Administrador bloqueando o entra e sai no sistema de perfis banidos.
        if usuario.get('status') == 'Inativo':
            flash('Sua conta está inativa. Entre em contato com o administrador.', 'warning')
            return redirect(url_for('login'))

        # Sucesso no Login — O usuário vence e ganha cookies/sessão que o farão lembrado através do navegador sem logins re-trabalhosos.
        session['logado'] = True
        session['usuario_email'] = email
        session['usuario_nome'] = usuario['nome']
        flash(f'Bem-vindo(a), {usuario["nome"]}! Login realizado com sucesso.', 'success')

        # Leva finalmente para o Dashboard Administrativo do Site (Mapeando a próxima Rota chamada listar_usuarios).
        return redirect(url_for('listar_usuarios'))

    # Caso seja apenas uma entrada via navegador URL(GET), só constrói a tela.
    return render_template('login.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
"""
Função (Rota): cadastro
Objetivo: Recepcionar e validar solicitação de entrada/cadastro de novos clientes, armazenando à memória simulada de "usuarios"
Fluxo de Negócio: - Validar se os envios de "Cadastro de Nome, E-mail e duplas de senhas de confirmação" existem. - Garantir que não existem outros CPFS/Emails operantes sobre àqueles parâmetros para preservar chaves primárias e integridade do BD
Retorno: Sucesso devolve à página "/login" e em caso de falha reseta devolvendo o alerta flash
"""
if request.method == 'POST': # Requer e atrai toda a carga bruta das tags de "input" HTML.
nome = request.form.get('nome')
email = request.form.get('email')
senha = request.form.get('senha')
confirmar_senha = request.form.get('confirmar_senha')

        # Proteções/Validadores base para não lidar com entradas defeituosas em banco.
        if not nome or not email or not senha or not confirmar_senha:
            flash('Por favor, preencha todos os campos.', 'danger')
            return redirect(url_for('cadastro'))

        # Validação cruzada: Regra de consistência atestando erros de digitações comuns por usuários (Typos).
        if senha != confirmar_senha:
            flash('As senhas não coincidem. Tente novamente.', 'danger')
            return redirect(url_for('cadastro'))

        # Busca complexa iterando as listas tentando flagrar no sistema uma "Primary Key ou E-mail Único" que colida com o enviado
        email_existente = next((u for u in usuarios if u['email'] == email), None)
        if email_existente:
             flash('Este e-mail já está cadastrado. Faça login ou use outro e-mail.', 'danger')
             return redirect(url_for('cadastro'))

        # Chegando até aqui, as regras venceram livre de falhas, criando o cômputo da "Chave Primária Id Auto-Increment".
        # Varre ID a ID os usuários, descobrindo o usuário máximo, para somar e alocar ao novato (evita falhas/sobrescrições).
        novo_id = max((u['id'] for u in usuarios), default=0) + 1

        # Adiciona na lista 'usuarios' o objeto moldado e padronizados gerado pelo front.
        usuarios.append({
            'id': novo_id,
            'nome': nome,
            'email': email,
            'senha': senha, # Acesso persistido
            'perfil': 'Usuário', # Perfil genérico, desprovido de privilégios como Admin no ato inicial
            'status': 'Ativo',  # Permitindo entrada iminente
            'foto': ''
        })

        flash('Cadastro realizado com sucesso! Faça login para continuar.', 'success')
        return redirect(url_for('login'))

    # GET comum
    return render_template('cadastro.html')

@app.route('/logout')
def logout():
"""
Função (Rota): logout
Objetivo: Finalizar qualquer persistência de cookies ligada aquele ambiente do navegador com a respectiva sessão para propósitos logísticos e de segurança.
""" # Extermina os armazenamentos salvados da sessão (limpeza do usuário).
session.clear()
flash('Você saiu do sistema. Até logo!', 'info')
return redirect(url_for('login'))

# ============================================================

# ROTAS PROTEGIDAS — USUÁRIOS (CRUD completo: Create, Read, Update, Delete)

# ============================================================

@app.route('/usuarios/listar')
def listar_usuarios():
"""
Função: listar_usuarios
Objetivo: Página inicial do "Painel Administrativo" (Dashboard).
Retorno: Monta a tela HTML unida da tabela matriz que exibe a variável global "usuarios".
""" # Envia a variável "usuarios" do Python diretamente para que o Jinja/HTML itere em blocos e exiba no esqueleto do formulário
return render_template('usuarios/listar_usuarios.html', usuarios=usuarios)

@app.route('/usuarios/inserir', methods=['GET', 'POST'])
def inserir_usuario():
"""
Função: inserir_usuario (CRUD - Create)
Objetivo: Área de privilégios para inserção e catalogação administrativa injetando no Banco de Dados
Variável Importante: "request.files['foto']" é tratada separadamente como recurso imaterial em relação ao pacote POST
"""
if request.method == 'POST': # Extrato de dados oriundos da Inserção
nome = request.form.get('nome')
email = request.form.get('email')
perfil = request.form.get('perfil')
status = request.form.get('status')

        # Bloqueio de submissão sem os dados textuais adequados requeridos
        if not nome or not email or not perfil or not status:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('inserir_usuario'))

        # Fluxo de Fotos e Upload (Passo Complexo)
        foto_nome = ''
        # Checa e intercepta "se a requisição enviada teve fotos incorporadas nativamente"
        if 'foto' in request.files:
             # Dispara função que nomeia e aloca a foto para uma pasta e ganha seu nome seguro local (ex: 'usuario_pessoa.png')
            foto_nome = salvar_foto(request.files['foto'], f'usuario') or ''

        # Auto-incremento sequencial do banco
        novo_id = max((u['id'] for u in usuarios), default=0) + 1

        # Operação Crucial de Criação adicionando Dicionário com Foto incorporada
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

# Rota com um parâmetro Dinâmico: A URL apanhará o '<int:id>' em relação ao cliente ex. "/usuarios/editar/5"

@app.route('/usuarios/editar/<int:id>', methods=['GET', 'POST'])
def editar_usuario(id):
"""
Função: editar_usuario (CRUD - Update)
Parâmetro: `id` numérico coletado através da URL.
Objetivo: Identifica o elemento e sobreposiciona suas propriedades.
""" # Ponto de parada essencial — Tenta rastrear no nosso dicionário alguém compatível com este id "dinamicamente capturado"
usuario = next((u for u in usuarios if u['id'] == id), None)

    # Prevenindo erro do tipo 'Acessar URL de conta inexistente' devolvendo-o ao local amparado.
    if not usuario:
        flash('Usuário não encontrado.', 'danger')
        return redirect(url_for('listar_usuarios'))

    if request.method == 'POST':
        # Coleta das revisões recém emitidas no Update do cliente
        nome = request.form.get('nome')
        email = request.form.get('email')
        perfil = request.form.get('perfil')
        status = request.form.get('status')

        if not nome or not email or not perfil or not status:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('editar_usuario', id=id))

        # Fluxo Específico: Decisão sobre Upload em edição!
        # Diferente de cadastro, usuário pode ou não atualizar sua imagem original.
        if 'foto' in request.files and request.files['foto'].filename:
            # Sobrescreve gravando a foto nova
            foto_nome = salvar_foto(request.files['foto'], f'usuario')
            if foto_nome:
                # Modificamos atrelando e alocando a variante somente em caso de total êxito!
                usuario['foto'] = foto_nome

        # Editando no escopo dinâmico
        # A própria referência apontada em "usuario" vai modificar e mutar seus dados globais para essas substitutas.
        usuario['nome'] = nome
        usuario['email'] = email
        usuario['perfil'] = perfil
        usuario['status'] = status

        flash('Usuário atualizado com sucesso!', 'success')
        return redirect(url_for('listar_usuarios'))

    # Caso chame-se a formatação e visualização da edição "usuario=usuario", empacotamos os contidos para que o arquivo html mostre autocompletos nos Inputs de visão
    return render_template('usuarios/editar_usuario.html', usuario=usuario)

@app.route('/usuarios/excluir/<int:id>')
def excluir_usuario(id):
"""
Função: excluir_usuario (CRUD - Delete)
Parâmetro: id
Objetivo: Encontrar uma matriz com mesmo ID perpassado em parâmetro, cortá-lo fora da tabela lista principal e varrê-lo.
""" # Chama o grupo global "usuarios" fora de escopo para manipulação da lista na memória da aplicação
global usuarios

    # Avalia se a variável não trata-se de um bug inexistente antes de tentar manipular e arrancar algo aleatório.
    usuario = next((u for u in usuarios if u['id'] == id), None)

    # Se esse dicionário realmente estiver preenchido e mapeado
    if usuario:
        # Compreensão de Listas: Ele vai preencher a global original apenas com usuários que FOREM DIFERENTES DO ID APRESENTADO, esvaziando virtualmente a vida dos expurgados.
        usuarios = [u for u in usuarios if u['id'] != id]
        flash(f'Usuário "{usuario["nome"]}" excluído com sucesso!', 'success')
    else:
        # Erro de rastreio de conta para varredura
        flash('Usuário não encontrado.', 'danger')

    return redirect(url_for('listar_usuarios'))

# ============================================================

# ROTAS PROTEGIDAS — ANIMAIS (CRUD completo)

# ============================================================

# Regras gerais similares à estrutura tratada acima envolvendo os usuários.

@app.route('/animais/listar')
def listar_animais():
"""
Função: listar_animais (CRUD - Read)
Objetivo: Listar no Dashboard o inventário integral de animais e raças que a empresa abarda.
"""
return render_template('animais/listar_animais.html', animais=animais)

@app.route('/animais/inserir', methods=['GET', 'POST'])
def inserir_animal():
"""
Função: inserir_animal (CRUD - Create/Animais)
Objetivo: Cria via inserção um cadastro estritamente veterinário de mascotes.
Parâmetros Inseridos Postulantes: Nome, Espécie, Raça, Idade e "Dono"
"""
if request.method == 'POST':
nome = request.form.get('nome')
especie = request.form.get('especie')
raca = request.form.get('raca')
idade = request.form.get('idade')
dono = request.form.get('dono')

        # Proteções/Validadores
        if not nome or not especie or not raca or not idade or not dono:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('inserir_animal'))

        # Processar foto de forma análoga a do Usuário, fixando os recortes pelo prefixo "animal"
        foto_nome = ''
        if 'foto' in request.files:
            foto_nome = salvar_foto(request.files['foto'], f'animal') or ''

        # Sequencial progressivo do Pet shop para chaves integradas
        novo_id = max((a['id'] for a in animais), default=0) + 1

        # Muta a lista original e anexa a estrutura formatada ao fim da lista (append)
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
"""
Função: editar_animal (CRUD - Update)
Objetivo: Formata e exalta os cadastros para sobrescrever falhas de digitações originais ou atualizações visuais das fotos para listagens interativas.
""" # Consulta a ficha local do paciente a partir do identificador da URL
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

        # Modificação de uploads. Note que não é obrigado passar nova foto
        if 'foto' in request.files and request.files['foto'].filename:
            foto_nome = salvar_foto(request.files['foto'], f'animal')
            if foto_nome:
                # Alteração individual na estrutura do JSON local de foto
                animal['foto'] = foto_nome

        # Grava os parâmetros nos inputs diretamente atualizando a matriz referenciada na varíavel animal atrelado ao Dicionário global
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
"""
Função: excluir_animal (CRUD - Delete)
Objetivo: Cortar de forma limpa da listagem da rede as referências de vínculos do paciente por mortes, remanejamentos e bugs.
"""
global animais

    animal = next((a for a in animais if a['id'] == id), None)

    if animal:
        # Compreensão que remaneja em "animaistodos" descartando exclusivamente aquele paciente
        animais = [a for a in animais if a['id'] != id]
        flash(f'Animal "{animal["nome"]}" excluído com sucesso!', 'success')
    else:
        # Trava para rastreio
        flash('Animal não encontrado.', 'danger')

    return redirect(url_for('listar_animais'))

# ============================================================

# ROTAS PROTEGIDAS — SERVIÇOS (CRUD completo sem upload de anexos)

# ============================================================

@app.route('/servicos/listar')
def listar_servicos():
"""
Função: listar_servicos (Read)
Objetivo: Vitrine interna para administração com todos os registros de tabelas de precificações atreladas e vendáveis.
"""
return render_template('servicos/listar_servicos.html', servicos=servicos)

@app.route('/servicos/inserir', methods=['GET', 'POST'])
def inserir_servico():
"""
Função: inserir_servico (Create)
Objetivo: Popular vitrines para novas vendas com categorias interativas sem acréscimo de imagens exigidas.
"""
if request.method == 'POST': # Captura as naturezas técnicas contratuais enviadas
nome = request.form.get('nome')
categoria = request.form.get('categoria')
preco = request.form.get('preco')
duracao = request.form.get('duracao')
descricao = request.form.get('descricao')

        # Restrição: Nota-se que à descrição não foi colocada como de preenchimento obrigatório para a Regra de Negócio.
        if not nome or not categoria or not preco or not duracao:
            flash('Por favor, preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('inserir_servico'))

        # Identificador Sequencial em memória
        novo_id = max((s['id'] for s in servicos), default=0) + 1

        # Insere novo produto
        servicos.append({
            'id': novo_id,
            'nome': nome,
            'categoria': categoria,
            'preco': preco,
            'duracao': duracao,
            # Insere Descrição normal se enviada ou atribui VAZIO implicitamente caso ausente.
            'descricao': descricao if descricao else ''
        })

        flash('Serviço cadastrado com sucesso!', 'success')
        return redirect(url_for('listar_servicos'))

    return render_template('servicos/inserir_servicos.html')

@app.route('/servicos/editar/<int:id>', methods=['GET', 'POST'])
def editar_servico(id):
"""
Função: editar_servico (Update)
Objetivo: Operação comum onde as mercadorias, serviços ou valorações se sofrem reajustes devidos na listinha.
"""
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

        # Modificação local ligada na matriz de serviços. Note a ausência de upload.
        servico['nome'] = nome
        servico['categoria'] = categoria
        servico['preco'] = preco
        servico['duracao'] = duracao
        # Insere a Descrição alterada ou caso apagada preenche espaço vácuo de string
        servico['descricao'] = descricao if descricao else ''

        flash('Serviço atualizado com sucesso!', 'success')
        return redirect(url_for('listar_servicos'))

    # Direcionamento do render pro formulário com Autocompletabilidade pelo template Jinja2
    return render_template('servicos/editar_servicos.html', servico=servico)

@app.route('/servicos/excluir/<int:id>')
def excluir_servico(id):
"""
Função: excluir_servico (Delete)
Objetivo: Lógica residual capaz de limpar da rotina diária as mercadorias de serviços suspensos pelo negócio da "lista" na base relacional do Python  
 """
global servicos

    servico = next((s for s in servicos if s['id'] == id), None)
    if servico:
        # Poda aquele tipo de serviço via compreensão, removendo o alvo selecionado pelas variáveis ex. 'Banho'
        servicos = [s for s in servicos if s['id'] != id]
        flash(f'Serviço "{servico["nome"]}" excluído com sucesso!', 'success')
    else:
        # Falha de escopo
        flash('Serviço não encontrado.', 'danger')

    return redirect(url_for('listar_servicos'))

# ============================================================

# ROTA — PÁGINA FIXA DA EQUIPE E SEU DESENVOLVEDOR (Institucional Estático)

# ============================================================

@app.route('/equipe')
def equipe():
"""
Função (Rota): equipe
Objetivo: Página simples, puramente estática e não ligada à fluxos de DB que servem de portfolio a equipe de desenvolvimento.
Observação: Apresenta Layout próprio sem menus do sistema do negócio integrado e não requer autenticações atreladas.
"""
return render_template('sobre_equipe.html')

# ============================================================

# INICIALIZAÇÃO E RODADA DO SERVIDOR FLASK (Core Startup Process)

# ============================================================

# O Python identifica se esse script ("app.py") que está rodando é o gatilho principal

if **name** == '**main**': # Executa este servidor local na função raiz, definindo o DEBUG Mode para ajudar a achar erros # e define uma porta estática fixa TCP = 5000 acessível através do IP => http://localhost:5000/
app.run(debug=True, port=5000)

```

```
