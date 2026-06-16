## IA-001 — Agente de Monitoramento de Churn
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```yaml
task_id: IA-001
versao: 1.1.0
dominio: Retenção / IA Operacional
tier: IA (Sistema Entregável)
icp: B2B SaaS (ARR R$2M–20M)
status: active
prerequisito: RETEN-001
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> As adaptações principais estão na lógica de intervenção por segmento de conta e no
> tratamento diferenciado para Mid-Market e Enterprise. O que não está explicitamente
> alterado segue o padrão da versão base.

---

### Problem Statement

> "Eu tenho o modelo de churn, mas o CS não age a tempo. Quando o CS percebe o risco, o cliente já está saindo — ou a renovação já foi perdida."

Em B2B SaaS, o modelo de churn entrega o score — mas a operação tem uma camada adicional de complexidade: o contato deve ser humano para contas Mid-Market e Enterprise (e-mail automático gera atrito), a urgência depende da data de renovação, e o CS owner precisa saber exatamente qual ação tomar — não apenas que a conta está em risco.

Este agente transforma o score de churn em tarefa de CRM com contexto completo, routing por CS owner, e lógica de escalada diferenciada por segmento de conta.

---

### Comprador Ideal

| Critério | Perfil |
|---|---|
| **Segmento** | B2B SaaS com base de contas ativa e operação de CS estruturada |
| **Base ativa** | 200+ contas ativas |
| **CRM** | HubSpot ou Salesforce com campo de CS owner por conta |
| **Pré-requisito obrigatório** | Task RETEN-001 concluída (score file adaptado para SaaS em produção) |
| **Sinal de compra** | "Temos o modelo, mas o CS não executa a tempo" ou "não sabemos priorizar qual conta chamar primeiro" |

---

### Escopo

**O sistema faz:**
- Lê o score file gerado por RETEN-001 (versão B2B SaaS) em cadência semanal
- Classifica contas em faixas de intervenção com lógica adaptada para SaaS: combina score de churn, data de renovação, tendência de DAU e segmento da conta
- Cria tarefas no CRM (HubSpot/Salesforce) com nota estruturada por conta — routing para o CS owner responsável
- Para contas SMB com risco médio: pode disparar sequência de e-mail de feature adoption
- Para contas Mid-Market e Enterprise: nunca dispara e-mail automático — apenas tarefa humana no CRM
- Gera painel de acompanhamento semanal: intervenções criadas, respostas, contas resgatadas estimadas

**O sistema não faz:**
- Contato telefônico ou de voz
- Substituir o julgamento do CS para contas de alto valor — escala com contexto, não resolve
- Redesenhar a estratégia de retenção (isso é escopo de RETEN-001)
- Garantir entregabilidade de e-mail para automações SMB

---

### Input Contract

**Obrigatórios:**
- Score file RETEN-001 (versão SaaS) atualizado semanalmente — incluindo `days_until_renewal`, `dau_trend`, `account_segment`, `cs_owner`, `recommended_action`
- Acesso de API ao CRM (escrita) — HubSpot ou Salesforce
- Templates de nota de CRM por faixa de risco e segmento de conta (co-criados na Semana 1)
- Definição de "conta de alto valor" para escalada ao CS Manager (ex: MRR > R$2.000)
- Definição de threshold Enterprise para no-automation (ex: contas com > 200 funcionários)

**Desejáveis:**
- Histórico de interações no CRM (último QBR, última nota do CS, tickets abertos)
- Webhook de renovação/cancelamento do Stripe/RecorrePay (para atualização em tempo real)
- Integração com calendário do CS (para sugestão de slot de QBR urgente)

**LGPD:**
- Dados pessoais processados apenas para fins de retenção — não compartilhados com terceiros
- Logs de intervenção retidos por 12 meses e deletados sob solicitação

---

### Lógica de Intervenção — Específica para B2B SaaS

```yaml
tiers:
  critical:
    # SaaS: combinar score alto COM renovação próxima OU DAU em queda
    condition_override: >
      (score >= 0.72 AND days_until_renewal <= 60) OR
      (score >= 0.60 AND dau_trend == 'declining' AND days_until_renewal <= 90)
    action_override:
      - type: crm_task
        priority: critical
        due_hours: 4
        assigned_to: cs_owner
        note_template: churn_risk_saas_critical
        # Nota inclui: score, days_until_renewal, top_risk_signals, dau_trend, mrr

  high:
    action_override:
      - type: crm_task
        priority: high
        due_hours: 24
        assigned_to: cs_owner
        note_template: churn_risk_saas_high
      # NÃO disparar e-mail automatizado para contas Mid-Market e Enterprise

special_rules:
  enterprise_no_automation:
    condition: account_segment == enterprise
    action: crm_task_only
    bypass_automation: true
    escalate_to: cs_manager
    note: "Enterprise: apenas contato humano. CS Manager notificado."

  renewal_window_critical:
    # Qualquer conta com renovação em < 30 dias e score > 0.40 é crítica
    condition: days_until_renewal <= 30 AND score >= 0.40
    action: escalate_immediately
    note: "Renovação iminente com risco — não esperar ciclo semanal"

  usage_drop_signal:
    # Queda brusca de uso é sinal de risco imediato, independente do score
    condition: dau_change_30d <= -0.50   # DAU caiu 50%+ em 30 dias
    add_tier: high
    note: "Queda de uso de 50%+ — intervenção imediata mesmo sem score alto"

  no_automation_mid_market:
    # Mid-Market: e-mail automatizado apenas se CS não entra em contato em 48h
    condition: account_segment == mid_market AND action_tier == high
    action_delay_hours: 48
    note: "Aguardar contato humano por 48h antes de automatizar"
```

---

### Template de Nota de CRM para CS (Gerado Automaticamente)

```
⚠️ RISCO DE CHURN — Score: {score} | Renovação em: {days_until_renewal} dias

Sinais detectados:
  {top_risk_signal_1}
  {top_risk_signal_2}
  {top_risk_signal_3}

Dados da conta:
  MRR: R$ {mrr} | Segmento: {account_segment} | Tenure: {months_as_customer} meses
  DAU (30d): {dau_avg_last_30d} ({dau_trend})
  Último QBR: {days_since_last_qbr} dias atrás
  Tickets abertos: {n_open_tickets}

Ação recomendada: {recommended_action}
Prazo: {sla_due_at}
```

---

### Output Specification

| # | Entregável | Formato | Conteúdo |
|---|---|---|---|
| 1 | **Sistema em produção** | Pipeline automatizado | Leitura de score, classificação com lógica SaaS, criação de tasks no CRM com nota estruturada, routing por CS owner |
| 2 | **Painel operacional semanal** | Dashboard (Looker Studio / Metabase) | Intervenções da semana por segmento, contas críticas com renovação próxima, taxa de resposta do CS, MRR em risco vs. MRR salvo estimado |
| 3 | **Playbook de intervenção por segmento** | PDF + Google Docs | Lógica de ação por tier e segmento (SMB automação / Mid-Market delay / Enterprise humano), templates de nota, critérios de escalada para CS Manager |
| 4 | **Documentação técnica** | Markdown | Arquitetura, fluxo de dados, `intervention_logic.yaml`, guia de manutenção |
| 5 | **Handoff de operação** | Sessão gravada + checklist | Treinamento do time de CS, como interpretar as tasks do CRM, como fazer override manual, como ajustar thresholds |

---

### Cronograma

| Semana | Atividades |
|---|---|
| **1** | Discovery técnico: integração de APIs (HubSpot/Salesforce), co-criação de templates de nota por segmento, definição de thresholds Enterprise/Mid-Market/SMB |
| **2** | Desenvolvimento do pipeline com lógica de intervenção SaaS, testes em sandbox com dados históricos de contas reais |
| **3** | Deploy em produção, monitoramento supervisionado do primeiro ciclo semanal, ajustes finos |
| **4** | Painel operacional, documentação, handoff, primeiro ciclo autônomo ao vivo |

---

### Precificação

>[!warning] 
>Incluir valor de setup lá na planilha
>https://docs.google.com/spreadsheets/d/1Zg7DBXxObFuUXeLXa7REM019ELrZ-A7W0POWdFoHTm8/edit?gid=514179281#gid=514179281

| Modalidade          | Valor        | Inclui                                                                                             |
| ------------------- | ------------ | -------------------------------------------------------------------------------------------------- |
| **Setup**           | R$ 6.900     | 4 semanas, integração com HubSpot ou Salesforce, 3 faixas de intervenção com lógica SaaS           |
| **Setup Complex**   | R$ 9.900     | Múltiplos CRMs, lógica de escalada por CS Manager, integração com Stripe para webhook de renovação |
| **Retainer mensal** | R$ 1.900/mês | Monitoramento, manutenção, ajuste de thresholds de segmento, 1 ajuste de template/mês              |

*50% no início, 50% na entrega. Retainer com fidelidade mínima de 3 meses.*

---

### Protocolos de Exceção

| Situação | Protocolo |
|---|---|
| API do CRM fora do ar | Sistema pausa criação de tasks, registra fila, retoma na próxima janela. Alerta enviado ao CS Manager |
| Score file atrasado | Sistema usa score anterior com flag de desatualização no painel |
| Taxa de tarefas não executadas pelo CS > 30% em 2 semanas | Revisão obrigatória de thresholds e volume com o cliente — sistema está gerando mais demanda do que o CS consegue absorver |
| Conta Enterprise detectada por e-mail automático em vez de task | Falha crítica — revisar regra `enterprise_no_automation` imediatamente |
| Falha silenciosa (sem erros, sem tasks criadas) | Monitoramento de heartbeat diário com alerta por e-mail |

*Ver também: OPS-RUNBOOK-001 §9 — Escalada de Incidentes em Sistemas Autônomos*

---

### Dependências e Fluxo

```
RETEN-001 — versão B2B SaaS (pré-requisito obrigatório)
    └── IA-001 — Agente de Monitoramento de Churn (versão B2B SaaS)
            ├── Alimenta: painel de retenção em EXPAN-001
            └── Recomendado em paralelo: OPS-001 (para testar variações de intervenção por segmento)
```

---

### Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2025-06-01 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: lógica de intervenção por segmento, no-automation para Enterprise/Mid-Market, template de nota CRM, thresholds de renovação e DAU |
