from datetime import datetime
import pandas as pd
from pathlib import Path
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import LineChart, Reference

# Leitura das camadas Silver e Gold
silver = pd.read_parquet(
    "data/silver/selic_2025.parquet"
)

gold = pd.read_parquet(
    "data/gold/selic_mensal_2025.parquet"
)

# Validacao
assert len(gold) == 12, "Meses incompletos"
assert gold["dias_uteis"].sum() == len(silver)

# Pasta de relatorios
destino = Path("data/relatorios")
destino.mkdir(parents=True, exist_ok=True)

arquivo = destino / f"Relatorio_SELIC_2025_{datetime.now():%Y%m%d_%H%M%S}.xlsx"

# Criacao do Excel
with pd.ExcelWriter(
    arquivo, engine="openpyxl"
) as writer:

    silver.to_excel(
        writer,
        sheet_name="Dados Diarios",
        index=False
    )

    gold.to_excel(
        writer,
        sheet_name="Indicadores Mensais",
        index=False
    )

    for ws in writer.book.worksheets:

        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        for cell in ws[1]:
            cell.font = Font(
                bold=True, color="FFFFFF"
            )
            cell.fill = PatternFill(
                "solid", fgColor="17365D"
            )
            cell.alignment = Alignment(
                horizontal="center"
            )

        for coluna in ws.columns:
            largura = max(
                len(str(c.value or ""))
                for c in coluna
            )
            ws.column_dimensions[
                coluna[0].column_letter
            ].width = largura + 4

    # Formatacao das taxas mensais
    ws = writer.book["Indicadores Mensais"]

    for linha in ws.iter_rows(
        min_row=2, min_col=4, max_col=7
    ):
        for cell in linha:
            cell.number_format = '0.000000"%"'

    # Grafico da Selic acumulada
    grafico = LineChart()
    grafico.title = "Evolucao Mensal da SELIC - 2025"
    grafico.y_axis.title = "Taxa (%)"
    grafico.x_axis.title = "Mes"

    dados = Reference(
        ws, min_col=7,
        min_row=1, max_row=13
    )

    meses = Reference(
        ws, min_col=2,
        min_row=2, max_row=13
    )

    grafico.add_data(
        dados, titles_from_data=True
    )

    grafico.set_categories(meses)
    grafico.width = 25
    grafico.height = 12

    ws.add_chart(grafico, "A17")

print("Relatorio Excel criado com sucesso!")
print(f"Arquivo salvo: {arquivo}")
