# Relatorio Executivo -- AQUIS-002: Cohort Analysis por Canal de Aquisicao

**ICP**: B2B SaaS (ARR R$2M-20M)
**Cliente**: {{CLIENT_LABEL}}
**Data**: {{ENGAGEMENT_DATE}}
**Analista**: {{ANALYST}}

---

## Sumario Executivo

Esta analise responde a pergunta central da AQUIS-002 para B2B SaaS: **qual canal traz as contas com maior Net Revenue Retention em 12 e 24 meses** -- nao o canal mais barato para adquirir, mas o que gera mais expansao ao longo do tempo.

Foram analisados {{N_CHANNELS}} canais de aquisicao com base em MRR retention, NRR, e LTV por canal.

**Principal descoberta**: {{TOP_CHANNEL_INSIGHT}}

---

## Metodologia

A analise segmenta a base de contas pelo canal de aquisicao identificado no CRM (lead_source do primeiro contrato) e calcula curvas de MRR retention mes a mes por cohort de entrada.

**Janelas de analise**: M1 (D30), M3 (D90), M6 (D180), M12 (D365)

**Cobertura de canal no CRM**: {{UTM_COVERAGE}}% das contas com canal de origem identificado.

**Periodo analisado**: {{ENGAGEMENT_DATE}}

**Nota metodologica**: As janelas D30/D90/D180/D365 sao proxies para M1/M3/M6/M12. Para cohorts com menos de 3 meses de dados, os resultados foram sinalizados como "dados insuficientes" e excluidos de comparacoes de benchmark.

---

## Curvas de MRR Retention por Canal (Entregavel 1)

*Ver arquivo: 01_cohort_curves.xlsx e 01_cohort_curves.pdf*

As curvas mostram a taxa de retencao de MRR por canal de aquisicao para cada janela temporal analisada.

**Interpretacao**: Canais com curva de MRR retention acima de 85% ao M12 indicam boa qualidade de conta (GRR saudavel). Canais com MRR retention > 100% ao M12 indicam expansao liquida (NRR excelente -- contas que fizeram upsell).

---

## Analise de LTV, NRR e Payback por Canal (Entregavel 2)

*Ver arquivo: 02_ltv_payback.xlsx e 02_ltv_payback.pdf*

A tabela compara os canais nas dimensoes que importam para decisao de budget em SaaS:

| Metrica | Definicao |
|---|---|
| LTV 12m | MRR medio acumulado por conta adquirida naquele canal em 12 meses |
| LTV 24m | Projecao de LTV a 24 meses (extrapolacao linear) |
| NRR 12m | Net Revenue Retention: inclui expansao, downgrade e churn |
| Payback | Mes em que a receita do cohort superou o CAC do canal |
| LTV:CAC | Razao entre LTV 12m e CAC -- indicador central de eficiencia |

**Benchmarks de referencia**: NRR saudavel >= 100% (excelente: >= 110%). LTV:CAC saudavel >= 3:1 em 12 meses. Payback tipico: 12-18 meses para canais pagos em B2B SaaS brasileiro.

---

## Matriz de Decisao de Budget (Entregavel 3)

*Ver arquivo: 03_budget_matrix.pdf*

A matriz posiciona cada canal nos quatro quadrantes (NRR x CAC):

- **Escalar**: Alto NRR, Baixo CAC -- contas que expandem e custam pouco para adquirir
- **Otimizar**: Alto NRR, Alto CAC -- contas que expandem, mas aquisicao cara
- **Testar**: Baixo NRR, Baixo CAC -- potencial nao confirmado (pode ser early-stage)
- **Revisar ou pausar**: Baixo NRR, Alto CAC -- contas que churn e custam caro

---

## Recomendacoes

{{RECOMMENDATIONS}}

---

## Limitacoes e Premissas

- Janelas D30/D90/D180/D365 sao proxies para M1/M3/M6/M12 com margem de +/- 3 dias.
- LTV 24m e uma extrapolacao linear e nao considera mudancas de plano ou expansao nao linear.
- NRR 12m e calculado como MRR retention includindo expansao e contracoes, sem ajuste sazonal.
- Canais com menos de 3 meses de dados foram excluidos de comparacoes quantitativas.
- A analise cobre o periodo disponivel ate a data de referencia declarada.

{{EXCEPTION_91}}

{{EXCEPTION_92}}

---

## Declaracao LGPD

Esta analise foi realizada em conformidade com a Lei Geral de Protecao de Dados Pessoais (LGPD -- Lei 13.709/2018). Todos os dados pessoais (nome, e-mail, CPF, telefone) foram removidos antes do processamento. Os identificadores de conta (account_id) foram anonimizados e nao permitem a identificacao direta de individuos ou empresas de forma direta. Os entregaveis nao contem nenhum dado pessoal identificavel. Os dados foram utilizados exclusivamente para a finalidade declarada neste contrato de engajamento e serao descartados apos a conclusao da analise.
