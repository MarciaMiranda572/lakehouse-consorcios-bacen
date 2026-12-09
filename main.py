
import subprocess
import sys
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

etapas = [
    "01_extracao_api.py",
    "02_silver_selic.py",
    "03_gold_selic.py",
    "04_relatorio_excel.py"
]

inicio = datetime.now()

print("=" * 60)
print("PIPELINE LAKEHOUSE CONSORCIOS BACEN")
print(f"Inicio: {inicio}")
print("=" * 60)

for etapa in etapas:

    print(f"\nExecutando: {etapa}")

    try:
        subprocess.run(
            [
                sys.executable,
                str(BASE_DIR / "scripts" / etapa)
            ],
            cwd=BASE_DIR,
            check=True
        )

        print(f"SUCESSO: {etapa}")

    except subprocess.CalledProcessError:
        print(f"ERRO NA ETAPA: {etapa}")
        sys.exit(1)

fim = datetime.now()

print("\n" + "=" * 60)
print("PIPELINE FINALIZADO COM SUCESSO!")
print(f"Inicio: {inicio}")
print(f"Fim: {fim}")
print(f"Tempo total: {fim - inicio}")
print("=" * 60)