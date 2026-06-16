# Relatorio Executivo -- AQUIS-002: Cohort Analysis por Canal de Aquisicao

**ICP**: E-commerce com Recorrencia
**Cliente**: {{CLIENT_LABEL}}
**Data**: {{ENGAGEMENT_DATE}}
**Analista**: {{ANALYST}}

---

## Sumario Executivo

Esta analise responde a pergunta central da AQUIS-002: **qual canal traz os clientes com maior LTV em 12 e 24 meses** -- nao o canal mais barato para adquirir, mas o que gera mais receita ao longo do tempo.

Foram analisados {{N_CHANNELS}} canais de aquisicao com base em cohort retention (D30, D90, D180, D365) e receita acumulada por cliente.

**Principal descoberta**: {{TOP_CHANNEL_INSIGHT}}

---

## Metodologia

A analise segmenta a base de clientes pelo canal de aquisicao identificado no primeiro pedido (UTM source/medium) e calcula curvas de retencao e receita acumulada mes a mes por cohort de entrada.

**Janelas de analise**: M1 (D30), M3 (D90), M6 (D180), M12 (D365)

**Cobertura de UTM**: {{UTM_COVERAGE}}% dos primeiros pedidos com canal identificado.

**Periodo analisado**: {{ENGAGEMENT_DATE}}

**Nota metodologica**: As janelas D30/D90/D180/D365 sao proxies para M1/M3/M6/M12. Para cohorts com menos de 3 meses de dados, os resultados foram sinalizados como "dados insuficientes" e excluidos de comparacoes de benchmark.

---

## Curvas de Cohort por Canal (Entregavel 1)

*Ver arquivo: 01_cohort_curves.xlsx e 01_cohort_curves.pdf*

As curvas mostram a taxa de retencao e receita acumulada (R$) por canal de aquisicao para cada janela temporal analisada.

**Interpretacao**: Canais com curva de retencao mais plana (queda menor entre M1 e M12) indicam qualidade de cliente superior. Canais com receita acumulada crescente indicam recompra recorrente.

---

## Analise de LTV e Payback por Canal (Entregavel 2)

*Ver arquivo: 02_ltv_payback.xlsx e 02_ltv_payback.pdf*

A tabela compara os canais nas dimensoes que importam para decisao de budget:

| Metrica | Definicao |
|---|---|
| LTV 12m | Receita media acumulada por cliente adquirido naquele canal em 12 meses |
| LTV 24m | Projecao de LTV a 24 meses (extrapolacao linear) |
| Payback | Mes em que a receita do cohort superou o CAC do canal |
| LTV:CAC | Razao entre LTV 12m e CAC -- indicador central de eficiencia |

**Benchmarks de referencia**: LTV:CAC saudavel >= 3:1 em 12 meses. Payback tipico: 4-8 meses para canais pagos em e-commerce brasileiro.

---

## Matriz de Decisao de Budget (Entregavel 3)

*Ver arquivo: 03_budget_matrix.pdf*

A matriz posiciona cada canal nos quatro quadrantes (LTV x CAC):

- **Escalar**: Alto LTV, Baixo CAC -- maior retorno por real investido
- **Otimizar**: Alto LTV, Alto CAC -- retorno alto, mas eficiencia a melhorar
- **Testar**: Baixo LTV, Baixo CAC -- potencial nao confirmado
- **Revisar ou pausar**: Baixo LTV, Alto CAC -- baixo retorno relativo

---

## Recomendacoes

{{RECOMMENDATIONS}}

---

## Limitacoes e Premissas

- Janelas D30/D90/D180/D365 sao proxies para M1/M3/M6/M12 com margem de +/- 3 dias.
- LTV 24m e uma extrapolacao linear e nao considera mudancas de comportamento do cliente.
- Canais com menos de 3 meses de dados foram excluidos de comparacoes quantitativas.
- A analise cobre o periodo disponivel ate a data de referencia declarada.

{{EXCEPTION_91}}

{{EXCEPTION_92}}

---

## Declaracao LGPD

Esta analise foi realizada em conformidade com a Lei Geral de Protecao de Dados Pessoais (LGPD -- Lei 13.709/2018). Todos os dados pessoais (nome, e-mail, CPF, telefone) foram removidos antes do processamento. Os identificadores de cliente (customer_id) foram anonimizados e nao permitem a identificacao direta de individuos. Os entregaveis nao contem nenhum dado pessoal identificavel. Os dados foram utilizados exclusivamente para a finalidade declarada neste contrato de engajamento e serao descartados apos a conclusao da analise.
