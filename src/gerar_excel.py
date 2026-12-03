"""
Etapa 4 - Relatório da conciliação em Excel.

Monta uma planilha para quem não usa Python (gerente, financeiro) conseguir
abrir, filtrar e conferir a conciliação do mês.

Abas:
- Resumo      -> indicadores do mês, diferença por operador, por dia da semana
                 e taxa de conciliação, com 2 gráficos
- Vendas      -> todas as vendas do PDV com o status de conciliação
- Pendências  -> vendas de cartão/PIX que não foram confirmadas
- Gaveta      -> esperado x contado de cada turno

Os números da aba Resumo são FÓRMULAS (SOMASES, CONT.SES...) que leem as
outras abas. Se alguém corrigir uma linha nas abas de dados, o resumo
recalcula sozinho.

Saída:  resultados/relatorio_conciliacao.xlsx
Uso:    python src/gerar_excel.py
(rode antes o src/limpeza.py e o src/conciliacao.py)
"""

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

PASTA = Path(__file__).resolve().parent.parent
TRATADOS = PASTA / "dados" / "tratados"
RESULTADOS = PASTA / "resultados"
ARQUIVO = RESULTADOS / "relatorio_conciliacao.xlsx"

DIAS_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
FORMAS = ["Crédito", "Débito", "PIX", "Dinheiro"]

# Formatos e estilos usados em todas as abas
MOEDA = '"R$" #,##0.00;[Red]-"R$" #,##0.00;"-"'
PORCENTAGEM = "0.00%"
FONTE = Font(name="Arial", size=10)
FONTE_NEGRITO = Font(name="Arial", size=10, bold=True)
FONTE_CABECALHO = Font(name="Arial", size=10, bold=True, color="FFFFFF")
FONTE_TITULO = Font(name="Arial", size=14, bold=True, color="1F3864")
FONTE_NOTA = Font(name="Arial", size=9, italic=True, color="595959")
FUNDO_CABECALHO = PatternFill("solid", fgColor="1F3864")
FUNDO_TOTAL = PatternFill("solid", fgColor="D9E1F2")
FUNDO_VERMELHO = PatternFill("solid", fgColor="F8CBAD")
FUNDO_LARANJA = PatternFill("solid", fgColor="FCE4D6")
FUNDO_PARAMETRO = PatternFill("solid", fgColor="FFF2CC")
LINHA_FINA = Side(style="thin", color="BFBFBF")
BORDA = Border(top=LINHA_FINA, bottom=LINHA_FINA, left=LINHA_FINA, right=LINHA_FINA)


# ---------------------------------------------------------------------------
# 1) Preparar os dados
# ---------------------------------------------------------------------------
def dia_da_semana(datas: pd.Series) -> pd.Series:
    """Converte datas em 'Segunda', 'Terça'... (sem depender do idioma do PC)."""
    return pd.to_datetime(datas).dt.dayofweek.apply(lambda n: DIAS_SEMANA[n])


def preparar_dados():
    vendas = pd.read_csv(TRATADOS / "vendas.csv", parse_dates=["data_hora"])
    pendencias = pd.read_csv(RESULTADOS / "pendencias.csv", parse_dates=["data_hora"])
    gaveta = pd.read_csv(RESULTADOS / "conciliacao_gaveta.csv")

    # Status de cada venda: dinheiro é conferido pela gaveta (por turno),
    # cartão/PIX são conferidos venda a venda pela lista de pendências.
    motivo = pendencias.set_index("id_venda")["motivo"]
    vendas["status"] = vendas["id_venda"].map(motivo).fillna("Conciliado")
    vendas.loc[vendas["forma_pagamento"] == "Dinheiro", "status"] = "Dinheiro (ver Gaveta)"

    vendas["dia_semana"] = dia_da_semana(vendas["data"])
    pendencias["dia_semana"] = dia_da_semana(pendencias["data_hora"].dt.date)
    gaveta["dia_semana"] = dia_da_semana(gaveta["data"])
    return vendas, pendencias, gaveta


# ---------------------------------------------------------------------------
# 2) Funções de apoio para escrever as tabelas
# ---------------------------------------------------------------------------
def escrever_cabecalho(aba, linha, coluna, titulos):
    for i, titulo in enumerate(titulos):
        celula = aba.cell(row=linha, column=coluna + i, value=titulo)
        celula.font = FONTE_CABECALHO
        celula.fill = FUNDO_CABECALHO
        celula.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        celula.border = BORDA


def escrever_tabela(aba, tabela: pd.DataFrame, titulos, formatos):
    """Escreve um DataFrame a partir da A1, com cabeçalho, filtro e painel congelado."""
    escrever_cabecalho(aba, 1, 1, titulos)
    for i, linha in enumerate(tabela.itertuples(index=False), start=2):
        for j, valor in enumerate(linha, start=1):
            celula = aba.cell(row=i, column=j, value=valor)
            celula.font = FONTE
            if formatos.get(j):
                celula.number_format = formatos[j]
    ultima = len(tabela) + 1
    aba.auto_filter.ref = f"A1:{get_column_letter(len(titulos))}{ultima}"
    aba.freeze_panes = "A2"
    return ultima


def ajustar_larguras(aba, larguras):
    for coluna, largura in larguras.items():
        aba.column_dimensions[coluna].width = largura


# ---------------------------------------------------------------------------
# 3) Abas de dados
# ---------------------------------------------------------------------------
def aba_vendas(wb, vendas):
    aba = wb.create_sheet("Vendas")
    tabela = vendas[["id_venda", "data", "data_hora", "dia_semana", "turno",
                     "operador", "forma_pagamento", "valor", "status"]].copy()
    tabela["data"] = pd.to_datetime(tabela["data"])
    tabela["data_hora"] = tabela["data_hora"].dt.strftime("%H:%M")
    ultima = escrever_tabela(
        aba, tabela,
        ["ID venda", "Data", "Hora", "Dia da semana", "Turno", "Operador",
         "Forma de pagamento", "Valor (R$)", "Status"],
        {2: "dd/mm/yyyy", 8: MOEDA},
    )
    ajustar_larguras(aba, {"A": 10, "B": 12, "C": 8, "D": 14, "E": 9, "F": 16,
                           "G": 19, "H": 13, "I": 26})
    # Destaca as vendas que não foram confirmadas
    aba.conditional_formatting.add(
        f"A2:I{ultima}",
        FormulaRule(formula=['AND($I2<>"Conciliado",LEFT($I2,8)<>"Dinheiro")'],
                    fill=FUNDO_LARANJA),
    )
    return ultima


def aba_pendencias(wb, pendencias):
    aba = wb.create_sheet("Pendências")
    tabela = pendencias[["id_venda", "data_hora", "dia_semana", "turno", "operador",
                         "forma_pagamento", "valor", "valor_recebido", "diferenca",
                         "motivo"]].copy()
    tabela["data"] = pd.to_datetime(tabela["data_hora"].dt.date)
    tabela["hora"] = tabela["data_hora"].dt.strftime("%H:%M")
    tabela = tabela[["id_venda", "data", "hora", "dia_semana", "turno", "operador",
                     "forma_pagamento", "valor", "valor_recebido", "motivo"]]
    ultima = escrever_tabela(
        aba, tabela,
        ["ID venda", "Data", "Hora", "Dia da semana", "Turno", "Operador",
         "Forma de pagamento", "Valor venda (R$)", "Valor recebido (R$)",
         "Motivo", "Diferença (R$)"],
        {2: "dd/mm/yyyy", 8: MOEDA, 9: MOEDA},
    )
    # A diferença é fórmula: recebido - vendido (negativo = dinheiro que faltou)
    for i in range(2, ultima + 1):
        celula = aba.cell(row=i, column=11, value=f"=I{i}-H{i}")
        celula.font = FONTE
        celula.number_format = MOEDA
    aba.auto_filter.ref = f"A1:K{ultima}"
    ajustar_larguras(aba, {"A": 10, "B": 12, "C": 8, "D": 14, "E": 9, "F": 16,
                           "G": 19, "H": 15, "I": 17, "J": 26, "K": 15})
    # Pendências acima de R$ 100 merecem conferência primeiro
    aba.conditional_formatting.add(
        f"A2:K{ultima}", FormulaRule(formula=["$H2>100"], fill=FUNDO_VERMELHO))
    aba.cell(row=ultima + 2, column=1,
             value="Linhas em vermelho: pendências acima de R$ 100 (conferir primeiro).").font = FONTE_NOTA
    return ultima


def aba_gaveta(wb, gaveta):
    aba = wb.create_sheet("Gaveta")
    tabela = gaveta[["data", "dia_semana", "turno", "operador",
                     "dinheiro_esperado", "dinheiro_em_gaveta"]].copy()
    tabela["data"] = pd.to_datetime(tabela["data"])
    ultima = escrever_tabela(
        aba, tabela,
        ["Data", "Dia da semana", "Turno", "Operador", "Esperado (R$)",
         "Contado (R$)", "Diferença (R$)", "Status"],
        {1: "dd/mm/yyyy", 5: MOEDA, 6: MOEDA},
    )
    # Diferença e status calculados no próprio Excel.
    # A tolerância fica na aba Resumo (célula amarela) para poder ser alterada.
    for i in range(2, ultima + 1):
        dif = aba.cell(row=i, column=7, value=f"=ROUND(F{i}-E{i},2)")
        dif.font = FONTE
        dif.number_format = MOEDA
        status = aba.cell(
            row=i, column=8,
            value=f'=IF(G{i}<-Resumo!$C$13,"Falta",IF(G{i}>Resumo!$C$13,"Sobra","OK"))')
        status.font = FONTE
    aba.auto_filter.ref = f"A1:H{ultima}"
    ajustar_larguras(aba, {"A": 12, "B": 14, "C": 9, "D": 16, "E": 14, "F": 14,
                           "G": 14, "H": 9})
    aba.conditional_formatting.add(
        f"A2:H{ultima}", FormulaRule(formula=['$H2="Falta"'], fill=FUNDO_VERMELHO))
    return ultima


# ---------------------------------------------------------------------------
# 4) Aba Resumo (tudo em fórmulas que leem as abas de dados)
# ---------------------------------------------------------------------------
def aba_resumo(wb, ult_vendas, ult_pend, ult_gav, operadores):
    aba = wb["Resumo"]
    V = lambda col: f"Vendas!${col}$2:${col}${ult_vendas}"        # noqa: E731
    P = lambda col: f"'Pendências'!${col}$2:${col}${ult_pend}"   # noqa: E731
    G = lambda col: f"Gaveta!${col}$2:${col}${ult_gav}"           # noqa: E731

    aba["B2"] = "Conciliação de caixa - Outubro/2026"
    aba["B2"].font = FONTE_TITULO
    aba["B3"] = "Loja fictícia | dados de exemplo | valores negativos = dinheiro que faltou"
    aba["B3"].font = FONTE_NOTA

    # --- Indicadores do mês -------------------------------------------------
    escrever_cabecalho(aba, 5, 2, ["Indicador", "Valor"])
    indicadores = [
        ("Faturamento do mês (PDV)", f"=SUM({V('H')})", MOEDA),
        ("Quantidade de vendas", f"=COUNT({V('A')})", "#,##0"),
        ("Diferença no cartão", f'=SUMIFS({P("K")},{P("J")},"Não consta na maquininha")', MOEDA),
        ("Diferença no PIX", f'=SUMIFS({P("K")},{P("J")},"PIX não recebido no banco")', MOEDA),
        ("Faltas na gaveta de dinheiro", f'=SUMIFS({G("G")},{G("H")},"Falta")', MOEDA),
        ("Diferença total", "=SUM(C8:C10)", MOEDA),
        ("% do faturamento", "=IF(C6=0,0,-C11/C6)", PORCENTAGEM),
    ]
    for i, (nome, formula, formato) in enumerate(indicadores, start=6):
        aba.cell(row=i, column=2, value=nome).font = FONTE
        celula = aba.cell(row=i, column=3, value=formula)
        celula.font = FONTE
        celula.number_format = formato
    for linha in (11, 12):
        for col in (2, 3):
            aba.cell(row=linha, column=col).font = FONTE_NEGRITO
            aba.cell(row=linha, column=col).fill = FUNDO_TOTAL
    for linha in range(6, 13):
        for col in (2, 3):
            aba.cell(row=linha, column=col).border = BORDA

    aba["B13"] = "Tolerância da gaveta (R$)"
    aba["B13"].font = FONTE
    aba["C13"] = 1.00
    aba["C13"].font = Font(name="Arial", size=10, color="0000FF")
    aba["C13"].fill = FUNDO_PARAMETRO
    aba["C13"].number_format = MOEDA
    aba["D13"] = "<- diferença de até R$ 1 é troco (mesma regra do conciliacao.py)"
    aba["D13"].font = FONTE_NOTA

    # --- Diferença por operador x forma de pagamento ------------------------
    lin = 16
    aba.cell(row=lin - 1, column=2, value="Diferença por operador e forma de pagamento (R$)").font = FONTE_NEGRITO
    escrever_cabecalho(aba, lin, 2, ["Operador", "Turno", *FORMAS, "Total", "% da diferença"])
    for i, (nome, turno) in enumerate(operadores, start=lin + 1):
        aba.cell(row=i, column=2, value=nome)
        aba.cell(row=i, column=3, value=turno)
        for j, forma in enumerate(FORMAS, start=4):
            if forma == "Dinheiro":
                formula = f'=SUMIFS({G("G")},{G("D")},$B{i},{G("H")},"Falta")'
            else:
                formula = f'=SUMIFS({P("K")},{P("F")},$B{i},{P("G")},"{forma}")'
            aba.cell(row=i, column=j, value=formula).number_format = MOEDA
        aba.cell(row=i, column=8, value=f"=SUM(D{i}:G{i})").number_format = MOEDA
        aba.cell(row=i, column=9, value=f"=IF($C$11=0,0,H{i}/$C$11)").number_format = PORCENTAGEM
    lin_total = lin + len(operadores) + 1
    aba.cell(row=lin_total, column=2, value="Total")
    for col in range(4, 10):
        letra = get_column_letter(col)
        aba.cell(row=lin_total, column=col,
                 value=f"=SUM({letra}{lin + 1}:{letra}{lin_total - 1})").number_format = (
            PORCENTAGEM if col == 9 else MOEDA)
    for linha in range(lin + 1, lin_total + 1):
        for col in range(2, 10):
            c = aba.cell(row=linha, column=col)
            c.border = BORDA
            c.font = FONTE_NEGRITO if linha == lin_total else FONTE
            if linha == lin_total:
                c.fill = FUNDO_TOTAL
    tab_operador = (lin + 1, lin_total - 1)

    # --- Diferença por dia da semana ----------------------------------------
    lin = lin_total + 3
    aba.cell(row=lin - 1, column=2, value="Diferença por dia da semana").font = FONTE_NEGRITO
    escrever_cabecalho(aba, lin, 2, ["Dia da semana", "Ocorrências", "Diferença (R$)"])
    for i, dia in enumerate(DIAS_SEMANA, start=lin + 1):
        aba.cell(row=i, column=2, value=dia)
        aba.cell(row=i, column=3,
                 value=f'=COUNTIFS({P("D")},B{i})+COUNTIFS({G("B")},B{i},{G("H")},"Falta")')
        aba.cell(row=i, column=4,
                 value=f'=SUMIFS({P("K")},{P("D")},B{i})+SUMIFS({G("G")},{G("B")},B{i},{G("H")},"Falta")'
                 ).number_format = MOEDA
        for col in range(2, 5):
            aba.cell(row=i, column=col).border = BORDA
            aba.cell(row=i, column=col).font = FONTE
    tab_dia = (lin + 1, lin + len(DIAS_SEMANA))
    # Destaca o pior dia
    aba.conditional_formatting.add(
        f"D{tab_dia[0]}:D{tab_dia[1]}",
        CellIsRule(operator="equal", formula=[f"MIN($D${tab_dia[0]}:$D${tab_dia[1]})"],
                   fill=FUNDO_VERMELHO, font=FONTE_NEGRITO))

    # --- Taxa de conciliação (cartão e PIX) ---------------------------------
    lin = tab_dia[1] + 3
    aba.cell(row=lin - 1, column=2, value="Taxa de conciliação por forma de pagamento").font = FONTE_NEGRITO
    escrever_cabecalho(aba, lin, 2, ["Forma", "Vendas", "Conciliadas", "Pendentes", "Taxa"])
    for i, forma in enumerate(["Crédito", "Débito", "PIX"], start=lin + 1):
        aba.cell(row=i, column=2, value=forma)
        aba.cell(row=i, column=3, value=f'=COUNTIFS({V("G")},B{i})')
        aba.cell(row=i, column=4, value=f'=COUNTIFS({V("G")},B{i},{V("I")},"Conciliado")')
        aba.cell(row=i, column=5, value=f"=C{i}-D{i}")
        aba.cell(row=i, column=6, value=f"=IF(C{i}=0,0,D{i}/C{i})").number_format = PORCENTAGEM
        for col in range(2, 7):
            aba.cell(row=i, column=col).border = BORDA
            aba.cell(row=i, column=col).font = FONTE
    aba.cell(row=lin + 4, column=2,
             value="Dinheiro não entra aqui: ele é conferido por turno, na aba Gaveta.").font = FONTE_NOTA

    # --- Gráficos -----------------------------------------------------------
    grafico_barras(aba, "Diferença total por operador (R$)",
                   categorias=Reference(aba, min_col=2, min_row=tab_operador[0], max_row=tab_operador[1]),
                   valores=Reference(aba, min_col=8, min_row=tab_operador[0] - 1, max_row=tab_operador[1]),
                   ancora="K5")
    grafico_barras(aba, "Diferença por dia da semana (R$)",
                   categorias=Reference(aba, min_col=2, min_row=tab_dia[0], max_row=tab_dia[1]),
                   valores=Reference(aba, min_col=4, min_row=tab_dia[0] - 1, max_row=tab_dia[1]),
                   ancora="K23")

    ajustar_larguras(aba, {"A": 2, "B": 30, "C": 15, "D": 14, "E": 14, "F": 12,
                           "G": 13, "H": 13, "I": 14})
    aba.sheet_view.showGridLines = False


def grafico_barras(aba, titulo, categorias, valores, ancora):
    grafico = BarChart()
    grafico.type = "col"
    grafico.title = titulo
    grafico.add_data(valores, titles_from_data=True)
    grafico.set_categories(categorias)
    grafico.legend = None
    grafico.height, grafico.width = 7.5, 15
    grafico.y_axis.number_format = '"R$" #,##0'
    grafico.y_axis.majorGridlines = None
    grafico.x_axis.tickLblPos = "low"  # nomes embaixo, mesmo com barras negativas
    grafico.x_axis.delete = False
    grafico.y_axis.delete = False
    grafico.roundedCorners = False
    grafico.title.overlay = False
    grafico.series[0].graphicalProperties.solidFill = "C00000"
    grafico.series[0].dLbls = DataLabelList()
    grafico.series[0].dLbls.showVal = True
    grafico.series[0].dLbls.numFmt = '#,##0'
    aba.add_chart(grafico, ancora)


# ---------------------------------------------------------------------------
def main():
    vendas, pendencias, gaveta = preparar_dados()

    # Operadores ordenados da maior diferença para a menor (igual ao resumo_operador.csv)
    resumo = pd.read_csv(RESULTADOS / "resumo_operador.csv")
    turnos = vendas.groupby("operador")["turno"].first()
    operadores = [(nome, turnos[nome]) for nome in resumo["operador"]]

    wb = Workbook()
    wb.active.title = "Resumo"
    ult_vendas = aba_vendas(wb, vendas)
    ult_pend = aba_pendencias(wb, pendencias)
    ult_gav = aba_gaveta(wb, gaveta)
    aba_resumo(wb, ult_vendas, ult_pend, ult_gav, operadores)

    wb.save(ARQUIVO)
    print(f"Planilha criada em: {ARQUIVO}")
    print("Abra no Excel: as fórmulas da aba Resumo calculam ao abrir.")


if __name__ == "__main__":
    main()
