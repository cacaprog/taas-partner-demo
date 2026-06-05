## IA-002 — Assistente de Análise Conversacional
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```yaml
task_id: IA-002
versao: 1.1.0
dominio: Analytics / IA Conversacional
tier: IA (Sistema Entregável)
icp: E-commerce com recorrência (GMV R$5M–50M)
status: active
prerequisito: Qualquer data product Conectivo entregue
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. A adaptação principal está nas perguntas cobertas pelo
> assistente — calibradas para a linguagem de métricas de e-commerce (churn de
> assinantes, taxa de recompra, LTV por cohort, segmentos RFM, ROAS real).
> O que não está explicitamente alterado segue o padrão da versão base.

---

### Problem Statement

> "Os dashboards estão lá, mas ninguém sabe o que perguntar. O gestor de CRM quer saber quais clientes estão em risco esta semana — mas precisa do analista para montar o filtro no Klaviyo."

Em e-commerce com recorrência, as perguntas do dia a dia são previsíveis: quem está em risco de churn, quais segmentos RFM mudaram, qual canal trouxe clientes com maior LTV, quantos assinantes pausaram esta semana. Perguntas que deveriam ter resposta em segundos — mas que dependem do analista ou da agência.

O assistente existe para democratizar o acesso aos data products entregues pela Conectivo, respondendo em linguagem natural com base nos dados estruturados disponíveis.

---

### Comprador Ideal

| Critério | Perfil |
|---|---|
| **Usuários** | Head de CRM, Head de E-commerce, CMO — gestores que tomam decisões sem fluência técnica em dados |
| **Pré-requisito** | Pelo menos 1 data product Conectivo entregue (RETEN-001, EXPAN-001, AQUIS-002 ou outros) |
| **Dor principal** | "Fico esperando o analista para uma pergunta simples" ou "sei que tenho os dados mas não acesso" |
| **Sinal de compra** | Time com muitas perguntas operacionais repetitivas sobre retenção, CRM e performance de canal |

---

### Escopo

**O sistema faz:**
- Interface de chat (web ou Slack/Teams) para perguntas em linguagem natural
- Responde com base nos data products entregues pela Conectivo — não inventa dados
- Traduz perguntas de negócio em queries sobre os dados estruturados disponíveis
- Exibe gráficos e tabelas inline quando a pergunta pede visualização
- Declara explicitamente quando não tem dados para responder
- Registra perguntas sem resposta como backlog de expansão de cobertura

**O sistema não faz:**
- Acessar fontes não mapeadas pela Conectivo
- Substituir análise estratégica
- Integrar com sistemas externos não mapeados no onboarding

---

### Input Contract

**Obrigatórios:**
- Acesso aos data products Conectivo disponíveis (score files, segmentações, cohorts)
- Catálogo de métricas com definição operacional para e-commerce (churn, taxa de recompra, segmento RFM, etc.)
- Glossário de termos do negócio (ex: o que é "cliente VIP", "assinante ativo", "reativado" para este cliente)
- Definição de usuários com acesso

**Desejáveis:**
- Perguntas frequentes que o time já faz hoje ao analista ou à agência
- Histórico de relatórios semanais/mensais usados pelo time (mapa de demandas recorrentes)

**LGPD:**
- Assistente responde com dados agregados por segmento por padrão
- Dados individuais de clientes exigem perfil de acesso específico configurado no onboarding
- Logs de perguntas retidos por 6 meses

---

### Perguntas Cobertas — Específicas para E-commerce

O catálogo de cobertura inclui as seguintes perguntas como referência de calibração:

```
Retenção e CRM:
  "Quantos clientes estamos perdendo por mês?"
  "Qual é a taxa de recompra dos clientes adquiridos no mês X?"
  "Quais são nossos clientes VIP este mês?"
  "Quantos assinantes pausaram a assinatura esta semana?"
  "Quem está no segmento 'At Risk' esta semana?"

Aquisição e canal:
  "Qual canal trouxe os clientes com maior LTV no último trimestre?"
  "Qual o payback do Google vs. Meta para clientes adquiridos em janeiro?"
  "Qual % dos clientes adquiridos em fevereiro fez segunda compra em 90 dias?"

Segmentação RFM:
  "Qual é o ticket médio por segmento RFM?"
  "Quantos clientes estão no segmento Champion comparado ao mês passado?"
  "Quais segmentos cresceram e quais encolheram no último mês?"

Clube e assinatura:
  "Quantos assinantes temos ativos hoje?"
  "Qual é a taxa de churn do clube nos últimos 3 meses?"
  "Qual cohort de assinatura tem a maior taxa de cancelamento?"
```

---

### Output Specification

| # | Entregável | Formato | Conteúdo |
|---|---|---|---|
| 1 | **Assistente em produção** | Interface web + integração Slack/Teams (opcional) | Chat funcional com cobertura dos data products disponíveis, respondendo em linguagem de recompra/churn/RFM |
| 2 | **Catálogo de cobertura** | Google Docs / Notion | Lista de perguntas que o assistente responde com exemplos testados |
| 3 | **Painel de uso** | Dashboard simples | Perguntas feitas, taxa de resposta, perguntas sem cobertura (backlog) |
| 4 | **Documentação técnica** | Markdown | Arquitetura, fontes conectadas, glossário de métricas de e-commerce, guia de expansão |
| 5 | **Handoff de operação** | Sessão gravada + guia de uso | Treinamento do time, como formular boas perguntas em linguagem de CRM de e-commerce |

---

### Cronograma

| Semana | Atividades |
|---|---|
| **1** | Mapeamento dos data products disponíveis, catálogo de métricas de e-commerce, glossário do negócio |
| **2** | Desenvolvimento e calibração do assistente com perguntas-padrão de CRM/retenção |
| **3** | Testes com usuários reais (head de CRM, head de e-commerce), correção de respostas incorretas |
| **4** | Deploy em produção, painel de uso, documentação, handoff |

---

### Precificação

| Modalidade | Valor | Inclui |
|---|---|---|
| **Setup** | R$ 5.900 | 4 semanas, até 3 data products como fonte, até 10 usuários |
| **Setup Complex** | R$ 8.900 | Múltiplos data products, integração Slack/Teams, perfis de acesso diferenciados |
| **Retainer mensal** | R$ 1.500/mês | Manutenção, expansão de cobertura, monitoramento |

---

### Protocolos de Exceção

| Situação | Protocolo |
|---|---|
| Resposta incorreta reportada | Registro imediato no backlog de correções, ajuste na próxima janela de manutenção |
| Pergunta fora do escopo | Sistema responde "Não tenho dados para isso" e registra no backlog |
| Data product desatualizado | Assistente indica data da última atualização em toda resposta |

---

### Dependências e Fluxo

```
Qualquer data product Conectivo (pré-requisito)
    └── IA-002 — Assistente de Análise Conversacional (versão E-commerce)
            ├── Expande cobertura a cada novo data product entregue
            └── Recomendado após: RETEN-001, EXPAN-001, AQUIS-002, MÍDIA-001
```

---

### Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2025-06-01 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: catálogo de perguntas em linguagem de churn/recompra/RFM/clube, glossário de métricas de e-commerce |
