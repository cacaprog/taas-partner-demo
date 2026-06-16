## IA-003 — Sistema de Qualificação Inteligente de Leads
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```yaml
task_id: IA-003
versao: 1.1.0
dominio: Aquisição / IA Conversacional
tier: IA (Sistema Entregável)
icp: E-commerce com recorrência (GMV R$5M–50M) — com clube/assinatura
status: active
prerequisito: AQUIS-001
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com clube ou assinatura que possuem fluxo estruturado de leads antes
> da conversão. Aplicar apenas quando existir esse fluxo — ver critério em §Escopo.
> O que não está explicitamente alterado segue o padrão da versão base.

---

### Problem Statement

> "Capturo leads interessados no clube, mas a maioria some sem assinar. Ninguém sabe em qual focar primeiro."

Em e-commerce com clube de assinatura que tem um passo de captura antes da conversão (lista de espera, trial, formulário de interesse), o bot de qualificação serve para identificar quem está pronto para assinar agora — e iniciar o engajamento adequado para cada perfil.

O roteiro para B2C de e-commerce é radicalmente diferente do B2B: não há MEDDIC, não há comitê de decisão. O que importa é entender se o cliente já conhece a marca, o que o motivou a se cadastrar, e se há urgência ou barreira de conversão.

> **Atenção:** esta task é aplicável apenas para e-commerce com fluxo estruturado de leads antes da assinatura. Se a conversão é direta (visitou → comprou), esta task não se aplica — recomendar AQUIS-002 ou MÍDIA-001.

---

### Comprador Ideal

| Critério | Perfil |
|---|---|
| **Segmento** | E-commerce com clube de assinatura e fluxo de leads estruturado |
| **Volume de leads** | 100+ leads/mês com ciclo de conversão > 7 dias |
| **Canal** | Formulário no site, lista de espera, trial gratuito |
| **Pré-requisito** | AQUIS-001 concluído (modelo de lead scoring para conversão em assinante) |
| **Sinal de compra** | "Tenho leads que chegam mas a taxa de conversão em assinante é baixa" |

---

### Escopo

**O sistema faz:**
- Fluxo conversacional adaptativo (chat no site, e-mail de boas-vindas, WhatsApp) para leads do clube
- Coleta de informações: se já é cliente, o que motivou o interesse, se há barreira de conversão
- Classificação automática do lead com base no modelo AQUIS-001 (hot / warm / nurture / suppress)
- Registro estruturado no ESP (Klaviyo / RD Station) com score e contexto da conversa
- Escalada de leads "hot" com notificação ao time de CRM
- Sequência de nutrição automática para leads "warm" e "nurture"

**O sistema não faz:**
- Conduzir venda consultiva (papel do time de CRM para leads de alto valor)
- Integrar canais não mapeados no onboarding
- Garantir conversão (qualifica e prioriza — a ativação é do time)

---

### Roteiro de Qualificação — Adaptado para B2C / Clube de Assinatura

```yaml
qualification_questions:

  - id: Q1
    question: >
      Olá! Que bom ter você aqui 😊 Antes de te contar tudo sobre o clube,
      me conta: você já comprou algo da gente antes ou é a primeira vez?
    type: single_choice
    options:
      - "Já comprei antes"
      - "Primeira vez — vim por indicação"
      - "Primeira vez — vi nas redes"
      - "Conheço a marca mas ainda não comprei"
    logic:
      "Já comprei antes":           add_signal: existing_customer   # Reconverter ex-cliente
      "Primeira vez — vim por indicação": add_signal: referral_lead # Preditor forte
      "Conheço a marca":            add_signal: brand_aware

  - id: Q2
    question: "O que te fez querer conhecer o clube hoje?"
    type: open_text
    intent_signals:
      high_intent:   ["presente", "desconto", "indicação de amiga", "quero experimentar", "preciso", "já quero"]
      medium_intent: ["curiosidade", "vi no instagram", "estava pesquisando", "gostei da ideia"]
      low_intent:    ["só olhando", "não sei ainda", "talvez"]

  - id: Q3
    question: "Tem algo que ainda te deixa em dúvida antes de assinar?"
    type: open_text
    intent_signals:
      barrier_price:    ["caro", "preço", "valor", "custa quanto"]
      barrier_product:  ["não sei se gosto", "quero ver antes", "qualidade"]
      barrier_delivery: ["prazo", "frete", "entrega"]
      no_barrier:       ["não", "nenhuma", "parece ótimo", "quero assinar"]
    # Resposta sem barreira declarada = lead hot
    # Barreira de preço = nurture com foco em valor
    # Barreira de produto = oferecer trial se disponível

  - id: Q4
    question: "Qual é o melhor jeito de te enviar mais informações?"
    type: single_choice
    options:
      - "E-mail"
      - "WhatsApp"
      - "Prefiro explorar por aqui mesmo"
    logic:
      "WhatsApp": add_signal: high_engagement_channel
```

**Regra especial — ex-cliente reconvertendo:**

```yaml
special_rules:
  existing_customer_reengagement:
    condition: customer_signal == existing_customer
    action: route_to_winback_sequence
    message: >
      Que saudade! Fico feliz que você voltou 😊
      Deixa eu te mostrar o que tem de novo desde a sua última compra.
    note: "Ex-cliente não é lead novo — acionar fluxo de win-back segmentado de RETEN-001"
```

---

### Output Specification

| # | Entregável | Formato | Conteúdo |
|---|---|---|---|
| 1 | **Sistema de qualificação em produção** | Bot conversacional (canal definido) + integração ESP | Roteiro B2C, scoring automático, registro no Klaviyo/RD Station e escalada |
| 2 | **Painel de leads qualificados** | Dashboard | Leads por faixa, taxa de conversão em assinante por faixa, principais barreiras identificadas, canal de origem dos hot leads |
| 3 | **Playbook de qualificação** | PDF + Google Docs | Roteiro, critérios de escalada, como o time deve tratar cada faixa e cada barreira |
| 4 | **Documentação técnica** | Markdown | Arquitetura, integrações (ESP), lógica de scoring, guia de ajuste de roteiro |
| 5 | **Handoff** | Sessão gravada + checklist | Treinamento do time de CRM, como interpretar o resumo do bot, como fazer override manual |

---

### Cronograma

| Semana | Atividades |
|---|---|
| **1** | Discovery: roteiro B2C, barreiras de conversão comuns, critérios de escalada, setup de integrações (Klaviyo / RD Station) |
| **2** | Desenvolvimento do bot, testes internos com leads simulados |
| **3** | Piloto com leads reais (supervisionado), ajustes de linguagem e critérios |
| **4** | Deploy pleno, painel, documentação, handoff |

---

### Precificação

| Modalidade | Valor | Inclui |
|---|---|---|
| **Setup** | R$ 7.900 | 4 semanas, 1 canal, integração com Klaviyo ou RD Station |
| **Setup Complex** | R$ 11.900 | Múltiplos canais, integração com WhatsApp Business, lógica de barreiras por categoria |
| **Retainer mensal** | R$ 1.900/mês | Monitoramento, ajustes de roteiro, atualização de critérios |

---

### Protocolos de Exceção

| Situação | Protocolo |
|---|---|
| Lead identificado como ex-cliente | Roteado automaticamente para fluxo de win-back de RETEN-001 — não tratado como lead novo |
| Lead não responde após 3 tentativas | Encaminhado para sequência passiva; removido da fila ativa |
| Barreira de produto (quer ver antes de assinar) | Oferecer trial se disponível; se não, encaminhar para sequência de conteúdo de produto |
| Falha na API do ESP | Conversa salva em log local; sincronização automática quando API restabelecer |

---

### Dependências e Fluxo

```
AQUIS-001 (pré-requisito obrigatório)
    └── IA-003 — Sistema de Qualificação Inteligente de Leads (versão E-commerce)
            ├── Alimenta: pipeline de assinantes com leads pré-qualificados
            └── Recomendado em seguida: DIAG-001b (análise de funil pós-qualificação)
```

---

### Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2025-06-01 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: roteiro B2C para clube de assinatura, detecção de barreiras de conversão, regra especial de ex-cliente, critério de aplicabilidade |
