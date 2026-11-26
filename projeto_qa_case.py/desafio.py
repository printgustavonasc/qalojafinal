import pandas as pd


dados = {
    "nomes": ["davi", "marcela", "gustavo", "rafael", "leonardo", "brayan", "edilson"],
    "idade": [19, 40, 18, 20, 24, 26, 25],
    "cidades": [
        "ilhabela",
        "ilhabela",
        "ilhabela",
        "são sebastião",
        "são sebastião",
        "ubatuba",
        "maresias",
    ],
}

df = pd.DataFrame(dados)

resumo_por_cidade = (
    df.groupby("cidades", as_index=False)["idade"]
    .agg(["count", "mean", "min", "max"])
    .rename(columns={
        "count": "quantidade",
        "mean": "idade_media",
        "min": "idade_minima",
        "max": "idade_maxima",
    })
)

print(df)
print("\nResumo por cidade:")
print(resumo_por_cidade)
 
