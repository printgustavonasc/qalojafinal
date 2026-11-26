from faker import Faker
import random

fake = Faker ("pt-br")

persona = {
    "nome" : fake.name(),
   
    "idade" : random.randint(18, 40),

    "cidade" : fake.city()
}

print("Dados da Persona:") #type: ignore 
print(f"Nome: {persona['nome']}") # type: ignore
print(f"Idade: {persona['idade']} anos") # type: ignore
print(f"Cidade: {persona['cidade']}") # type: ignore