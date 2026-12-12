# Conciliação de Caixa no Varejo

Conciliação de caixa de uma loja de varejo, do dado bruto ao painel: cruza o que o **PDV** registrou como vendido com o que de fato entrou na **maquininha de cartão**, no **extrato PIX** e na **gaveta de dinheiro**, e aponta cada diferença por operador, turno e forma de pagamento.

![Painel de conciliação no Power BI](docs/img/painel_visao_geral.png)

## De onde veio a ideia

Trabalhei 7 anos como caixa e no atendimento do varejo. No fim de cada turno, o fechamento era feito na mão: somar as vendas, conferir o comprovante da maquininha, contar a gaveta e, quando não batia, voltar cupom por cupom procurando a diferença. Este projeto automatiza esse trabalho para um mês inteiro de loja e responde à pergunta que o gerente sempre fazia: **onde está o dinheiro que falta, e de quem é o turno?**

## Principais resultados (dados de exemplo, outubro/2026)

| Indicador | Valor |
|---|---|
| Vendas no PDV | 2.403 (R$ 226,3 mil) |
| Taxa de conciliação | **98,4%** das vendas confirmadas |
| Diferença total | **-R$ 3.190,85** (1,41% do faturamento) |

De onde vem a diferença:

- **Cartão: -R$ 1.610,79.** São 21 vendas que o PDV registrou e que não aparecem na maquininha.
- **PIX: -R$ 911,49.** São 12 vendas em PIX que nunca chegaram ao banco.
- **Gaveta: -R$ 668,57.** São 13 turnos com falta de dinheiro, **todos do mesmo operador** (Diego Martins), em dias diferentes do mês. Faltas espalhadas por vários operadores costumam ser erro de troco; concentradas em uma pessoa, são um padrão que pede conversa e acompanhamento.

O relatório também mostra a diferença por dia da semana e por turno, para a liderança saber onde reforçar a conferência.

## Como o projeto foi feito (5 etapas)

| Etapa | O que faz | Arquivos |
|---|---|---|
| **1. Limpeza** | Padroniza datas em 3 formatos, valores escritos como texto ("R$ 1.234,56"), 13 grafias de operador e 15 de forma de pagamento, e remove vendas duplicadas. Gera um relatório de qualidade dos dados | `src/limpeza.py` |
| **2. Conciliação** | Cartão: cada venda precisa ter a transação na maquininha com o mesmo valor. PIX: cada venda precisa estar no extrato. Dinheiro: o total do turno precisa bater com a gaveta (tolerância de R$ 1 para troco) | `src/conciliacao.py` |
| **3. Banco de dados** | Carrega tudo num **modelo estrela** no SQLite (`fato_vendas`, `fato_gaveta`, `dim_data`, `dim_operador`, `dim_forma_pagamento`) e refaz a conciliação em SQL, chegando aos mesmos totais do Python | `src/carregar_banco.py`, `sql/`, [`docs/modelo_estrela.md`](docs/modelo_estrela.md) |
| **4. Relatório em Excel** | Planilha formatada para quem não usa Python (gerente, financeiro): abas de resumo com gráficos, vendas, pendências e gaveta | `src/gerar_excel.py` → `resultados/relatorio_conciliacao.xlsx` |
| **5. Painel no Power BI** | Visão geral, ranking de operadores e lista de pendências, com medidas em DAX | `powerbi/conciliacao_caixa.pbix`, [`powerbi/medidas_dax.md`](powerbi/medidas_dax.md) |

## Painel

| Operadores | Pendências |
|---|---|
| ![Operadores](docs/img/painel_operadores.png) | ![Pendências](docs/img/painel_pendencias.png) |

## Como rodar

Requer Python 3.10 ou superior.

```bash
pip install -r requirements.txt

python scripts/gerar_dados.py     # (opcional) recria os dados brutos de exemplo
python src/limpeza.py             # Etapa 1
python src/conciliacao.py         # Etapa 2
python src/carregar_banco.py      # Etapa 3 -> banco/caixa.db
python src/gerar_excel.py         # Etapa 4
python src/exportar_powerbi.py    # Etapa 5 -> powerbi/modelo_estrela.xlsx
```

Consultas SQL (depois da Etapa 3):

```bash
sqlite3 -header -column banco/caixa.db < sql/02_consultas_conciliacao.sql
```

O painel abre direto no Power BI Desktop pelo arquivo `powerbi/conciliacao_caixa.pbix`.

## Estrutura

```
├── dados/
│   ├── brutos/        # exports do PDV, maquininha, PIX e fechamento de gaveta (com os erros reais de digitação)
│   └── tratados/      # dados limpos + relatório de qualidade
├── src/               # limpeza, conciliação, banco, Excel e exportação para o Power BI
├── sql/               # modelo estrela e consultas de conciliação
├── resultados/        # pendências, gaveta, resumo por operador e relatório em Excel
├── powerbi/           # painel, medidas DAX e roteiro de montagem
├── docs/              # explicação do modelo estrela e imagens do painel
└── scripts/           # gerador dos dados de exemplo
```

## Tecnologias

Python (Pandas, openpyxl), SQL (SQLite, modelo estrela), Excel e Power BI (DAX)

> Os dados, nomes e valores deste repositório são fictícios e servem apenas para demonstração.

## Autor

Marcos André Sousa Cardoso — [LinkedIn](https://www.linkedin.com/in/marcsou777) · [GitHub](https://github.com/Marcos-Sousa-EXE)
