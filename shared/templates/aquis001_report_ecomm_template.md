# Relatorio Executivo -- AQUIS-001: Lead Scoring

**ICP**: E-commerce com Recorrencia (Clube de Assinatura)
**Cliente**: {{CLIENT_LABEL}}
**Data**: {{ENGAGEMENT_DATE}}
**Analista**: {{ANALYST}}

---

## Sumario Executivo

Esta analise entrega o que o responsavel pelo clube de assinatura precisa para parar de tratar todos os leads cadastrados da mesma forma: um modelo preditivo que classifica cada lead por probabilidade de se tornar assinante, com os principais fatores que explicam a classificacao e a abordagem recomendada via ESP.

O problema nao e volume de leads -- e que todos chegam iguais e nenhuma priorizacao acontece entre o cadastro e a primeira assinatura. Com o Lead Scoring implementado, o time sabe nao apenas que o lead tem alta propensao, mas **por que** e **como aborda-lo**.

**Base analisada**: {{TOTAL_LEADS}} leads | **Gate de qualidade**: {{GATE_PASS}}

---

## Performance do Modelo

| Metrica | Valor | Benchmark | Status |
|---------|-------|-----------|--------|
| AUC-ROC | {{AUC_ROC}} | >= 0.70 | {{GATE_PASS}} |
| Precision@Top20% | {{PRECISION_TOP20}} | >= 0.60 | -- |
| Lift Decile 1 | {{LIFT_D1}} | >= 2.0x | -- |

**Interpretacao**: AUC-ROC de {{AUC_ROC}} significa que, para um par aleatorio de leads (um que assinou, um que nao assinou), o modelo identifica corretamente o assinante em {{AUC_ROC_PCT}}% dos casos.

---

## Distribuicao de Tiers e SLAs

{{TIER_DISTRIBUTION_TABLE}}

**Como usar**: leads **Hot** devem receber comunicacao direta do clube em ate 2 horas -- a janela de intencao e curta. Leads **Warm** entram em sequencia de nurture no ESP. Leads **Nurture** e **Suppress** nao devem consumir budget de comunicacao ativa.

---

{{IMPACT_SECTION}}

---

## Proximos Passos

1. **Integracao imediata**: importar `01_score_file.csv` no ESP (ver `03_integration_doc.pdf` para instrucoes de configuracao de segmentos e automacoes)
2. **Re-scoring semanal**: re-executar o pipeline a cada semana para capturar novos leads e atualizar scores de leads existentes
3. **Monitoramento**: acompanhar a taxa de conversao Hot->Assinante nos proximos 30 dias para validar o lift estimado
4. **Qualificacao automatizada**: considerar **IA-003 (Sistema de Qualificacao Inteligente)** para automatizar a qualificacao de leads Warm antes do contato direto -- reduz tempo de ciclo e aumenta personalizacao

---

## Limitacoes e Premissas

- O modelo foi treinado com os dados historicos disponibilizados. Mudancas de oferta, pricing ou posicionamento do clube podem reduzir a validade do modelo -- re-scoring recomendado a cada 6 meses.
- A estimativa de receita e baseada em benchmarks de mercado, nao em dados historicos do cliente.
- Se o ciclo lead->assinatura for superior a 30 dias, o modelo pode subestimar a propensao de alguns leads -- considerar ampliar a janela de observacao na proxima atualizacao.

{{EXCEPTION_91}}

{{EXCEPTION_92}}

---

## Declaracao LGPD

Esta analise foi realizada em conformidade com a Lei Geral de Protecao de Dados Pessoais (LGPD -- Lei 13.709/2018). Todos os dados pessoais sensiveis (e-mail, CPF, telefone, nome completo) foram removidos antes do processamento analitico. O `01_score_file.csv` contem apenas identificadores anonimizados e dados comportamentais agregados. Os dados foram utilizados exclusivamente para a finalidade declarada neste engajamento.
