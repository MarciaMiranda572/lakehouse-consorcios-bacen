import pandas as pd
from pathlib import Path

# Leitura da camada Silver
df = pd.read_parquet(
    "data/silver/selic_2025.parquet"
)

# Validacao dos registros
assert len(df) == 252, "Quantidade divergente"
assert df["data"].is_unique, "Datas duplicadas"

# Consolidacao mensal
gold = df.groupby(
    ["ano", "mes"]
).agg(
    dias_uteis=("data", "count"),
    selic_media_diaria=("taxa_selic_diaria", "mean"),
    selic_minima_diaria=("taxa_selic_diaria", "min"),
    selic_maxima_diaria=("taxa_selic_diaria", "max"),
    selic_acumulada_mensal=(
        "taxa_selic_diaria",
        lambda x: ((1 + x / 100).prod() - 1) * 100
    )
).reset_index()

gold["fonte"] = "BACEN"

# Criacao da camada Gold
destino = Path("data/gold")
destino.mkdir(parents=True, exist_ok=True)

arquivo = destino / "selic_mensal_2025.parquet"

gold.to_parquet(arquivo, index=False)

print("Camada Gold criada com sucesso!")
print(f"Total de meses: {len(gold)}")
print(f"Arquivo salvo: {arquivo}")
print(gold.to_string(index=False))