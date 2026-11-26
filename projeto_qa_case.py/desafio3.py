import csv
from faker import Faker

# Inicializa o Faker em português do Brasil
fake = Faker('pt_BR')

# Define as colunas (chaves dos dicionários)
colunas = ['nome', 'email', 'cpf', 'cidade', 'data_nascimento']

# Cria uma lista de dicionários com dados fictícios
dados = []
for _ in range(10):
    usuario = {
        'nome': fake.name(),
        'email': fake.email(),
        'cpf': fake.cpf(),
        'cidade': fake.city(),
        'data_nascimento': fake.date_of_birth(minimum_age=18, maximum_age=40).strftime('%d/%m/%Y')
    }
    dados.append(usuario)

# Escreve os dicionários no arquivo CSV
nome_arquivo = 'usuarios.csv'

with open(nome_arquivo, mode='w', newline='', encoding='utf-8') as arquivo_csv: #type: ignore 
    # O DictWriter mapeia as chaves do dicionário para as colunas do CSV
    escritor = csv.DictWriter(arquivo_csv, fieldnames=colunas, delimiter=';')
    
    # Escreve a primeira linha (cabeçalho)
    escritor.writeheader()
    
    # Escreve todas as linhas de dados de uma vez
    escritor.writerows(dados)

print(f"Arquivo '{nome_arquivo}' gerado com sucesso!") #type: ignore 
