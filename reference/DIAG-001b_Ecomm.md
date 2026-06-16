## DIAG-001b
# Task Spec: Diagnóstico de Funil
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           DIAG-001b
Versão:       1.1.0
Domínio:      Diagnóstico
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         2
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. As adaptações principais estão nas etapas do funil
> típico deste segmento e nas métricas de referência. O que não está explicitamente
> alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Quando os resultados pioram em uma operação de e-commerce, a tendência é olhar para a ponta visível — receita total, ROAS, número de pedidos — e atribuir a causa ao que mudou mais recentemente. Essa lógica raramente leva a uma ação corretiva precisa.

O problema quase sempre está em uma etapa específica do meio do funil. Em e-commerce com recorrência, o gap mais comum não está no topo — está entre a primeira e a segunda compra. A maioria das operações investe pesado em aquisição e quase nada em ativação pós-primeira compra. Um cliente que comprou uma vez e não voltou representa CAC desperdiçado.

**Esta task substitui "nossa receita caiu" por "nossa taxa de segunda compra em 90 dias caiu 22% para clientes adquiridos via Meta, a partir de fevereiro" — uma hipótese testável e uma decisão possível.**

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head de E-commerce, Head of Growth, Diretor de CRM |
| **Empresa** | E-commerce com recorrência — GMV R$5M–50M |
| **Momento** | Resultados pioraram mas não consegue isolar a causa; ticket médio caindo sem explicação |
| **Sinal de compra** | "A taxa de recompra caiu mas não sei em qual etapa" ou "investimos mais em aquisição e a receita não acompanhou" |

---

## 3. Escopo

### O que esta task faz

- Mapeia quantitativamente cada etapa do funil de e-commerce com recorrência — da visita ao cliente recorrente ativo
- Identifica qual etapa está abaixo do benchmark histórico ou do potencial estimado
- Quantifica o impacto financeiro de cada gap em receita mensal
- Entrega hipóteses priorizadas por probabilidade para cada gap identificado

**Funil típico de e-commerce com recorrência mapeado nesta task:**

```
Topo:         Visita → Cadastro
              (taxa típica: 2–5% de visitantes únicos)

Meio:         Cadastro → Primeira compra
              (taxa típica: 10–30% em 30 dias)

Conversão:    Primeira compra → Segunda compra
              (taxa típica: 30–50% em 90 dias)
              ← GAP MAIS COMUM: onde a maioria das operações perde valor

Retenção:     Segunda compra → Recorrente / Assinante
              (meta: ≥ 40% no ciclo da vertical)

Expansão:     Recorrente básico → Plano superior ou produto complementar
```

> **Gap mais comum em e-commerce com recorrência:**
> Entre a primeira e a segunda compra. A maioria das empresas investe muito
> no topo e quase nada na ativação pós-primeira compra — que é o momento
> mais determinante para o LTV de longo prazo.

**As três perguntas que o diagnóstico responde:**
1. **Onde está o vazamento?** Qual etapa específica está abaixo do esperado
2. **Qual é o custo do vazamento?** Impacto em receita mensal do gap identificado
3. **O que pode estar causando?** Hipóteses priorizadas baseadas nos padrões dos dados

### O que esta task **não** faz

- Não executa os testes das hipóteses levantadas (ver OPS-001)
- Não configura rastreamento ou resolve problemas de tracking
- Não produz análise de criativos ou copy

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para e-commerce

| Input | Descrição | Formato aceito |
|---|---|---|
| **Dados de GA4 ou analytics** | Sessões, cadastros, eventos de conversão por etapa | BigQuery export ou CSV |
| **Histórico de pedidos com customer_id** | Pedidos com data, valor e ID de cliente — mínimo 90 dias | VTEX export, CSV |
| **Dados de ESP (se disponível)** | Envios, aberturas e cliques por cliente no período | Klaviyo / RD Station export |
| **Dados de investimento em mídia** | Gasto por canal no período analisado | CSV, XLSX |
| **Definição das etapas do funil** | O que constitui cada etapa para este negócio | Formulário de onboarding |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Histórico de 12+ meses | Análise de sazonalidade impossibilitada |
| Segmentação por canal de aquisição | Impossibilita diagnóstico de funil por origem |
| Dados de clube/assinatura | Impossibilita mapeamento da etapa de conversão para recorrente |

### 4.3 Tratamento de dados pessoais (LGPD)

GA4 e dados de ESP são agregados por padrão. Histórico de pedidos: remover PII, manter `customer_id` anonimizado, datas e valores.

### 4.4 Formulário de onboarding

```
1. Quais são as etapas do seu funil, da primeira visita ao cliente recorrente?
2. Qual período você quer analisar? (mínimo 90 dias)
3. O que define um cliente "recorrente" para o seu negócio?
   (segunda compra em 90 dias / assinante do clube / X compras em 12 meses?)
4. Qual é a métrica que mais preocupa você agora?
   (taxa de recompra / churn de assinantes / ticket médio / receita total)
5. Quando você percebeu a queda? Algo mudou nessa época?
6. Você tem rastreamento configurado em todas as etapas?
   (cadastro no site, primeiro pedido, segundo pedido, assinatura)
```

---

## 5. Output Specification

### Entregável 1 — Mapa Quantitativo do Funil
**Formato:** PDF + visualização de funil
**Conteúdo:** taxa de conversão por etapa no período analisado vs. período de referência.

### Entregável 2 — Análise de Gaps e Impacto Financeiro
**Formato:** PDF + XLSX

| Etapa | Conversão atual | Conversão benchmark | Gap (pp) | Impacto financeiro mensal |
|---|---|---|---|---|
| Visita → Cadastro | X% | X% | -Xpp | R$ X |
| Cadastro → 1ª compra | X% | X% | -Xpp | R$ X |
| 1ª compra → 2ª compra (90d) | X% | X% | -Xpp | R$ X |
| 2ª compra → Recorrente/assinante | X% | X% | -Xpp | R$ X |

### Entregável 3 — Hipóteses Priorizadas
**Formato:** seção no PDF
**Conteúdo:** para cada gap significativo, 3 hipóteses priorizadas com evidência dos dados, experimento recomendado e esforço estimado.

Exemplos de hipóteses específicas de e-commerce:
- "A queda de 1ª → 2ª compra está concentrada em clientes adquiridos via Meta — hipótese: perfil de cliente do canal mudou após ajuste de campanha em fevereiro"
- "Taxa de recompra em 90 dias caiu para beleza mas não para pet — hipótese: problema de formulação ou packaging no lote mais recente"

### Entregável 4 — Relatório Executivo + Slide Deck
**Formato:** PDF (máx. 12 páginas) + 5 slides

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Todas as etapas do funil declaradas pelo cliente mapeadas quantitativamente
- [ ] Benchmark calculado para cada etapa (histórico ou estimado com metodologia declarada)
- [ ] Impacto financeiro em receita calculado para cada gap abaixo do benchmark
- [ ] Mínimo de 3 hipóteses priorizadas para o gap principal

### Critérios de conformidade e entrega
- [ ] Nenhum dado pessoal nos entregáveis
- [ ] Entregáveis via Google Drive
- [ ] Handoff com decisor de marketing/CRM presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding enviado
Dia 2    → Prazo para inputs

Dia 3–4  → Mapeamento e validação dos dados de funil (GA4 + VTEX + ESP)
Dia 5–6  → Cálculo de taxas de conversão por etapa e análise de gaps
Dia 7    → Quantificação de impacto financeiro em receita
Dia 8    → Formulação e priorização de hipóteses + slide deck
Dia 9    → Redação do relatório + revisão interna
Dia 10   → Envio + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Funil com até 5 etapas, GA4 + VTEX configurados, histórico 90+ dias | R$ [X] |
| **Complex** | Funil com 6+ etapas, dados de múltiplos sistemas, rastreamento parcial | R$ [1,4X] |
| **Custom** | Multi-vertical, múltiplas geografias, marketplace | Sob consulta |

---

## 9. Protocolos de Exceção

### 9.1 Alta proporção de guest checkout
Se a etapa de "cadastro → primeiro pedido" não puder ser mapeada por falta de identificação do cliente (guest checkout > 40%), o diagnóstico cobre apenas as etapas de sessão e comportamento agregado. Documentar limitação e recomendar incentivo de cadastro.

### 9.2 Rastreamento insuficiente em etapas críticas
Se a etapa de segunda compra ou assinatura não tiver rastreamento configurado, entregar análise das etapas disponíveis com recomendação explícita de instrumentação.

### 9.3 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
DIAG-001b (esta task)
    │
    ├──→ AQUIS-001: Lead Scoring              [se gap estiver na etapa cadastro → assinante]
    ├──→ MÍDIA-001: Atribuição de Mídia       [se gap estiver na etapa visita → cadastro]
    ├──→ RETEN-001: Churn Prediction          [se gap estiver na etapa 2ª compra → recorrente]
    └──→ OPS-001: Test & Learn Framework      [para testar hipóteses levantadas no diagnóstico]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: funil típico de recorrência (visita → recorrente), destaque para gap de 1ª → 2ª compra, input contract VTEX+ESP, hipóteses específicas de e-commerce, impacto em receita |
