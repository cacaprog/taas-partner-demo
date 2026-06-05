## IA-003 — Sistema de Qualificação Inteligente de Leads
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```yaml
task_id: IA-003
versao: 1.1.0
dominio: Aquisição / IA Conversacional
tier: IA (Sistema Entregável)
icp: B2B SaaS (ARR R$2M–20M)
status: active
prerequisito: AQUIS-001
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> Substitui o documento base (v1.0.0) para este ICP. O que não está explicitamente alterado
> segue o padrão da versão base.

---

### Problem Statement

> "O SDR gasta 80% do tempo em leads que nunca vão fechar. E os leads quentes esperam horas para ser atendidos enquanto isso."

Em B2B SaaS com operação de inbound, o problema não é volume de leads — é que todos chegam sem triagem. O bot de qualificação existe para fazer a triagem inicial antes do SDR entrar em cena: coletar firmográfico, entender a dor, medir urgência e seniority do contato — e escalar imediatamente os leads que precisam de atenção humana agora.

Para leads Enterprise, a regra é diferente: o bot não qualifica — escala diretamente para o AE. Complexidade Enterprise não cabe em qualificação automatizada.

---

### Comprador Ideal

| Critério | Perfil |
|---|---|
| **Segmento** | B2B SaaS com modelo Inbound + SDR/AE |
| **Volume de leads** | 50+ leads/mês (abaixo disso, o ROI não fecha) |
| **Canal** | Formulário no site, chat widget, WhatsApp Business ou e-mail de entrada |
| **Pré-requisito** | AQUIS-001 concluído (modelo de lead scoring + definição de ICP validada) |
| **Sinal de compra** | "SDR gasta 80% do tempo em leads que não vão fechar" ou "lead quente espera horas" |

---

### Escopo

**O sistema faz:**
- Fluxo conversacional adaptativo (chat, WhatsApp, e-mail) baseado na estrutura MEDDIC simplificada para qualificação de novos leads
- Coleta de dados estruturados: empresa, cargo, porte, dor principal, urgência, processo de decisão
- Classificação automática do lead com base no modelo AQUIS-001 (hot / warm / nurture / suppress)
- Escalada imediata de leads Enterprise para AE sênior — sem tentar fechar pelo bot
- Registro estruturado no CRM (HubSpot / Salesforce) com score, perfil e contexto da conversa
- Escalada automática de leads "hot" para o time de vendas com resumo da conversa
- Sequência de nutrição automatizada para leads "warm" e "nurture"
- Painel de pipeline qualificado com métricas específicas de B2B SaaS

**O sistema não faz:**
- Conduzir demo ou apresentação de produto (papel do vendedor humano)
- Qualificar contas Enterprise — elas são escaladas imediatamente para AE
- Substituir o julgamento do AE na negociação
- Integrar canais não mapeados no onboarding
- Garantir conversão (qualifica e prioriza — a venda é humana)

---

### Input Contract

**Obrigatórios:**
- Modelo de lead scoring AQUIS-001 (critérios de classificação e thresholds por tier)
- Definição de ICP validada: vertical, porte, cargo
- Acesso de API ao CRM (escrita) — HubSpot ou Salesforce
- Canal de entrada definido (formulário / WhatsApp Business API / chat widget)
- Roteiro de qualificação aprovado com estrutura MEDDIC adaptada (ver §Roteiro abaixo)

**Desejáveis:**
- Histórico de conversas de qualificação anteriores (calibra tom e linguagem)
- Integração com calendário do AE (para agendamento automático de demos com leads hot)
- Definição de threshold Enterprise (ex: empresa > 200 funcionários = escalada imediata)

**LGPD:**
- Consentimento explícito coletado no início da conversa
- Dados não compartilhados com terceiros
- Direito de exclusão: lead pode solicitar remoção a qualquer momento

---

### Roteiro de Qualificação — MEDDIC Simplificado para B2B SaaS

O roteiro segue uma estrutura MEDDIC simplificada: Metrics (dor e impacto), Economic Buyer (decisor), Decision Criteria (urgência e processo), Identify Pain, Champion. Adaptado para ser conversacional, não um interrogatório.

```yaml
qualification_questions:

  - id: Q1
    question: >
      Para começar: qual é o principal problema que você está tentando resolver
      com uma solução como a nossa?
    type: open_text
    intent_signals:
      high_intent: ["urgente", "perdendo", "custa", "não funciona", "preciso", "deadline"]
      medium_intent: ["estou avaliando", "pesquisando opções", "gostaria de entender"]

  - id: Q2
    question: "Qual é o porte da sua empresa? (número aproximado de funcionários)"
    type: single_choice
    options: ["Menos de 10", "10 a 50", "50 a 200", "200 a 500", "Mais de 500"]
    logic:
      "Menos de 10":  add_signal: smb_small
      "10 a 50":      add_signal: smb
      "50 a 200":     add_signal: mid_market_low
      "200 a 500":    add_signal: mid_market
      "Mais de 500":  escalate_immediately  # → Regra Enterprise

  - id: Q3
    question: "Você está avaliando outras soluções além da nossa?"
    type: single_choice
    options:
      - "Sim, estou comparando opções"
      - "Vocês são minha primeira pesquisa"
      - "Já testei outras e não funcionou"
    logic:
      "Sim, estou comparando opções":      add_signal: active_evaluation  # Ciclo mais curto
      "Já testei outras e não funcionou":  add_signal: high_pain          # Dor comprovada

  - id: Q4
    question: "Você é a pessoa que toma a decisão de contratar ou há outras pessoas envolvidas?"
    type: single_choice
    options:
      - "Sou eu"
      - "Preciso envolver meu gestor/diretor"
      - "Há um comitê de aprovação"
    logic:
      "Sou eu":                         add_signal: single_decision_maker
      "Preciso envolver meu gestor":    add_signal: champion_not_buyer
      "Há um comitê":                   add_signal: committee_buy

  - id: Q5
    question: "Você tem um prazo para implementar uma solução?"
    type: single_choice
    options:
      - "Sim, nos próximos 30 dias"
      - "Em 1 a 3 meses"
      - "Ainda não definido"
    logic:
      "Sim, nos próximos 30 dias":  add_signal: urgency_critical
      "Em 1 a 3 meses":            add_signal: urgency_medium
```

**Regra especial — Enterprise (> 200 ou > 500 funcionários, conforme ICP do cliente):**

```yaml
special_rules:
  enterprise_immediate_escalation:
    condition: company_size_signal == enterprise
    action: escalate_immediately
    message: >
      Ótimo! Pelo tamanho da sua empresa, o melhor próximo passo é conversar
      diretamente com um de nossos especialistas. Posso conectar você agora?
    note: "Enterprise nunca fica no bot — sempre escalada imediata para AE sênior"
```

---

### Output Specification

| #   | Entregável                              | Formato                                              | Conteúdo                                                                                                                                                 |
| --- | --------------------------------------- | ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | **Sistema de qualificação em produção** | Bot conversacional (canal definido) + integração CRM | Fluxo MEDDIC adaptado, scoring automático, registro e escalada                                                                                           |
| 2   | **Painel de pipeline qualificado**      | Dashboard                                            | Leads qualificados por faixa, taxa de escalada Enterprise, tempo médio de qualificação, pipeline gerado (MRR estimado), taxa de qualificação bot vs. SDR |
| 3   | **Playbook de qualificação**            | PDF + Google Docs                                    | Roteiro MEDDIC, critérios de escalada por segmento (SMB / Mid-Market / Enterprise), como o time deve tratar cada faixa                                   |
| 4   | **Documentação técnica**                | Markdown                                             | Arquitetura, integrações (HubSpot/Salesforce), lógica de scoring, guia de ajuste de roteiro                                                              |
| 5   | **Handoff**                             | Sessão gravada + checklist                           | Treinamento do time de vendas, como interpretar o resumo do bot, como fazer override manual                                                              |

**Métricas específicas do painel para B2B SaaS:**
- Distribuição de leads qualificados por segmento (SMB / Mid-Market / Enterprise)
- Taxa de escalada imediata (Enterprise) vs. sequência automatizada
- Tempo médio entre qualificação e primeiro contato humano (SLA do time de vendas)
- Pipeline gerado: MRR estimado dos leads qualificados que avançaram para oportunidade
- Taxa de qualificação pelo bot vs. pelo SDR (comparativo de qualidade downstream)

---

### Cronograma

| Semana | Atividades |
|---|---|
| **1** | Discovery: roteiro MEDDIC adaptado, ICP, critérios de escalada por segmento, setup de integrações (HubSpot / Salesforce) |
| **2** | Desenvolvimento do bot, testes internos com leads simulados por segmento (SMB, Mid-Market, Enterprise) |
| **3** | Piloto com leads reais (supervisionado), ajustes de linguagem, calibração de critérios de escalada |
| **4** | Deploy pleno, painel com métricas SaaS, documentação, handoff |

---

### Precificação

| Modalidade | Valor | Inclui |
|---|---|---|
| **Setup** | R$ 7.900 | 4 semanas, 1 canal, integração com HubSpot ou Salesforce |
| **Setup Complex** | R$ 11.900 | Múltiplos canais, integração com calendário do AE, lógica diferenciada por segmento |
| **Retainer mensal** | R$ 1.900/mês | Monitoramento, ajustes de roteiro, atualização de critérios de scoring |

---

### Protocolos de Exceção

| Situação | Protocolo |
|---|---|
| Lead Enterprise identificado em qualquer ponto do fluxo | Escalada imediata para AE sênior, independente do estágio do roteiro |
| Lead não responde após 3 tentativas | Encaminhado para sequência de e-mail passivo; removido da fila ativa |
| Lead com perfil ambíguo (segmento indefinido) | Classificado como "warm", escalada manual para SDR com flag de revisão |
| Falha na API do CRM | Conversa salva em log local; sincronização automática quando API restabelecer |
| Lead demonstra urgência crítica fora do horário comercial | Escalada imediata via notificação push/e-mail para responsável de plantão |
| Taxa de escalada Enterprise > 30% do total | Revisar threshold de porte com o cliente — pode indicar que o ICP mudou |

---

### Dependências e Fluxo

```
AQUIS-001 (pré-requisito obrigatório)
    └── IA-003 — Sistema de Qualificação Inteligente de Leads
            ├── Alimenta: pipeline de vendas com leads pré-qualificados por segmento
            └── Recomendado em seguida: DIAG-001b (análise de funil pós-qualificação)
```

---

### Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2025-06-01 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: roteiro MEDDIC simplificado, regra Enterprise, métricas de painel SaaS |
