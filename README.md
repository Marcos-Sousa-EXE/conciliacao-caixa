# Conciliação de Caixa no Varejo

Todo fim de turno, a loja precisa saber se o que o **PDV** registrou como vendido entrou de verdade na **maquininha de cartão**, no **extrato PIX** e na **gaveta de dinheiro**. Este projeto faz esse fechamento para um mês inteiro de loja, do dado bruto ao painel, e responde à pergunta que o gerente sempre faz: **onde está o dinheiro que falta, e de quem é o turno?**

🔗 **Estudo de caso em página:** https://marcos-sousa-exe.github.io/conciliacao-caixa/

![Painel de conciliação no Power BI](docs/img/painel_visao_geral.png)

## Principais achados (dados fictícios, outubro/2026)

| Indicador | Valor |
|---|---|
| Vendas no PDV | 2.403 vendas, **R$ 226.314,35** |
| Diferença total | **-R$ 3.190,85** (1,41% do faturamento) |
| Taxa de conciliação (cartão e PIX) | **98,42%** das vendas confirmadas |
| Pior dia da semana | **Segunda-feira** (-R$ 793,12 no mês) |

De onde vem a diferença:

- **Cartão: -R$ 1.610,79.** 21 vendas que o PDV registrou e que não aparecem na maquininha.
- **PIX: -R$ 911,49.** 12 vendas em PIX que nunca chegaram ao banco.
- **Gaveta: -R$ 668,57.** 13 turnos com falta de dinheiro, **todos do Diego Martins**. Com as falhas de cartão e PIX dele, o Diego soma 35% da diferença do mês.

**Conclusão:** as falhas de cartão e PIX aparecem em todos os operadores, então são um **problema de processo** (conferir o comprovante antes de liberar o cliente, confirmar o PIX na tela do banco). Já as faltas na gaveta se concentram em uma pessoa: é um **problema localizado**, que pede conversa e acompanhamento.

## Como o projeto foi feito (arquitetura em etapas)

| Etapa | Ferramenta | O que faz | Arquivos |
|---|---|---|---|
| **1. Limpeza** | Python (Pandas) | Padroniza datas em 3 formatos, valores escritos como texto ("R$ 1.234,56"), 13 grafias de operador e 15 de forma de pagamento, remove vendas duplicadas e gera um relatório de qualidade | [`scripts/gerar_dados.py`](scripts/gerar_dados.py), [`src/limpeza.py`](src/limpeza.py) |
| **2. Conciliação** | Python (Pandas) | Cartão: cada venda precisa ter a transação na maquininha com o mesmo valor. PIX: cada venda precisa estar no extrato. Dinheiro: o total do turno precisa bater com a gaveta (tolerância de R$ 1 para troco) | [`src/conciliacao.py`](src/conciliacao.py) → `resultados/` |
| **3. Banco de dados** | SQL (SQLite) | Carrega tudo num **modelo estrela** e refaz a conciliação em SQL, chegando aos mesmos totais do Python | [`src/carregar_banco.py`](src/carregar_banco.py), [`sql/`](sql/), [`docs/modelo_estrela.md`](docs/modelo_estrela.md) |
| **4. Relatório** | Excel (openpyxl) | Planilha formatada para gerente e financeiro: resumo com gráficos, vendas, pendências e gaveta | [`src/gerar_excel.py`](src/gerar_excel.py) → [`resultados/relatorio_conciliacao.xlsx`](resultados/relatorio_conciliacao.xlsx) |
| **5. Painel** | Power BI (DAX) | Visão geral, ranking de operadores e lista de pendências | [`src/exportar_powerbi.py`](src/exportar_powerbi.py), [`powerbi/conciliacao_caixa.pbix`](powerbi/conciliacao_caixa.pbix), [`powerbi/medidas_dax.md`](powerbi/medidas_dax.md), [`powerbi/ROTEIRO.md`](powerbi/ROTEIRO.md) |
| **6. Apresentação** | HTML e CSS | Página do estudo de caso no GitHub Pages e este README | [`docs/index.html`](docs/index.html) |

O modelo estrela (tabelas `fato_vendas`, `fato_gaveta`, `dim_data`, `dim_operador` e `dim_forma_pagamento`) está explicado, com diagrama, em [`docs/modelo_estrela.md`](docs/modelo_estrela.md).

## Painel

| Operadores | Pendências |
|---|---|
| ![Operadores](docs/img/painel_operadores.png) | ![Pendências](docs/img/painel_pendencias.png) |

## Como rodar

Requer Python 3.10 ou superior.

```bash
git clone https://github.com/Marcos-Sousa-EXE/conciliacao-caixa.git
cd conciliacao-caixa
pip install -r requirements.txt

python scripts/gerar_dados.py     # (opcional) recria os dados brutos de exemplo
python src/limpeza.py             # Etapa 1 -> dados/tratados/
python src/conciliacao.py         # Etapa 2 -> resultados/
python src/carregar_banco.py      # Etapa 3 -> banco/caixa.db
python src/gerar_excel.py         # Etapa 4 -> resultados/relatorio_conciliacao.xlsx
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
│   ├── brutos/        # exports do PDV, maquininha, PIX e fechamento de gaveta (com erros de digitação)
│   └── tratados/      # dados limpos + relatório de qualidade
├── scripts/           # gerador dos dados de exemplo
├── src/               # limpeza, conciliação, banco, Excel e exportação para o Power BI
├── sql/               # modelo estrela e consultas de conciliação
├── resultados/        # pendências, gaveta, resumo por operador e relatório em Excel
├── powerbi/           # painel (.pbix), medidas DAX e roteiro de montagem
└── docs/              # página do GitHub Pages, modelo estrela e imagens do painel
```

## Tecnologias

Python (Pandas, openpyxl), SQL (SQLite, modelo estrela), Excel, Power BI (DAX), HTML e CSS.

> Os dados, nomes e valores deste repositório são fictícios e servem apenas para demonstração.

## Sobre

Trabalhei de 2019 a 2026 com atendimento e caixa no varejo, em empresas como Magazine Luiza e Cobasi. No fim de cada turno, o fechamento era feito na mão: somar as vendas, conferir o comprovante da maquininha, contar a gaveta e, quando não batia, voltar cupom por cupom procurando a diferença. Hoje curso Engenharia de Software na Estácio e uso Python, SQL e Excel para automatizar tarefas como essa.

**Marcos André Sousa Cardoso** — [LinkedIn](https://www.linkedin.com/in/marcsou777) · [GitHub](https://github.com/Marcos-Sousa-EXE)
