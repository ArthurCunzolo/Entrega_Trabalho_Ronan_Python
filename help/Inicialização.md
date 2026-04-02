Open cmd
cd projeto-t1

# 1. Criar o ambiente virtual

python -m venv venv

# 2. Ativar o ambiente virtual (Windows PowerShell)

.\venv\Scripts\Activate

# 3. Instalar as dependências

pip install -r requirements.txt

# 4. Rodar o servidor Flask

python app.py
