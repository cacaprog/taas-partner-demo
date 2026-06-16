## IA-002 — Assistente de Análise Conversacional
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```yaml
task_id: IA-002
versao: 1.1.0
dominio: Analytics / IA Conversacional
tier: IA (Sistema Entregável)
icp: B2B SaaS (ARR R$2M–20M)
status: active
prerequisito: Qualquer data product Conectivo entregue
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> As adaptações principais estão nas perguntas cobertas pelo assistente — calibradas para
> a linguagem de métricas de SaaS (MRR, NRR, GRR, churn de contrato, pipeline, expansão).
> O que não está explicitamente alterado segue o padrão da versão base.

---

### Problem Statement

> "Os dashboards estão lá, mas ninguém sabe usar. O head de CS quer saber quais contas têm risco de churn esta semana — mas espera o analista responder numa planilha."

Em B2B SaaS, as perguntas do dia a dia são previsíveis: quem está em risco de churn, quais contas têm potencial de upsell, qual é o NRR deste trimestre, quantos leads hot estão no pipeline. Perguntas que deveriam ter resposta em segundos — mas que dependem do analista.

O assistente existe para democratizar o acesso aos data products entregues pela Conectivo, respondendo a perguntas em linguagem natural com base nos dados estruturados disponíveis — sem inventar, sem SQL, sem esperar.

---

### Comprador Ideal

| Critério | Perfil |
|---|---|
| **Usuários** | Head de CS, Head de Vendas, CMO, CEO — gestores que tomam decisões mas não têm fluência técnica |
| **Pré-requisito** | Pelo menos 1 data product Conectivo entregue (RETEN-001, AQUIS-001, EXPAN-001 ou outros) |
| **Dor principal** | "Fico esperando o analista para responder uma pergunta simples" ou "olho o dashboard mas não sei o que fazer com isso" |
| **Sinal de compra** | Time com muitas perguntas operacionais repetitivas em linguagem de MRR, churn e pipeline |

---

### Escopo

**O sistema faz:**
- Interface de chat (web ou Slack/Teams) onde o usuário faz perguntas em linguagem natural
- Responde com base nos data products entregues pela Conectivo — não inventa dados
- Traduz perguntas em linguagem de negócio (MRR, NRR, churn, pipeline) em queries sobre os dados disponíveis
- Exibe gráficos e tabelas inline quando a pergunta pede visualização
- Declara explicitamente quando não tem dados para responder ("Não tenho essa informação disponível")
- Registra perguntas sem resposta como backlog de expansão de cobertura

**O sistema não faz:**
- Acessar fontes de dados não estruturadas ou não mapeadas pela Conectivo
- Substituir análise estratégica — diz o quê, não o porquê nem o que fazer
- Integrar com sistemas externos não mapeados no onboarding
- Garantir respostas em tempo real para dados que não têm pipeline de atualização

---

### Input Contract

**Obrigatórios:**
- Acesso aos data products Conectivo (tabelas, modelos, segmentações já entregues)
- Catálogo de métricas: definição de cada indicador, granularidade, frequência de atualização
- Glossário de termos do negócio (ex: o que é "cliente ativo", "churn", "expansão" para este cliente)
- Definição de usuários com acesso e perfil de permissão (CS não deve ver dados de pipeline de vendas sem autorização)

**Desejáveis:**
- Perguntas frequentes que o time já faz hoje (acelera calibração e testes)
- Histórico de perguntas ao analista interno (lista de demandas recorrentes)

**LGPD:**
- Assistente responde com dados de conta (account-level) por padrão — sem dados de contato individual a menos que o perfil de acesso autorize
- Logs de perguntas retidos por 6 meses para melhoria contínua

---

### Perguntas Cobertas — Específicas para B2B SaaS

O catálogo de cobertura inclui as seguintes perguntas como referência de calibração:

```
Churn e retenção:
  "Quais contas têm maior risco de churn este mês?"
  "Qual é o nosso GRR e NRR este trimestre?"
  "Quais contas têm renovação nos próximos 60 dias e score de risco alto?"
  "Quais são os 3 principais sinais de churn na nossa base?"
  "Quantas contas estão no tier 'critical' de risco esta semana?"

Pipeline e vendas:
  "Quantos leads HOT temos no pipeline esta semana?"
  "Qual é a taxa de conversão de MQL para SQL por canal?"
  "Quais segmentos têm o ciclo de venda mais curto?"
  "Quais leads estão há mais de 30 dias no CRM sem avançar?"

Expansão:
  "Quais contas têm potencial de upsell que o CS ainda não acionou?"
  "Qual é o NRR por cohort de aquisição?"
  "Quais verticais têm maior expansão de MRR nos últimos 90 dias?"
  "Quais são nossas Growth Accounts (alto potencial de expansão)?"

Geral:
  "Qual é o nosso MRR atual e como evoluiu nos últimos 6 meses?"
  "Qual canal de aquisição traz as contas com maior LTV?"
  "Quais contas são Champions na nossa segmentação?"
```

---

### Output Specification

| # | Entregável | Formato | Conteúdo |
|---|---|---|---|
| 1 | **Assistente em produção** | Interface web + integração Slack/Teams (opcional) | Chat funcional com cobertura dos data products disponíveis, respondendo em linguagem de MRR/NRR/churn |
| 2 | **Catálogo de cobertura** | Google Docs / Notion | Lista de perguntas que o assistente responde, com exemplos testados e exemplos de perguntas fora do escopo |
| 3 | **Painel de uso** | Dashboard simples | Perguntas feitas, taxa de resposta, perguntas sem cobertura (backlog), usuários mais ativos |
| 4 | **Documentação técnica** | Markdown | Arquitetura, fontes conectadas, glossário de termos, guia de expansão de cobertura |
| 5 | **Handoff de operação** | Sessão gravada + guia de uso | Treinamento do time, como formular boas perguntas em linguagem de SaaS, como reportar respostas erradas |

---

### Cronograma

| Semana | Atividades |
|---|---|
| **1** | Mapeamento dos data products disponíveis, catálogo de métricas SaaS, glossário do negócio, definição de usuários e permissões |
| **2** | Desenvolvimento e calibração do assistente com perguntas-padrão de B2B SaaS |
| **3** | Testes com usuários reais (head de CS, head de vendas), correção de respostas incorretas, expansão de cobertura |
| **4** | Deploy em produção, painel de uso, documentação, handoff |

---

### Precificação

| Modalidade          | Valor        | Inclui                                                                                                        |
| ------------------- | ------------ | ------------------------------------------------------------------------------------------------------------- |
| **Setup**           | R$ 5.900     | 4 semanas, até 3 data products como fonte, até 10 usuários                                                    |
| **Setup Complex**   | R$ 8.900     | Múltiplos data products, integração Slack/Teams, perfis de acesso diferenciados (CS vs. Vendas vs. Liderança) |
| **Retainer mensal** | R$ 1.500/mês | Manutenção, expansão de cobertura (2 novas perguntas/mês), monitoramento                                      |

---

### Protocolos de Exceção

| Situação | Protocolo |
|---|---|
| Resposta incorreta reportada | Registro imediato no backlog de correções, ajuste na próxima janela de manutenção |
| Pergunta fora do escopo | Sistema responde "Não tenho dados para isso" e registra no backlog de expansão |
| Data product desatualizado | Assistente indica data da última atualização em toda resposta |
| Usuário tenta acessar dados de outro segmento sem permissão | Bloqueio automático com mensagem de acesso negado |

---

### Dependências e Fluxo

```
Qualquer data product Conectivo (pré-requisito)
    └── IA-002 — Assistente de Análise Conversacional (versão B2B SaaS)
            ├── Expande cobertura a cada novo data product entregue
            └── Recomendado após: RETEN-001, AQUIS-001, EXPAN-001, AQUIS-002
```

---

### Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2025-06-01 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: catálogo de perguntas em linguagem de MRR/NRR/churn/pipeline, glossário de métricas SaaS, perfis de acesso por função |
