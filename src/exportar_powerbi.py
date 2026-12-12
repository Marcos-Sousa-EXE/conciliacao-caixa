"""
Etapa 5 - Exporta o modelo estrela para o Power BI.

Lê as 5 tabelas do banco banco/caixa.db (Etapa 3) e grava todas num único
arquivo Excel, uma aba por tabela:

    powerbi/modelo_estrela.xlsx
        dim_data | dim_operador | dim_forma_pagamento | fato_vendas | fato_gaveta

Por que Excel e não CSV?
O Power BI em português lê "94.80" de um CSV como 9480 (ele acha que o ponto
separa milhar). No Excel os números já vão como número, sem esse problema.

Uso:  python src/exportar_powerbi.py
(rode antes o src/carregar_banco.py)
"""

import sqlite3
from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parent.parent
BANCO = PASTA / "banco" / "caixa.db"
SAIDA = PASTA / "powerbi" / "modelo_estrela.xlsx"

TABELAS = ["dim_data", "dim_operador", "dim_forma_pagamento", "fato_vendas", "fato_gaveta"]


def main():
    if not BANCO.exists():
        raise SystemExit("Banco não encontrado. Rode antes: python src/carregar_banco.py")

    SAIDA.parent.mkdir(exist_ok=True)
    conexao = sqlite3.connect(BANCO)

    with pd.ExcelWriter(SAIDA) as arquivo:
        for tabela in TABELAS:
            dados = pd.read_sql(f"SELECT * FROM {tabela}", conexao)

            # A coluna 'data' vira data de verdade (no banco ela é texto)
            if tabela == "dim_data":
                dados["data"] = pd.to_datetime(dados["data"])

            dados.to_excel(arquivo, sheet_name=tabela, index=False)
            print(f"{tabela:<22} {len(dados):>5} linhas")

    conexao.close()
    print(f"\nArquivo para o Power BI: {SAIDA}")


if __name__ == "__main__":
    main()
