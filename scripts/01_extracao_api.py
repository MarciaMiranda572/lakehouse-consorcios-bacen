import requests
import pandas as pd
from pathlib import Path

# Configuração da API do Banco Central
codigo_serie = 11

url = (
    f"https://api.bcb.gov.br/dados/serie/"
    f"bcdata.sgs.{codigo_serie}/dados"
)

parametros = {
    "formato": "json",
    "dataInicial": "01/01/2025",
    "dataFinal": "31/12/2025"
}

# Extração dos dados
resposta = requests.get(
    url,
    params=parametros,
    timeout=60
)

resposta.raise_for_status()

dados = resposta.json()
df = pd.DataFrame(dados)

# Armazenamento na camada Bronze
destino = Path("data/bronze")
destino.mkdir(parents=True, exist_ok=True)

arquivo = destino / "selic_2025.json"

arquivo.write_text(
    resposta.text,
    encoding="utf-8"
)

print("Extracao realizada com sucesso!")
print(f"Total de registros: {len(df)}")
print(f"Arquivo salvo: {arquivo}")

print(df.head())