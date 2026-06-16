## AQUIS-001
# Task Spec: Lead Scoring
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           AQUIS-001
Versão:       1.1.0
Domínio:      Aquisição
ICP:          E-commerce com recorrência (GMV R$5M–50M) — com clube/assinatura
Tier:         2
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. Substitui o documento base (v1.0.0) para este ICP.
> **Atenção:** esta task é menos central para e-commerce puro. Aplicar apenas quando
> existir um fluxo estruturado de leads antes da conversão em assinante.
> O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Em e-commerce com clube de assinatura, existe uma etapa frequentemente negligenciada: o intervalo entre o cadastro do lead (lista de espera, trial, degustação, formulário de interesse) e a primeira assinatura. Esse intervalo pode durar dias ou semanas — e nele, nenhuma priorização acontece.

**Esta task só faz sentido para e-commerce que tem esse fluxo de leads antes da conversão.** Se a conversão é direta (visitou a loja → comprou), recomendar AQUIS-002 ou MÍDIA-001 em vez desta task.

Quando o fluxo existe, o problema é o mesmo de qualquer operação com leads: todos chegam iguais, ninguém sabe em qual investir atenção primeiro, e os mais propensos a assinar esperam tanto quanto os que nunca vão converter.

---

## 2. Quando faz sentido para e-commerce

```
Faz sentido se:
  - O cliente tem fluxo de leads antes da assinatura do clube
    (ex: cadastro para lista de espera, trial gratuito, sessão de degustação)
  - Tem landing pages com formulários que capturam intenção antes da compra
  - O ciclo "lead → primeira assinatura" dura mais de 7 dias

Não faz sentido se:
  - A conversão é direta (visitou a loja → comprou) sem etapa de lead
  - O ticket médio é baixo e a decisão é impulsiva
  → Neste caso, recomendar AQUIS-002 ou MÍDIA-001 em vez de AQUIS-001
```

---

## 3. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | Head de E-commerce, CMO, Gestor de CRM/Retenção |
| **Empresa** | E-commerce com clube de assinatura e fluxo de leads estruturado |
| **Volume de leads** | Mínimo 100 leads/mês com ciclo de conversão > 7 dias |
| **Histórico** | Mínimo 6 meses de dados de leads e conversão |
| **Sinal de compra** | "Tenho muitos leads mas quase ninguém converte para assinante" |

---

## 4. Escopo

### O que esta task faz

- Analisa o histórico de leads que converteram em assinantes vs. os que não converteram
- Constrói modelo preditivo que classifica cada lead por probabilidade de assinar
- Para cada lead: score de propensão, tier de ação e os principais fatores da classificação
- Entrega documentação de integração para o ESP (Klaviyo, RD Station) ou CRM do cliente

### O que esta task **não** faz

- Não executa a qualificação conversacional dos leads (ver IA-003)
- Não configura fluxos de automação no ESP
- Não substitui processos de discovery — o modelo prioriza, não qualifica

---

## 5. Input Contract

### 5.1 Inputs obrigatórios

| Input | Descrição | Formato aceito |
|---|---|---|
| **Histórico de leads com desfecho** | Leads com data de entrada, origem e status final (assinou / não assinou) — mínimo 6 meses | CSV, export de ESP ou CRM |
| **Dados comportamentais do lead** | Páginas visitadas, e-mails abertos, formulários preenchidos antes da conversão | CSV, export de ESP |
| **Definição de conversão** | O que constitui "lead convertido" (primeira assinatura, primeiro pedido do clube, etc.) | Formulário de onboarding |

### 5.2 Inputs desejáveis

| Input | Por que agrega |
|---|---|
| Promoção ou cupom usado no cadastro | Leads com cupom têm propensão diferente de conversão |
| Fonte de indicação | Leads indicados por assinantes existentes são os melhores preditores |
| Dispositivo do cadastro | Mobile vs. desktop tem comportamento de conversão diferente |
| Trial completado | Se houver trial, completar ou não é o preditor mais forte |

### 5.3 Feature engineering específico para clube/assinatura em e-commerce

```
Features de comportamento pré-conversão:
  - trial_completed:          completou o período de trial? (preditor mais forte se houver trial)
  - n_products_viewed:        número de produtos visualizados antes do formulário
  - visited_subscription_page: visitou a página do clube?
  - coupon_code_used:         leads com cupom têm propensão diferente
  - referral_source:          veio de indicação de assinante existente? (preditor forte)
  - device_type:              mobile vs. desktop (comportamento de conversão diferente)
  - email_opens_before_conv:  número de e-mails abertos antes de converter ou sair
  - days_since_signup:        quanto tempo na base sem converter (esfriamento)
```

### 5.4 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail pessoal, CPF, telefone, nome completo
- **Manter:** cargo (se B2C com clube profissional), canal de origem, comportamento agregado
- **Substituir:** `lead_id` por hash SHA-256 em versões analíticas

### 5.5 Formulário de onboarding

```
1. Como você define um lead "convertido" no seu processo de assinatura?
2. Qual ESP você usa? Os eventos de e-mail estão conectados ao lead_id?
3. Qual é o volume médio mensal de novos leads e qual a taxa de conversão atual?
4. Você tem trial ou degustação? Se sim, tem dados de comportamento no trial?
5. Leads chegam via quais canais? (Instagram, Google, indicação, evento?)
6. Qual é o maior gargalo: volume de leads, qualidade ou velocidade de abordagem?
```

---

## 6. Output Specification

### Entregável 1 — Modelo de Lead Scoring
**Formato:** modelo serializado (.pkl) + score file (.csv)

**Score file:**

| Coluna | Descrição |
|---|---|
| lead_id | ID anonimizado |
| conversion_probability | Probabilidade de assinar (0.0–1.0) |
| action_tier | hot / warm / nurture / suppress |
| top_factor_1 | Principal fator do score (ex: "Visitou página do clube 3x") |
| top_factor_2 | Segundo fator |
| top_factor_3 | Terceiro fator |
| referral_flag | Flag: veio de indicação de assinante? |
| trial_completed | Flag: completou o trial? |
| days_in_base | Tempo na base sem converter |
| suggested_sla | Prazo sugerido para próximo contato |
| score_date | Data de geração |

### Entregável 2 — Análise de Features de Conversão
**Formato:** PDF (máx. 10 páginas)
**Conteúdo:**
- Top 10 features que mais predizem conversão em assinante para este clube
- Perfil do lead ideal derivado do modelo
- Comparação entre a intuição atual da equipe e o que os dados revelam

### Entregável 3 — Documentação de Integração
**Formato:** PDF técnico
**Conteúdo:** como importar o score file no ESP (Klaviyo / RD Station) ou CRM do cliente, mapeamento de campos, frequência de atualização recomendada.

### Entregável 4 — Relatório Executivo
**Formato:** PDF (máx. 10 páginas)

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 7. Acceptance Criteria

### Critérios técnicos
- [ ] AUC-ROC ≥ 0.70
- [ ] Precision@20% ≥ 0.60
- [ ] 100% dos leads do período pontuados

### Critérios de conformidade
- [ ] Nenhum dado pessoal identificável nos entregáveis analíticos

### Critérios de entrega
- [ ] Score file em formato compatível com ESP do cliente (Klaviyo / RD Station)
- [ ] Handoff com responsável pelo clube/assinatura presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 8. Cronograma padrão

```
Dia 0    → Contrato + pagamento confirmado
Dia 1    → Onboarding enviado
Dia 2    → Prazo para inputs

Dia 3–4  → EDA + análise de features disponíveis
Dia 5–6  → Feature engineering + modelagem
Dia 7    → Acceptance Gate + geração do score file
Dia 8    → Análise de features + documentação de integração (Klaviyo / RD Station)
Dia 9    → Relatório executivo + revisão interna
Dia 10   → Envio dos entregáveis + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 9. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Volume ≤ 500 leads/mês, ESP com histórico limpo, ciclo < 30 dias | R$ [X] |
| **Complex** | Volume 500–2.000 leads/mês, múltiplas origens, dados fragmentados | R$ [1,4X] |
| **Custom** | Volume > 2.000 leads/mês, múltiplos clubes ou categorias de assinatura | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega.

---

## 10. Protocolos de Exceção

### 10.1 Base de conversão insuficiente (< 100 assinantes convertidos)
Comunicar antes de iniciar. Oferecer: (a) scoring por regras baseado nos critérios de comportamento observáveis, ou (b) aguardar acúmulo de dados por mais 3–6 meses.

### 10.2 Fluxo de lead ausente ou conversão direta
Se o ciclo for direto (visitou → comprou sem etapa de lead), recomendar migração para AQUIS-002 ou MÍDIA-001 como alternativa mais adequada para este ICP.

### 10.3 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 11. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
AQUIS-001 (esta task)
    │
    ├──→ IA-003: Sistema de Qualificação Inteligente de Leads  [qualificação automática de leads do clube]
    ├──→ DIAG-001b: Diagnóstico de Funil                      [se conversão total não melhora após scoring]
    └──→ AQUIS-002: Cohort Analysis por Canal                 [cruzar qualidade de lead com canal de origem]
```

---

## 12. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: critério de aplicabilidade (fluxo de leads para clube), feature engineering específico de assinatura B2C, integração com Klaviyo/RD Station |
