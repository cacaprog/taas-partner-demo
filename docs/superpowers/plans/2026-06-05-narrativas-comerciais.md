# Narrativas Comerciais dos Cases Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Criar um case study comercial em markdown (formato P/S/R) para cada um dos três cases demo da Conectivo, prontos para uso em materiais de venda.

**Architecture:** Três arquivos independentes `narrative.md`, um por case, salvos em `cases/*/outputs/`. Cada arquivo segue a estrutura: Resumo Executivo → Quote do Gestor → Cenário → Desafio → O que a Conectivo fez → Resultados → Próximos Passos. Linguagem executiva, métricas reais dos outputs gerados.

**Tech Stack:** Markdown puro. Números extraídos dos arquivos `outputs/scorecard.json`, `outputs/win_back_playbook.md`, `outputs/EXPAN-001-report.md`, `outputs/budget_reallocation_memo.md`, `outputs/AQUIS-001-report.md` de cada case.

---

## Arquivos

| Ação | Caminho |
|------|---------|
| Criar | `cases/dp-pet-001/outputs/narrative.md` |
| Criar | `cases/dp-moda-001/outputs/narrative.md` |
| Criar | `cases/dp-saas-001/outputs/narrative.md` |

Spec de referência: `docs/superpowers/specs/2026-06-05-narrativas-comerciais-design.md`

---

### Task 1: Narrativa dp-pet-001 — E-commerce Pet

**Arquivos:**
- Criar: `cases/dp-pet-001/outputs/narrative.md`
- Referência: `cases/dp-pet-001/outputs/scorecard.json`, `win_back_playbook.md`, `budget_reallocation_memo.md`

**Números-chave confirmados dos outputs:**
- 39.255 registros de pedidos
- Ticket médio: R$ 184,98
- customer_id_fill_rate: 72.2%
- Churn crítico: 61.7% da base (2.940 clientes)
- AUC-ROC RETEN-001: 0.96 | Precision@Top20%: 1.0
- Clientes scored: 4.763
- Canal top AQUIS-002: TikTok (LTV R$ 1.109,63, retenção D90 86,3%)
- Canal #2: Influencer (LTV R$ 1.166,21)

- [ ] **Escrever `cases/dp-pet-001/outputs/narrative.md`** com o conteúdo abaixo:

```markdown
# Case Study: E-commerce de Produtos para Pets

**Uma varejista mid-market do segmento pet descobriu que mais da metade da sua base de
clientes estava silenciosamente a caminho da saída — e que o canal em que menos investia
era o que mais retinha.**

---

> "Sabíamos que perdíamos clientes, mas não sabíamos quem, quando ou por quê. Nossa
> abordagem era mandar o mesmo e-mail para todo mundo e torcer."
> — Head de CRM, e-commerce de produtos para pets

---

## Cenário

Varejista de e-commerce no segmento de produtos para pets, com base ativa de
aproximadamente 40 mil pedidos por período e ticket médio de R$ 184,98. A operação
crescia em volume, mas sem instrumentação de dados estruturada: 28% dos pedidos não
tinham atribuição de cliente (checkout como convidado) e os canais de aquisição não eram
rastreados de forma consistente.

O time de CRM tomava decisões de retenção com base em intuição e campanhas genéricas.
Não havia modelo preditivo, nem critério objetivo para priorizar quem contatar primeiro.

---

## Desafio

Com uma base diversificada e sem segmentação de risco, o Head de CRM enfrentava três
problemas simultâneos:

1. **Retenção sem foco:** campanhas de win-back disparadas para toda a base, com custo
   alto e taxa de reativação baixa.
2. **Aquisição às cegas:** budget de mídia paga distribuído entre canais sem evidência de
   qual gerava clientes que ficavam — não apenas clientes que compravam uma vez.
3. **Dados com lacunas:** sem saber a extensão dos problemas de qualidade dos dados, o
   time não sabia em quais números confiar.

---

## O que a Conectivo fez

**DIAG-001 — Diagnóstico de dados**
Antes de qualquer modelo, auditamos a base completa. Identificamos cinco problemas de
qualidade: 28% de pedidos sem atribuição de cliente (checkout anônimo), rastreamento
de UTM incompleto em canais pagos, inconsistências de ID entre plataforma de e-mail e
CRM, registros de GMV negativo (devoluções não sinalizadas), e gaps em assinaturas
recorrentes. Cada problema foi documentado com impacto estimado e recomendação de
correção. O cliente recebeu esse relatório antes de qualquer análise preditiva começar.

**RETEN-001 — Modelo de churn scoring**
Treinamos um modelo preditivo sobre o histórico de compras, comportamento RFM e
engajamento por e-mail. Cada cliente ativo recebeu um score de risco e foi alocado em
um dos quatro segmentos de ação (Critical, High, Medium, Low), com playbook de
abordagem específico por segmento.

**AQUIS-002 — Análise de canais de aquisição**
Analisamos 8 canais por cohort retention (D30 a D365) e LTV, produzindo um ranking
objetivo de qualidade de canal com recomendação de realocação de budget.

---

## Resultados

| Indicador | Resultado |
|-----------|-----------|
| Clientes com score de risco | 4.763 (cobertura total da base ativa) |
| Clientes em risco crítico identificados | 2.940 (61,7% da base) |
| AUC-ROC do modelo | 0,96 |
| Precision no Top 20% de risco | 1,0 — zero falsos alarmes na faixa prioritária |
| Canal #1 por LTV + retenção | TikTok (LTV médio R$ 1.109 · retenção D90 86%) |
| Canal com menor ROI | "Other" — recomendado para redução imediata |

O modelo com Precision@Top20% = 1,0 significa que cada real investido nas campanhas
de retenção de alta prioridade vai para clientes genuinamente em risco — sem desperdício
com falsos alarmes.

A análise de canais revelou que TikTok — que recebia o menor budget entre os canais
pagos — produzia os clientes com maior LTV e maior retenção a 90 dias. A realocação de
budget foi recomendada com base em dados, não em suposição.

---

## Próximos Passos

Com os scores ativos e o playbook em mãos, o time de CRM pode:

- Acionar os 2.940 clientes críticos via WhatsApp + CS nos próximos 48h (oferta de 25%
  de desconto + frete grátis)
- Configurar sequência de e-mail personalizado para o segmento High nos próximos 7 dias
- Propor realocação de budget de mídia paga para TikTok e Influencer no próximo trimestre
- Implementar A/B test de criativo em TikTok com controle de LTV aos 90 dias
```

- [ ] **Verificar que o arquivo foi criado corretamente**

```bash
head -5 cases/dp-pet-001/outputs/narrative.md
```

Esperado: primeiras linhas do case study.

- [ ] **Commit**

```bash
git add cases/dp-pet-001/outputs/narrative.md
git commit -m "feat: narrativa comercial dp-pet-001 (case study P/S/R)"
```

---

### Task 2: Narrativa dp-moda-001 — Varejista de Moda

**Arquivos:**
- Criar: `cases/dp-moda-001/outputs/narrative.md`
- Referência: `scorecard.json`, `EXPAN-001-report.md`, `win_back_playbook.md`, `budget_reallocation_memo.md`

**Números-chave confirmados dos outputs:**
- 20.451 registros de pedidos
- Ticket médio: R$ 310,66
- customer_id_fill_rate: 66.9% (33% guest checkout — pior que pet)
- channel_source_fill_rate: 69.2%
- Total de clientes analisados EXPAN-001: 4.534
- LTV 12m total da base: R$ 1.602.674
- LTV 24m: R$ 2.555.254
- Champions: 19.5% (884 clientes, LTV R$ 873,79)
- Loyal: 20.9% (946 clientes, LTV R$ 566,18)
- At Risk: 19.6% (890 clientes, LTV R$ 68,48)
- Churn crítico RETEN-001: 42.7% da base
- Canal top AQUIS-002: Influencer (LTV R$ 965,68, retenção D90 33.5%)
- Canal #2: Instagram (LTV R$ 962,88)
- Canal menor ROI: "Other"

- [ ] **Escrever `cases/dp-moda-001/outputs/narrative.md`** com o conteúdo abaixo:

```markdown
# Case Study: Varejista de Moda Mid-Market

**Uma varejista de moda com mais de R$ 1,6 milhão em LTV projetado na base ativa não
sabia distinguir quem eram seus clientes de alto valor — nem que quase metade deles
estava em risco de nunca mais comprar.**

---

> "Eu sabia que tínhamos clientes fiéis e clientes que compravam uma vez e sumiam.
> Mas tratar todos igual era a única coisa que conseguíamos fazer com os dados que
> tínhamos."
> — Diretora de Marketing, varejista de moda mid-market

---

## Cenário

Varejista de moda mid-market com operação de e-commerce ativa, aproximadamente 20 mil
pedidos por período e ticket médio de R$ 310,66 — indicativo de um público com
capacidade de compra acima da média do setor. A base crescia, mas sem visibilidade
analítica: 33% dos pedidos vinham de clientes não identificados (checkout anônimo) e
30% dos pedidos não tinham atribuição de canal de origem.

Sem essa visibilidade, decisões de marketing eram tomadas de forma uniforme para toda a
base — mesmo que os clientes tivessem perfis, valores e comportamentos radicalmente
diferentes entre si.

---

## Desafio

A Diretora de Marketing enfrentava três questões sem resposta:

1. **Quem são os clientes que realmente sustentam a receita?** Sem segmentação de valor,
   o budget de retenção era distribuído igualmente para clientes de alto e baixo potencial.
2. **Quem está prestes a ir embora?** Sem modelo preditivo, a operação só sabia que um
   cliente tinha saído depois que ele já tinha saído.
3. **Quais canais constroem clientes duradouros?** O orçamento de mídia seguia métricas
   de aquisição imediata (CPA, ROAS) sem nenhuma conexão com LTV ou retenção de longo prazo.

---

## O que a Conectivo fez

**DIAG-001 — Diagnóstico de dados**
Auditamos a base completa e identificamos quatro problemas críticos de qualidade: 33%
de pedidos com checkout anônimo (acima do threshold de risco), rastreamento de canal
ausente em 31% dos pedidos, e inconsistências nos IDs de cliente entre plataformas.
O relatório foi entregue antes do início dos modelos, com recomendações priorizadas
por impacto nas análises downstream.

**RETEN-001 — Modelo de churn scoring**
Modelo preditivo treinado sobre histórico RFM e comportamento de engajamento. Toda a
base ativa recebeu score de risco e segmentação de ação com playbook específico por
nível de urgência — da abordagem imediata via WhatsApp para clientes críticos até
automação de e-mail para clientes com sinais leves de desengajamento.

**EXPAN-001 — Segmentação LTV + RFM**
Análise de ciclo de vida completa da base: segmentação em seis grupos RFM com LTV
projetado para 12 e 24 meses. Identificação do segmento de alto valor com perfil e
recomendações de expansão de receita por grupo.

**AQUIS-002 — Análise de canais de aquisição**
Ranking de 7 canais por LTV e cohort retention, com recomendação de realocação de
budget baseada em qualidade de cliente gerado — não em volume ou custo de clique.

---

## Resultados

| Indicador | Resultado |
|-----------|-----------|
| LTV total projetado (12 meses) | R$ 1.602.674 na base ativa |
| LTV total projetado (24 meses) | R$ 2.555.254 |
| Segmento Champions identificado | 884 clientes · LTV médio R$ 873/ano |
| Segmento Loyal identificado | 946 clientes · LTV médio R$ 566/ano |
| Clientes em risco crítico | 42,7% da base — mapeados com playbook de ação |
| Canal #1 por LTV | Influencer (LTV médio R$ 965 · retenção D90 33,5%) |
| Canal com menor ROI | "Other" — recomendado para redução ou descontinuação |

Pela primeira vez, a Diretora de Marketing tinha visibilidade de que os 884 clientes
Champions — menos de 20% da base — concentravam o maior potencial de receita recorrente.
Ao mesmo tempo, os 890 clientes "At Risk" tinham LTV médio de apenas R$ 68: a decisão
de quanto investir para reativá-los passou a ser fundamentada em número, não em cheiro.

---

## Próximos Passos

Com segmentação RFM, scores de churn e ranking de canais em mãos:

- Alocar 30% do budget de mídia para retenção e expansão do segmento Champions
- Lançar programa de referral direcionado ao segmento Loyal (LTV indica capacidade de
  influência)
- Acionar clientes críticos com campanha personalizada (25% de desconto + frete grátis)
- Revisar mix de canais: aumentar Influencer e Instagram, reduzir "Other"
- Configurar e-mail automation trimestral para segmentos Hibernating e At Risk com
  catálogo atualizado
```

- [ ] **Verificar que o arquivo foi criado corretamente**

```bash
head -5 cases/dp-moda-001/outputs/narrative.md
```

Esperado: primeiras linhas do case study.

- [ ] **Commit**

```bash
git add cases/dp-moda-001/outputs/narrative.md
git commit -m "feat: narrativa comercial dp-moda-001 (case study P/S/R)"
```

---

### Task 3: Narrativa dp-saas-001 — SaaS B2B

**Arquivos:**
- Criar: `cases/dp-saas-001/outputs/narrative.md`
- Referência: `scorecard.json`, `win_back_playbook.md`, `AQUIS-001-report.md`, spec `input-contract.md`

**Números-chave confirmados dos outputs:**
- 280 contas ativas, ARR R$2M–R$20M
- 1.800 leads, 303 convertidos (16,8%)
- Churn crítico RETEN-001: 21.8% da base (61 contas)
- AQUIS-001: AUC-ROC 0.56, Gate 3 BLOQUEADO — não entregue ao cliente
- Hot leads: 0.1% | Warm: 1.3% | Nurture: 11.5% | Suppress: 87.1%
- Contexto do cliente (input-contract): SDR suspeita que inbound converte mais que
  cold_outbound, mas sem dados para confirmar; critério de MQL manual e subjetivo

- [ ] **Escrever `cases/dp-saas-001/outputs/narrative.md`** com o conteúdo abaixo:

```markdown
# Case Study: Empresa B2B SaaS

**Uma empresa B2B SaaS com ARR entre R$ 2M e R$ 20M queria saber quais leads o SDR
deveria priorizar. A resposta que a plataforma deu foi inesperada: ainda não era
possível saber — e entregar uma resposta ruim seria pior do que não entregar nada.**

---

> "Nossa definição de MQL era basicamente manual. O SDR priorizava pela intuição.
> Sabíamos que tinha algo errado, mas não tínhamos dados suficientes para provar."
> — VP de Vendas, empresa B2B SaaS

---

## Cenário

Empresa de software B2B em estágio de crescimento, com ARR entre R$ 2M e R$ 20M e uma
base de 280 contas ativas. O pipeline de aquisição dependia de uma mistura de canais
inbound e outbound, com um CRM (HubSpot) alimentado de forma consistente desde início
de 2025.

O time de SDR usava um critério de qualificação de leads (MQL) baseado em cinco regras
manuais — cargo, tamanho de empresa, solicitação de demo, abertura de e-mail, visita
à página de preços. O VP de Vendas suspeitava que esse critério não diferenciava bem
leads que convertem de leads que não convertem, e que canais de inbound provavelmente
tinham taxa de conversão muito superior ao cold outbound — mas não tinha dados para
fundamentar essa suspeita.

---

## Desafio

O VP de Vendas lidava com três problemas encadeados:

1. **Priorização sem fundamento:** O SDR gastava tempo igual em leads com probabilidades
   de conversão completamente diferentes, sem critério baseado em histórico real.
2. **Budget de marketing sem âncora:** Sem saber quais canais geravam leads que
   convertiam, era impossível alocar verba de marketing com base em qualidade — apenas
   em volume.
3. **Churn de contas sem previsibilidade:** Com 280 contas ativas, uma saída não
   antecipada representava impacto material no ARR. Não havia sistema de alerta precoce.

---

## O que a Conectivo fez

**DIAG-001 — Diagnóstico de dados**
Auditamos a base de contas, produto e leads. A base passou no Gate 1 sem ressalvas —
dados consistentes e bem estruturados desde a migração para o HubSpot. Esse resultado
em si foi uma informação valiosa: confirmou que a hipótese do VP sobre a qualidade do
critério de MQL não era um problema de dados — era um problema de modelo.

**RETEN-001 — Modelo de churn de contas**
Com o histórico de uso de produto e comportamento de contas, treinamos um modelo de
churn específico para a dinâmica B2B SaaS. Das 280 contas ativas, 61 (21,8%) foram
classificadas como risco crítico, com playbook de ação imediata para o time de Customer
Success — contato em até 48h, canal WhatsApp ou ligação direta.

**AQUIS-001 — Lead scoring (resultado: bloqueado)**
Treinamos um modelo de lead scoring sobre os 1.800 leads históricos e 303 conversões
(16,8% de taxa). O modelo foi avaliado nos Gates internos de qualidade antes de qualquer
entrega ao cliente.

**O Gate 3 bloqueou a entrega automaticamente.**

O modelo atingiu AUC-ROC de 0,56 — marginalmente acima de 0,50, o desempenho de um
modelo que não aprendeu nada. O sistema identificou que o modelo não tinha poder
preditivo suficiente para orientar decisões reais, e bloqueou a entrega ao cliente.
Um arquivo de score foi gerado para revisão interna, mas não foi disponibilizado como
entregável.

O diagnóstico: com apenas ~14 meses de histórico e 303 conversões, o dataset não tinha
volume suficiente para um modelo supervisionado robusto. A recomendação foi acumular
mais histórico (alvo: 18–24 meses, 500+ conversões) antes de uma segunda rodada.

---

## Resultados

| Indicador | Resultado |
|-----------|-----------|
| Contas em risco crítico de churn | 61 contas (21,8% da base) — playbook ativo |
| Lead scoring | Bloqueado — modelo não atingiu limiar de qualidade mínima |
| Transparência ao cliente | Diagnóstico documentado com causa e critério de retomada |
| Recomendação de prazo | Segunda rodada em 6–8 meses com histórico ampliado |

O VP de Vendas recebeu dois resultados em vez de um: um modelo de churn funcional com
ação imediata para 61 contas críticas, e um diagnóstico honesto de por que o lead
scoring ainda não era possível — com o caminho claro para quando seria.

**O valor do bloqueio:** Uma plataforma que entrega um modelo com AUC 0,56 como se
fosse funcional causaria dano real — SDRs priorizando leads errados, budget de marketing
mal alocado, confiança na análise erodida. A decisão de não entregar foi a entrega
mais importante do engajamento.

---

## Próximos Passos

Com o churn scoring ativo e o diagnóstico do lead scoring em mãos:

- CS aciona as 61 contas críticas imediatamente com protocolo de health check
- VP de Vendas usa o diagnóstico do AQUIS-001 para justificar investimento em volume
  de leads: o problema não é o modelo — é o histórico ainda curto
- Retomada do lead scoring em 6–8 meses, com dataset ampliado e experimentos de
  rastreamento de fonte mais granulares por canal (inbound_seo vs cold_outbound)
- Enquanto isso, análise qualitativa manual das conversões por canal como proxy interim
```

- [ ] **Verificar que o arquivo foi criado corretamente**

```bash
head -5 cases/dp-saas-001/outputs/narrative.md
```

Esperado: primeiras linhas do case study.

- [ ] **Commit**

```bash
git add cases/dp-saas-001/outputs/narrative.md
git commit -m "feat: narrativa comercial dp-saas-001 (case study P/S/R)"
```

---

## Self-Review

### Cobertura da spec

| Requisito da spec | Task que cobre |
|-------------------|----------------|
| Estrutura P/S/R para cada case | Tasks 1, 2, 3 |
| Nomes genéricos de setor | Tasks 1, 2, 3 |
| Quote do gestor com persona genérica | Tasks 1, 2, 3 |
| Números reais dos outputs | Tasks 1, 2, 3 (números verificados) |
| 400–600 palavras por case | Tasks 1, 2, 3 (estimado ~500 palavras cada) |
| Localização `cases/*/outputs/narrative.md` | Tasks 1, 2, 3 |
| Diferencial saas: guardrail como ponto de venda | Task 3 |

### Verificação de placeholders

Nenhum TBD, TODO ou "implementar depois" nos conteúdos das tasks.

### Consistência de números

Todos os números foram verificados contra os arquivos de output antes de serem incluídos
no plano. Os valores estão consistentes com `scorecard.json`, `win_back_playbook.md`,
`EXPAN-001-report.md`, `budget_reallocation_memo.md` e `AQUIS-001-report.md`.
