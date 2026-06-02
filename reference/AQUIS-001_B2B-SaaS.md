## AQUIS-001
# Task Spec: Lead Scoring
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           AQUIS-001
Versão:       1.1.0
Domínio:      Aquisição
ICP:          B2B SaaS (ARR R$2M–20M)
Tier:         2
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> Substitui o documento base (v1.0.0) para este ICP. O que não está explicitamente alterado
> segue o padrão da versão base.

---

## 1. Problem Statement

> Em empresas B2B SaaS com operação de SDR ativa, o problema não é falta de leads — é que o pipeline está inflado com contatos que nunca vão fechar. O SDR passa 80% do tempo qualificando leads frios de inbound enquanto os leads quentes esperam horas para ser abordados.

O modelo de scoring existe para acabar com essa inversão. Mas em B2B SaaS, o score não pode ser baseado apenas em dados firmográficos ou comportamento genérico de e-mail. Os melhores preditores de conversão neste segmento são: comportamento no trial, cargo e senioridade do contato, firmográfico da empresa (porte, vertical, stack tecnológico) e sinais de urgência declarados.

**Esta task entrega:** um modelo preditivo que classifica cada novo lead por probabilidade de conversão, com os principais fatores que explicam a classificação e a abordagem recomendada — para que o SDR saiba não apenas que o lead é quente, mas por quê e como abordá-lo.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | Head of Sales, VP of Sales, Head of Growth, CMO |
| **Empresa** | B2B SaaS — ARR R$2M–20M, modelo Inbound + SDR/AE |
| **Volume de leads** | Mínimo 100 leads/mês, histórico de 12 meses no CRM |
| **Stack** | HubSpot ou Salesforce + ferramenta de e-mail marketing |
| **Ciclo de venda** | 2–8 semanas (SMB a Mid-Market) |
| **Sinal de compra** | SDR reclama de qualidade de leads; taxa de conversão MQL→SQL estagnada; pipeline inflado |

---

## 3. Escopo

### O que esta task faz

- Analisa o histórico de leads convertidos e não convertidos para identificar padrões de conversão específicos do negócio
- Constrói modelo preditivo que classifica leads em tiers de ação com SLAs sugeridos
- Para cada lead: score de propensão, tier de ação, principais fatores da classificação e abordagem recomendada baseada no perfil
- Entrega documentação de integração para importação do score no CRM (HubSpot ou Salesforce)

**Tiers de ação — calibrados para ciclo de venda B2B SaaS:**

| Tier | Score | SLA sugerido | Ação |
|---|---|---|---|
| Hot | ≥ 0.7 | Contato em até 2 horas | Abordagem direta do AE — proposta ou agendamento de demo |
| Warm | 0.4–0.7 | Contato em até 24 horas | Qualificação pelo SDR + nurture estruturado |
| Nurture | 0.2–0.4 | Fluxo automatizado | Sequência de conteúdo de fundo de funil sem custo do SDR |
| Suppress | < 0.2 | Nenhuma ação ativa | Fora do ICP — não alocar tempo de SDR |

> **Atenção ao ciclo de venda:** para Mid-Market (ciclo > 60 dias), o SDR deve usar o score como priorização — não como gatilho único de ação. Leads com ciclo longo exigem múltiplos touchpoints mesmo sendo "hot".

### O que esta task **não** faz

- Não executa a qualificação conversacional dos leads (ver IA-003)
- Não configura fluxos de automação no CRM ou ferramenta de marketing
- Não produz playbook de objeções ou scripts de vendas
- Não substitui processos de discovery — o modelo prioriza, não qualifica

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para B2B SaaS

| Campo                                      | Fonte                      | Formato | Observação                                                                   |
| ------------------------------------------ | -------------------------- | ------- | ---------------------------------------------------------------------------- |
| **Histórico de leads/contatos (12 meses)** | HubSpot / Salesforce       | CSV     | `contact_id`, `company_id`, `created_date`, `lead_source`, `lifecycle_stage` |
| **Histórico de deals (12 meses)**          | CRM                        | CSV     | `deal_id`, `contact_id`, `stage`, `amount`, `close_date`, `closed_won`       |
| **Dados de engajamento digital**           | HubSpot / Marketo / e-mail | CSV     | Páginas visitadas, e-mails abertos, formulários preenchidos, demos agendadas |
| **Dados firmográficos**                    | CRM + enriquecimento       | CSV     | Empresa, cargo, setor, porte (número de funcionários ou faturamento)         |
| **Definição de conversão**                 | Formulário de onboarding   | —       | Ver §4.4                                                                     |

### 4.2 Inputs desejáveis

| Campo                                 | Por que agrega                                                              |
| ------------------------------------- | --------------------------------------------------------------------------- |
| Dados de trial (se houver self-serve) | Comportamento no trial é o preditor mais forte de conversão em SaaS         |
| Intent data (G2, Bombora)             | Sinais de intenção de compra de terceiros — alto impacto se disponível      |
| LinkedIn URL do contato               | Enriquecimento de cargo e senioridade                                       |
| Notas de qualificação do SDR          | Respostas às perguntas de BANT — frequentemente fora de campos estruturados |

### 4.3 Definição de conversão para B2B SaaS

```
Conversão primária (recomendada):
  "Lead se tornou cliente pagante" (MRR > 0 no CRM)
  Janela de observação: 90 dias após a entrada do lead

Conversão secundária (usar se volume de conversão primária for < 100 registros):
  "Lead virou oportunidade qualificada" (SQL no pipeline)
  Janela: 30 dias

Atenção ao ciclo de venda:
  Ciclo < 30 dias (SMB, self-serve): usar conversão primária diretamente
  Ciclo > 60 dias (Mid-Market):       avaliar conversão secundária como proxy
  Ciclo > 90 dias (Enterprise):       lead scoring tradicional perde poder
                                       — considerar account scoring em vez de contact scoring
```

### 4.4 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail pessoal, CPF, telefone pessoal
- **Manter:** cargo, empresa, setor, porte, fonte do lead, comportamento agregado, nome do contato (necessário para o SDR — não remover do score file operacional)
- **Substituir:** `lead_id` por hash SHA-256 em versões analíticas dos dados

### 4.5 Formulário de onboarding

```
1. Como você define um lead "convertido" no seu processo comercial?
   (cliente pagante com MRR > 0 / SQL no pipeline / demo realizada?)
2. Qual CRM você usa? HubSpot ou Salesforce — os campos de lifecycle stage estão configurados?
3. Qual é o volume médio mensal de leads novos e qual a taxa de conversão atual?
4. Você oferece trial ou demo como parte do processo? Tem dados de comportamento no trial?
5. Qual é o maior gargalo atual: volume de leads, qualidade ou velocidade de abordagem do SDR?
6. Há algum vertical ou cargo que você sabe que converte melhor — mas que não está sendo priorizado?
```

---

## 5. Output Specification

### Entregável 1 — Modelo de Lead Scoring
**Formato:** modelo serializado (.pkl) + score file (.csv)

**Score file — colunas padrão + adaptações B2B SaaS:**

| Coluna                 | Descrição                                                                       |
| ---------------------- | ------------------------------------------------------------------------------- |
| lead_id                | ID anonimizado                                                                  |
| company_name           | Nome da empresa                                                                 |
| contact_name           | Nome do contato                                                                 |
| contact_title          | Cargo (para personalização da abordagem)                                        |
| company_size           | Faixa de tamanho (SMB / Mid-Market)                                             |
| vertical               | Setor da empresa                                                                |
| conversion_probability | Probabilidade de conversão (0.0–1.0)                                            |
| action_tier            | hot / warm / nurture / suppress                                                 |
| top_factor_1           | Principal fator do score (ex: "Visitou página de preços 3x nos últimos 7 dias") |
| top_factor_2           | Segundo fator                                                                   |
| top_factor_3           | Terceiro fator                                                                  |
| demo_requested         | Flag: já pediu demo? (se sim, tier automático ≥ warm)                           |
| days_in_crm            | Quanto tempo está no CRM sem avançar (sinal de esfriamento)                     |
| recommended_approach   | Sugestão de abordagem (ex: "Focado em fintech — mencionar case da Empresa X")   |
| suggested_sla          | Prazo sugerido para primeiro contato                                            |
| score_date             | Data de geração                                                                 |

### Entregável 2 — Análise de Features de Conversão
**Formato:** PDF (máx. 10 páginas)
**Conteúdo:**
- Top 10 features que mais predizem conversão neste negócio específico
- Perfil do lead ideal (ICP analítico) derivado do modelo: cargo, porte de empresa, verticais, comportamento digital pré-conversão
- Comparação entre os critérios atuais de MQL e os critérios que os dados revelam
- Mapa de features por categoria: firmográfico, perfil do contato, comportamento digital, sinais de urgência

### Entregável 3 — Documentação de Integração
**Formato:** PDF técnico
**Conteúdo:** como importar o score file no HubSpot ou Salesforce do cliente, mapeamento de campos, configuração de views de priorização para o SDR, frequência de atualização recomendada.

### Entregável 4 — Relatório Executivo
**Formato:** PDF (máx. 10 páginas)
**Conteúdo:**
- Performance do modelo (AUC-ROC, Precision@20%) com interpretação executiva
- Gap de conversão atual vs. potencial com lead scoring implementado
- Estimativa de MRR adicional com mesma base de leads e mesmo time de SDR
- Impacto esperado na taxa de conversão MQL→SQL e SQL→Fechado

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos — calibrados para B2B SaaS

| Critério      | Threshold                | Justificativa                                                         |
| ------------- | ------------------------ | --------------------------------------------------------------------- |
| AUC-ROC       | ≥ 0.72                   | Dados firmográficos tendem a aumentar separabilidade em SaaS          |
| Precision@20% | ≥ 0.60                   | Volume menor de conversões — exigir mais dos top 20%                  |
| Lift@20%      | ≥ 2.0                    | Top 20% deve converter pelo menos 2x mais que a média                 |
| Calibração    | Hosmer-Lemeshow p > 0.05 | Probabilidades calibradas são críticas para o SDR interpretar o score |

> **Atenção ao desbalanceamento:** a taxa de conversão típica em B2B SaaS é de 2–8% (leads → clientes). Desbalanceamento severo — sempre usar `class_weight='balanced'`. Se a base de leads convertidos for < 100 registros, não há volume para modelagem confiável: recomendar scoring por regras derivado dos critérios de ICP, documentar limitação e propor re-análise em 6 meses.

### Critérios de conformidade
- [ ] Nenhum dado pessoal sensível nos entregáveis analíticos
- [ ] Score file operacional (para o SDR) pode conter nome e cargo — score file analítico usa apenas lead_id anonimizado

### Critérios de entrega
- [ ] Score file em formato compatível com CRM do cliente (HubSpot ou Salesforce)
- [ ] Handoff com head de vendas e/ou head de SDR presente
- [ ] Gravação enviada em até 24h
- [ ] Documentação de integração testada com um CRM real do cliente (não apenas teórica)

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento confirmado
Dia 1    → Onboarding enviado
Dia 2    → Prazo para inputs

Dia 3–4  → EDA + análise de features disponíveis (firmográfico, comportamento, engajamento)
Dia 5–6  → Feature engineering por categoria + modelagem com validação de desbalanceamento
Dia 7    → Acceptance Gate + geração do score file com colunas SaaS
Dia 8    → Análise de features + documentação de integração (HubSpot / Salesforce)
Dia 9    → Relatório executivo em linguagem de pipeline e MRR + revisão interna
Dia 10   → Envio dos entregáveis + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Volume ≤ 500 leads/mês, HubSpot ou Salesforce operacional com histórico limpo | R$ [X] |
| **Complex** | Volume 500–2.000 leads/mês, múltiplas fontes, dados firmográficos fragmentados | R$ [1,4X] |
| **Custom** | Volume > 2.000 leads/mês, ciclo Enterprise (> 90 dias), account scoring | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega.

**Re-scoring:** recomendado a cada 6 meses ou após mudança significativa de ICP, pricing ou posicionamento.

---

## 9. Protocolos de Exceção

### 9.1 Base de conversão insuficiente (< 100 leads convertidos)
Comunicar o cliente antes de iniciar. Oferecer: (a) scoring por regras baseado nos critérios de ICP declarados (sem ML), com entrega de documentação de regras e thresholds; ou (b) aguardar acúmulo de dados por mais 3–6 meses.

### 9.2 Ciclo de venda > 90 dias (Enterprise)
Lead scoring individual perde poder preditivo. Recomendar migração para account scoring (scoring da empresa, não do contato) e adequar o escopo da task.

### 9.3 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
AQUIS-001 (esta task)
    │
    ├──→ IA-003: Sistema de Qualificação Inteligente de Leads  [qualificação automática antes do SDR]
    ├──→ DIAG-001b: Diagnóstico de Funil                      [se conversão total não melhora após scoring]
    └──→ AQUIS-002: Cohort Analysis por Canal                 [cruzar qualidade de lead com canal de origem]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: definição de conversão, input contract, feature engineering por categoria, acceptance gate calibrado, score file com colunas SaaS |
