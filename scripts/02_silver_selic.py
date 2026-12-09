import pandas as pd
from pathlib import Path

# Leitura da camada Bronze
origem = Path("data/bronze/selic_2025.json")

df = pd.read_json(origem, convert_dates=False)

# Tratamento dos dados
df["data"] = pd.to_datetime(
    df["data"],
    format="%d/%m/%Y"
)

df["valor"] = pd.to_numeric(df["valor"])

# Padronizacao das colunas
df = df.rename(columns={
    "valor": "taxa_selic_diaria"
})

# Validacao da qualidade
if df.isnull().any().any():
    raise ValueError("Existem registros nulos!")

# Remocao de duplicidades
df = df.drop_duplicates()

# Ordenacao cronologica
df = df.sort_values("data")

# Enriquecimento dos dados
df["ano"] = df["data"].dt.year
df["mes"] = df["data"].dt.month
df["fonte"] = "BACEN"
df["codigo_serie"] = 11

# Armazenamento Silver
destino = Path("data/silver")
destino.mkdir(parents=True, exist_ok=True)

arquivo = destino / "selic_2025.parquet"

df.to_parquet(arquivo, index=False)

print("Camada Silver criada com sucesso!")
print(f"Total de registros: {len(df)}")
print(f"Arquivo salvo: {arquivo}")

print(df.head())
print(df.dtypes)