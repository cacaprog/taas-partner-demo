# Relatorio Executivo -- AQUIS-001: Lead Scoring

**ICP**: B2B SaaS (ARR R$2M-20M)
**Cliente**: {{CLIENT_LABEL}}
**Data**: {{ENGAGEMENT_DATE}}
**Analista**: {{ANALYST}}

---

## Sumario Executivo

Esta analise entrega o que o time comercial de uma empresa B2B SaaS precisa para parar de desperdicar tempo do SDR em leads frios: um modelo preditivo que classifica cada lead por probabilidade de conversao, com os principais fatores que explicam a classificacao e a abordagem recomendada.

O problema nao e falta de leads -- e que o pipeline esta inflado com contatos que nunca vao fechar. Com o Lead Scoring implementado, o SDR sabe nao apenas que o lead e quente, mas **por que** e **como aborda-lo**.

**Base analisada**: {{TOTAL_LEADS}} leads | **Gate de qualidade**: {{GATE_PASS}}

---

## Performance do Modelo

| Metrica | Valor | Benchmark | Status |
|---------|-------|-----------|--------|
| AUC-ROC | {{AUC_ROC}} | >= 0.72 | {{GATE_PASS}} |
| Precision@Top20% | {{PRECISION_TOP20}} | >= 0.60 | -- |
| Lift Decile 1 | {{LIFT_D1}} | >= 2.0x | -- |

**Interpretacao**: AUC-ROC mede a capacidade do modelo de separar leads que vao converter dos que nao vao. Um valor de {{AUC_ROC}} significa que, para um par aleatorio de leads (um convertido, um nao), o modelo classifica o convertido com score maior em {{AUC_ROC_PCT}}% dos casos.

---

## Distribuicao de Tiers e SLAs

{{TIER_DISTRIBUTION_TABLE}}

**Como usar**: leads **Hot** devem ser contatados em ate 2 horas -- cada hora de atraso reduz a taxa de conversao. Leads **Warm** entram em sequencia de qualificacao SDR. Leads **Nurture** e **Suppress** nao devem consumir tempo de SDR ativo.

---

{{IMPACT_SECTION}}

---

## Proximos Passos

1. **Integracao imediata**: importar `01_score_file.csv` no CRM (ver `03_integration_doc.pdf` para instrucoes de configuracao de views e filtros)
2. **Re-scoring semanal**: re-executar o pipeline a cada semana para capturar novos leads e atualizar scores de leads existentes
3. **Monitoramento**: acompanhar a taxa de conversao Hot->Cliente nos proximos 30 dias para validar o lift estimado
4. **Qualificacao automatizada**: considerar **IA-003 (Sistema de Qualificacao Inteligente)** para automatizar a qualificacao conversacional dos leads Warm antes do SDR -- reduz tempo de ciclo em 40%

---

## Limitacoes e Premissas

- O modelo foi treinado com os dados historicos disponibilizados no input contract. Mudancas significativas de ICP, pricing ou posicionamento podem reduzir a validade do modelo -- re-scoring recomendado a cada 6 meses.
- A estimativa de MRR e baseada em benchmarks de mercado, nao em dados historicos do cliente.
- Leads com ciclo de venda > 90 dias (Enterprise) podem ter menor poder preditivo -- considerar account scoring em vez de contact scoring para esse segmento.

{{EXCEPTION_91}}

{{EXCEPTION_92}}

---

## Declaracao LGPD

Esta analise foi realizada em conformidade com a Lei Geral de Protecao de Dados Pessoais (LGPD -- Lei 13.709/2018). Todos os dados pessoais sensiveis (e-mail, CPF, telefone) foram removidos antes do processamento analitico. O `01_score_file.csv` contem nome e cargo do contato exclusivamente para uso operacional do SDR -- esses campos nao devem ser utilizados para fins analiticos ou compartilhados fora do time comercial. Os dados foram utilizados exclusivamente para a finalidade declarada neste engajamento.
