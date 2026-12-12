# Medidas DAX do painel

Crie todas na tabela **fato_vendas** (botão **Nova medida**). Copie uma por vez.
Valores negativos = dinheiro que faltou.

## Faturamento e volume

```dax
Faturamento = SUM ( fato_vendas[valor] )
```

```dax
Qtd Vendas = COUNTROWS ( fato_vendas )
```

```dax
Ticket Medio = DIVIDE ( [Faturamento], [Qtd Vendas] )
```

## Diferenças

```dax
Diferenca Cartao =
CALCULATE ( SUM ( fato_vendas[diferenca] ), dim_forma_pagamento[tipo] = "Cartão" )
```

```dax
Diferenca PIX =
CALCULATE ( SUM ( fato_vendas[diferenca] ), dim_forma_pagamento[tipo] = "PIX" )
```

```dax
Falta Gaveta =
CALCULATE ( SUM ( fato_gaveta[diferenca] ), fato_gaveta[status] = "Falta" )
```

```dax
Diferenca Total = [Diferenca Cartao] + [Diferenca PIX] + [Falta Gaveta]
```

```dax
% Diferenca = DIVIDE ( -[Diferenca Total], [Faturamento] )
```

```dax
% do Total da Diferenca =
DIVIDE ( [Diferenca Total], CALCULATE ( [Diferenca Total], ALL ( dim_operador ) ) )
```

## Conciliação

```dax
Vendas Pendentes =
CALCULATE (
    COUNTROWS ( fato_vendas ),
    NOT fato_vendas[status_conciliacao] IN { "Conciliado", "Dinheiro" }
)
```

```dax
Taxa Conciliacao =
DIVIDE (
    CALCULATE ( COUNTROWS ( fato_vendas ), fato_vendas[status_conciliacao] = "Conciliado" ),
    CALCULATE ( COUNTROWS ( fato_vendas ), dim_forma_pagamento[tipo] <> "Dinheiro" )
)
```

```dax
Turnos com Falta =
CALCULATE ( COUNTROWS ( fato_gaveta ), fato_gaveta[status] = "Falta" )
```

## Formatos

| Medida | Formato |
|---|---|
| Faturamento, Ticket Medio, Diferenca Cartao, Diferenca PIX, Falta Gaveta, Diferenca Total | Moeda (R$), 2 casas |
| % Diferenca, % do Total da Diferenca, Taxa Conciliacao | Porcentagem, 2 casas |
| Qtd Vendas, Vendas Pendentes, Turnos com Falta | Número inteiro |

## Para entender (e explicar na entrevista)

- **SUM / COUNTROWS** somam ou contam as linhas que sobram depois dos filtros do painel.
- **CALCULATE** muda o filtro só dentro da medida. Em `Diferenca Cartao`, ele
  diz "olhe só as vendas de cartão", mesmo que o gráfico não filtre nada.
- **DIVIDE** é a divisão que não dá erro quando o divisor é zero.
- **ALL(dim_operador)** tira o filtro de operador. Assim dá pra comparar a parte
  de um operador com o total de todos.
- **Por que a gaveta é uma medida separada?** A `fato_gaveta` não tem forma de
  pagamento (ela é toda dinheiro, conferida por turno). Por isso ela não se liga à
  `dim_forma_pagamento`, e a diferença total junta as duas fatos numa medida só.
