# Etapa 5 – Roteiro do painel no Power BI

Este roteiro serve para **você montar o painel** no Power BI Desktop.
Os dados e as medidas já estão prontos. O que falta é o painel em si, e esse
é o trabalho do analista.

Tempo estimado: de 1 a 2 horas na primeira vez.

---

## 0. Preparar o arquivo de dados

No terminal, dentro da pasta do projeto:

```bash
python src/limpeza.py
python src/conciliacao.py
python src/carregar_banco.py
python src/exportar_powerbi.py
```

O último comando cria o `powerbi/modelo_estrela.xlsx`, com uma aba por tabela.
(O arquivo também já vem no repositório, então dá para pular esta parte.)

---

## 1. Importar as tabelas

1. Abra o Power BI Desktop → **Obter dados** → **Pasta de trabalho do Excel**.
2. Escolha `powerbi/modelo_estrela.xlsx`.
3. Marque as **5 tabelas** e clique em **Transformar dados** (não em Carregar).
4. No Power Query, confira os tipos de cada coluna:
   - `valor`, `valor_recebido`, `diferenca`, `esperado`, `contado` → **Número decimal**
   - `dim_data[data]` → **Data**
   - colunas `id_...` → **Número inteiro**
5. **Fechar e aplicar**.

---

## 2. Relacionamentos (o modelo estrela)

Vá na **Exibição de modelo** (o terceiro ícone à esquerda). O Power BI costuma
criar alguns relacionamentos sozinho. Confira se ficaram **exatamente** estes,
todos **1 para muitos (1:\*)**, com a dimensão do lado 1:

| Dimensão (lado 1) | Fato (lado \*) | Coluna |
|---|---|---|
| dim_data | fato_vendas | id_data |
| dim_operador | fato_vendas | id_operador |
| dim_forma_pagamento | fato_vendas | id_forma |
| dim_data | fato_gaveta | id_data |
| dim_operador | fato_gaveta | id_operador |

Apague qualquer outro relacionamento que ele tenha criado.

> A `fato_gaveta` **não** se liga à `dim_forma_pagamento`, porque a gaveta é toda dinheiro.

Arrume a ordem dos dias da semana. Na **Exibição de tabela**, selecione
`dim_data[dia_semana]` → **Classificar por coluna** → `num_dia_semana`.
Sem isso, os dias aparecem em ordem alfabética (Domingo, Quarta, Quinta...).

Oculte as colunas `id_...` nas fatos (botão direito → **Ocultar no modo de exibição
de relatório**). Elas servem só para ligar as tabelas.

---

## 3. Medidas

Crie as medidas do arquivo **`powerbi/medidas_dax.md`**, uma por uma, e
formate cada uma como está na tabela de formatos.

---

## 4. Página 1 – Visão geral

| Visual | Campos |
|---|---|
| 4 **Cartões** no topo | `Faturamento`, `Diferenca Total`, `% Diferenca`, `Taxa Conciliacao` |
| **Gráfico de colunas** | Eixo X: `dim_data[dia_semana]` · Y: `Diferenca Total` |
| **Gráfico de barras** | Eixo Y: `dim_operador[operador]` · X: `Diferenca Total` |
| **Gráfico de rosca** | Valores: `Diferenca Cartao`, `Diferenca PIX`, `Falta Gaveta` |
| **Segmentações** | `dim_operador[turno]` e `dim_data[fim_de_semana]` |

Título da página: **Conciliação de caixa – Outubro/2026**.

## 5. Página 2 – Operadores

| Visual | Campos |
|---|---|
| **Matriz** | Linhas: `operador` · Valores: `Diferenca Cartao`, `Diferenca PIX`, `Falta Gaveta`, `Diferenca Total`, `% do Total da Diferenca` |
| **Gráfico de colunas** | Eixo X: `operador` · Y: `Turnos com Falta` |
| **Cartão** | `Vendas Pendentes` |

Na matriz, ponha **formatação condicional** (escala de cor vermelha) na coluna
`Diferenca Total`.

## 6. Página 3 – Pendências

| Visual | Campos |
|---|---|
| **Tabela** | `fato_vendas[id_venda]`, `dim_data[data]`, `fato_vendas[hora]`, `operador`, `forma_pagamento`, `fato_vendas[valor]`, `status_conciliacao` |
| **Filtro do visual** | `status_conciliacao` **não é** Conciliado nem Dinheiro |
| **Segmentação** | `forma_pagamento` |

Ordene a tabela por `valor`, do maior para o menor.

---

## 7. Confira os números

Se os cartões e a matriz mostrarem estes valores (sem nenhum filtro), o painel está certo:

| Indicador | Valor esperado |
|---|---|
| Faturamento | R$ 226.314,35 |
| Diferença Cartão | R$ -1.610,79 |
| Diferença PIX | R$ -911,49 |
| Falta Gaveta | R$ -668,57 (13 turnos, todos do Diego Martins) |
| Diferença Total | R$ -3.190,85 |
| % Diferença | 1,41% |
| Taxa de conciliação | 98,42% (2.055 de 2.088 vendas de cartão/PIX) |
| Pior dia da semana | Segunda-feira (R$ -793,12) |
| Diego Martins / Camila Reis / Ana Paula / Bruno Costa | -1.110,19 / -1.013,82 / -599,65 / -467,19 |

Se algum valor não bater, os culpados mais comuns são:

1. **Tipo da coluna errado**, número lido como texto. Volte ao Power Query.
2. **Relacionamento sobrando ou faltando.** Volte ao passo 2.
3. **Medida digitada com outro nome**, por exemplo `Diferenca Total` com acento.

---

## 8. Salvar e publicar no GitHub

1. Salve como **`powerbi/conciliacao_caixa.pbix`**.
2. Tire um print de cada página e salve em `docs/img/` (`painel_visao_geral.png`,
   `painel_operadores.png`, `painel_pendencias.png`). Eles vão para o README na Etapa 6.
3. Faça o commit pelo GitHub Desktop (ou pelo terminal), com a mensagem:
   `Etapa 5: painel no Power BI`.

---

## Desafio extra (opcional)

Crie a medida **`Ticket Medio PIX`**: o tíquete médio só das vendas em PIX.
Depois descubra qual operador tem o maior. É a mesma pergunta do desafio de SQL
da Etapa 3, agora em DAX, e as duas respostas precisam bater.

Dica: é parecida com `Diferenca PIX`, mas com `DIVIDE` no lugar do `SUM`.
