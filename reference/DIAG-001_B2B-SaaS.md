## DIAG-001
# Task Spec: Data Readiness Audit
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           DIAG-001
Versão:       1.1.0
Domínio:      Diagnóstico
ICP:          B2B SaaS (ARR R$2M–20M)
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> As adaptações são pontuais — o DIAG-001 varia pouco por ICP. As principais mudanças estão
> nos campos adicionais do formulário de onboarding e nos sinais de dados saudáveis vs.
> sinais de risco específicos do segmento. O que não está explicitamente alterado segue o
> padrão da versão base.

---

## 1. Problem Statement

> Empresas de SaaS acumulam dados em múltiplos sistemas — CRM, produto, financeiro, suporte — e frequentemente não sabem se esses dados são suficientes para sustentar um modelo preditivo. A consequência direta é uma de duas: investir em um projeto de ML que falha por dados inadequados, ou nunca começar por medo do mesmo risco.

Em B2B SaaS, há um risco adicional: os dados de CRM parecem completos (campos preenchidos, pipeline estruturado), mas os dados de uso do produto — que são a maior fonte de sinal preditivo para churn e expansão — estão em outra ferramenta, não integrada, com qualidade desconhecida.

**Esta task elimina essa incerteza antes de qualquer investimento maior.**

---

## 2. Quem é o comprador ideal desta task

| Critério            | Perfil                                                                                    |
| ------------------- | ----------------------------------------------------------------------------------------- |
| **Cargo**           | CMO, Head of Growth, Head of CS, CEO                                                      |
| **Empresa**         | B2B SaaS — ARR R$2M–20M                                                                   |
| **Stack típico**    | HubSpot ou Salesforce + Intercom/Mixpanel + Stripe/RecorrePay + Metabase                  |
| **Momento**         | Planeja um projeto de dados/ML mas tem dúvida sobre viabilidade técnica                   |
| **Sinal de compra** | Já tentou algo com dados antes e não chegou a lugar nenhum, ou quer começar com segurança |

---

## 3. Escopo

### O que esta task faz

- Inventaria e avalia as fontes de dados disponíveis do cliente
- Mensura qualidade dos dados por dimensão: completude, consistência, temporalidade, granularidade e privacidade (LGPD)
- Avalia viabilidade técnica para as principais tasks analíticas do catálogo Conectivo
- Identifica gaps críticos e estima esforço de remediação
- Produz um roadmap priorizado de próximos passos analíticos

### O que esta task **não** faz

- Não executa limpeza ou transformação dos dados
- Não constrói pipelines, integrações ou ETL
- Não acessa sistemas de produção do cliente (trabalha com extrações)
- Não produz modelos, dashboards ou análises de negócio
- Não substitui uma auditoria de segurança ou compliance LGPD formal

> **Nota:** gaps identificados nesta task podem ser resolvidos por tasks específicas do catálogo Conectivo ou por equipe interna do cliente. O relatório sempre especifica qual caminho é mais adequado para cada gap.


---

## 4. Input Contract — Adaptações para B2B SaaS

> O Input Contract é um pré-requisito contratual. A task só inicia após validação dos inputs obrigatórios.

### 4.1 Campos adicionais a verificar no onboarding de B2B SaaS


| Input                               | Descrição                                                                                   | Formato aceito                            |
| ----------------------------------- | ------------------------------------------------------------------------------------------- | ----------------------------------------- |
| **Extração de dados transacionais** | Histórico de pedidos, contratos ou eventos de compra/cancelamento                           | CSV, XLSX, Parquet, BigQuery export       |
| **Extração de dados de clientes**   | Cadastro de clientes (sem CPF/dados sensíveis — ver §4.3)                                   | CSV, XLSX                                 |
| **Lista de fontes de dados ativas** | Quais sistemas o cliente usa (CRM, ERP, plataforma de e-commerce, ferramenta de marketing)  | Preenchimento do formulário de onboarding |
| **Objetivo de negócio declarado**   | O problema que o cliente quer resolver com dados (ex.: "reduzir churn", "qualificar leads") | Preenchimento do formulário de onboarding |

```
CRM:
- HubSpot ou Salesforce? Os campos de lead_source, lifecycle_stage e close_date
  estão preenchidos de forma consistente?
- Accounts vs. Contacts: a unidade "conta" (empresa) está separada de "contato"
  no CRM? (modelagem de churn e LTV precisa da unidade conta)
- MRR por conta: está registrado no CRM? É o mesmo valor do financeiro?

Produto:
- Há dados de uso do produto (login, feature usage, eventos)?
  Qual ferramenta? (Mixpanel, Amplitude, Intercom, logs próprios)
- A granularidade é por conta ou por usuário? (precisamos de account_id)
- Há quanto tempo esses dados estão sendo coletados?

Financeiro:
- Stripe / RecorrePay: webhook de churn/upgrade/downgrade configurado?
- O MRR registrado no sistema financeiro bate com o MRR no CRM?
  (dessincronização é sinal de processo quebrado)

Contratos:
- Planos e prazos de contrato (start_date, renewal_date) estão registrados no CRM
  ou apenas no financeiro?
- O histórico de upgrades e downgrades está registrado?

Suporte:
- Intercom / Zendesk com tickets por conta (account_id)?
- Health score de cliente existe? Quem calcula? Com qual frequência?
```

### 4.2 Sinais de dados saudáveis para B2B SaaS

```
✅ CRM com pipeline completo:
   fonte do lead, lifecycle_stage, data de fechamento, MRR do contrato

✅ Dados de uso do produto:
   pelo menos login/atividade nos últimos 12 meses por account_id

✅ Histórico de contratos:
   start_date, mrr, plan, renewals/cancellations por conta — mínimo 12 meses

✅ MRR sincronizado:
   valor de MRR no CRM = valor no sistema financeiro (± 5%)
```

### 4.3 Sinais de risco específicos de B2B SaaS

```
⚠️ CRM sem dados de uso do produto integrados:
   A maior parte do sinal de churn em SaaS vem do produto, não do CRM.
   Diagnóstico: poder preditivo reduzido para RETEN-001.

⚠️ MRR no CRM diferente do MRR no financeiro:
   Dados dessincronizados — sinal de processo quebrado.
   Diagnóstico: qualquer análise de LTV ou cohort será imprecisa.

⚠️ Accounts vs. Contacts misturados no CRM:
   Modelagem de churn e LTV precisam da unidade "conta".
   Diagnóstico: re-estruturação necessária antes de qualquer task analítica.

⚠️ Histórico de contratos < 12 meses:
   Insuficiente para RETEN-001 (churn de contrato exige ciclos completos de renovação).
   Diagnóstico: RETEN-001 viabilidade 🔴 ou 🟡 com limitações.
```

### 4.4 Formulário de onboarding — versão B2B SaaS

```
1. Qual problema de negócio você quer resolver com dados?
   (churn de contrato, pipeline inflado, expansão de conta, CAC crescendo?)
2. Quais sistemas de dados você usa atualmente?
   (CRM: HubSpot/Salesforce | Produto: Mixpanel/Amplitude/Intercom |
    Financeiro: Stripe/RecorrePay | Suporte: Zendesk/Intercom | Analytics: Metabase/Looker)
3. O MRR registrado no seu CRM bate com o do seu sistema financeiro?
4. Você tem dados de uso do produto por conta? Há quanto tempo?
5. Você já tentou algum projeto de analytics ou ML antes? O que aconteceu?
6. Existe equipe técnica interna (analista, engenheiro de dados)? Se sim, qual o nível?
```

---

>[!warning]
>Os demais itens do Task Spec (Output Specification, Acceptance Criteria, Cronograma, Precificação, Protocolos de Exceção, Dependências) seguem integralmente o padrão da versão base (DIAG-001 v1.0.0).
>
A única adaptação no Viability Assessment (Entregável 3) é mencionar explicitamente as tasks relevantes para B2B SaaS e calibrar os critérios de viabilidade com os sinais de risco listados no §4.3.

## 5. Output Specification

> Todos os entregáveis são produzidos em português brasileiro.

### Entregável 1 — Data Inventory Report
**Formato:** PDF (máx. 15 páginas)
**Conteúdo:**
- Mapa de fontes de dados: sistema, tipo, volume estimado, frequência de atualização
- Tabela de campos disponíveis por fonte, com tipo de dado e taxa de preenchimento
- Identificação de sobreposições e lacunas entre fontes

### Entregável 2 — Data Quality Scorecard
**Formato:** PDF + XLSX (aba de dados brutos para uso interno do cliente)
**Conteúdo:** avaliação em 5 dimensões, com nota de 0–10 e justificativa por dimensão:

| Dimensão              | O que avalia                                                                  |
| --------------------- | ----------------------------------------------------------------------------- |
| **Completude**        | % de campos críticos preenchidos                                              |
| **Consistência**      | Ausência de contradições entre fontes (ex.: mesmo cliente com IDs diferentes) |
| **Temporalidade**     | Suficiência do histórico para análise preditiva                               |
| **Granularidade**     | Nível de detalhe disponível por evento/transação                              |
| **Conformidade LGPD** | Adequação para processamento analítico sem risco regulatório                  |

**Nota composta:** média ponderada das 5 dimensões, com peso configurável por objetivo de negócio.

### Entregável 3 — Viability Assessment
**Formato:** seção dentro do PDF principal
**Conteúdo:** matriz de viabilidade para cada task do catálogo Conectivo relevante ao objetivo declarado:

| Task                      | Viabilidade       | Pré-condições não atendidas      | Esforço de remediação estimado    |
| ------------------------- | ----------------- | -------------------------------- | --------------------------------- |
| Churn Prediction Task     | 🟡 Condicional    | Histórico < 12 meses             | 60–90 dias para acúmulo           |
| Lead Scoring Task         | 🟢 Viável         | —                                | Pode iniciar em 2 semanas         |
| Attribution Modeling Task | 🔴 Inviável agora | Sem dados de campanha integrados | Integração de 3 fontes necessária |

### Entregável 4 — Gap Analysis & Remediation Roadmap
**Formato:** seção dentro do PDF + slide deck de 5 slides (PowerPoint/Google Slides)
**Conteúdo:**
- Lista priorizada de gaps por impacto no objetivo declarado
- Para cada gap: causa raiz, opção de remediação interna vs. terceirizada, esforço estimado (dias/semanas), dependências
- Roadmap visual de 90 dias para viabilizar a próxima task recomendada

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada com consentimento)
**Estrutura:**
- 20 min: walkthrough do Data Quality Scorecard
- 20 min: discussão do Viability Assessment com foco no objetivo declarado
- 20 min: apresentação do Roadmap de remediação
- 15 min: Q&A + definição de próximos passos

> A gravação é enviada ao cliente em até 24h após a sessão.

---

## 6. Acceptance Criteria

> A task é considerada entregue quando **todos** os critérios abaixo forem satisfeitos. Critérios não atendidos bloqueiam o encerramento e acionam o protocolo de revisão (§9).

### Critérios de qualidade técnica
- [ ] Todas as fontes de dados declaradas pelo cliente foram mapeadas no Data Inventory Report
- [ ] Nenhum campo do Scorecard ficou sem justificativa escrita
- [ ] O Viability Assessment cobre todas as tasks do catálogo relevantes ao objetivo declarado (mínimo 3 tasks avaliadas)
- [ ] O Remediation Roadmap contém estimativas de prazo para cada gap identificado

### Critérios de conformidade
- [ ] Nenhum dado pessoal identificável presente em qualquer entregável
- [ ] O relatório contém declaração explícita de tratamento de dados conforme LGPD (modelo padrão Conectivo)

### Critérios de entrega
- [ ] Todos os documentos entregues em PDF final (não rascunho) via pasta compartilhada no Google Drive
- [ ] Sessão de handoff realizada com presença confirmada do decisor principal do cliente
- [ ] Gravação da sessão enviada ao cliente em até 24h

### Critério de aceite formal
- [ ] Cliente assina (ou responde por e-mail confirmando) o Termo de Aceite de Entrega dentro de 5 dias úteis após a sessão de handoff

---

## 7. Cronograma padrão

```
Dia 0    → Contrato assinado + pagamento confirmado
Dia 1    → Formulário de onboarding enviado ao cliente
Dia 2    → Prazo limite para recebimento dos inputs obrigatórios
           ⚠ Se inputs não chegarem até Dia 3, task é suspensa e cliente notificado

Dia 3–4  → Mapeamento de fontes e avaliação de completude/consistência
Dia 5    → Análise de temporalidade, granularidade e LGPD
Dia 6    → Redação do Data Inventory Report e Scorecard
Dia 7    → Redação do Viability Assessment e Gap Analysis
Dia 8    → Produção do Remediation Roadmap e slide deck
Dia 9    → Revisão interna + compilação do PDF final
Dia 10   → Envio dos entregáveis ao cliente + agendamento da sessão de handoff
Dia 12–13 → Sessão de handoff (janela de 3 dias para acomodar agenda do cliente)
Dia 13–18 → Janela de aceite formal (5 dias úteis)
```

**Prazo total: 10 dias úteis de trabalho + até 3 dias de janela para handoff**

---

## 8. Precificação

| Tier         | Condição                                                          | Preço-base   |
| ------------ | ----------------------------------------------------------------- | ------------ |
| **Standard** | Até 3 fontes de dados, formato estruturado, histórico disponível  | R$ [X]       |
| **Complex**  | 4–7 fontes, dados fragmentados ou sem documentação de esquema     | R$ [1,4X]    |
| **Custom**   | Mais de 7 fontes, dados não estruturados, integrações necessárias | Sob consulta |

**Forma de pagamento:** 100% antecipado (a task de diagnóstico é de ticket menor; elimina risco de inadimplência e simplifica o fluxo).

**O que está incluído no preço:**
- Análise de até [N] GB de dados extraídos
- Todos os 5 entregáveis descritos em §5
- 1 rodada de revisão de feedback antes do PDF final
- Sessão de handoff de 75 min com gravação

**O que gera cobrança adicional:**
- Fontes de dados adicionais além do tier contratado: R$ [Y] por fonte
- Segunda sessão de handoff (ex.: para apresentar para outro stakeholder): R$ [Z]
- Tradução dos entregáveis para inglês ou espanhol: R$ [W]

---

## 9. Protocolos de Exceção

### 9.1 Inputs incompletos ou atrasados

Se os inputs obrigatórios não forem entregues até o Dia 3:
1. Cliente é notificado por e-mail com prazo de 48h para regularização
2. O cronograma é suspenso (não cancelado)
3. Se não regularizado em 5 dias úteis, a task é cancelada com reembolso de 50% (taxa de mobilização retida)

### 9.2 Dados insuficientes para diagnóstico

Se os dados recebidos forem insuficientes até mesmo para o diagnóstico (ex.: menos de 3 meses de histórico, menos de 100 registros), a Conectivo:
1. Notifica o cliente em até 24h após recebimento dos inputs
2. Oferece duas opções: (a) cancelamento com reembolso integral, ou (b) conversão para uma Consultoria de Estruturação de Dados (escopo e preço definidos na ocasião)

### 9.3 Critério de aceite não assinado em 5 dias

Após 5 dias úteis sem resposta ao Termo de Aceite, a task é considerada encerrada por aceite tácito. O encerramento é registrado por e-mail ao cliente.

### 9.4 Solicitação de revisão de entregável

O cliente tem direito a **1 rodada de revisão** de qualquer entregável, solicitada por escrito em até 3 dias úteis após o recebimento. A revisão é restrita a:
- Correção de informações factuais incorretas
- Adição de dado que foi fornecido mas não mapeado
- Ajuste de interpretação de um gap ou viabilidade

Revisões que ampliam escopo (nova fonte de dados, nova task avaliada) são cobradas separadamente.

---

## 10. Dependências e Tasks Subsequentes

Esta task é o **ponto de entrada natural do catálogo Conectivo**. Seu output alimenta diretamente a decisão de qual task executar a seguir.

```
DIAG-001 (esta task)
    │
    ├──→ RETEN-001: Churn Prediction Task        [se viabilidade 🟢 ou 🟡]
    ├──→ AQUIS-001: Lead Scoring Task             [se viabilidade 🟢 ou 🟡]
    ├──→ EXPAN-001: LTV Prediction Task           [se viabilidade 🟢 ou 🟡]
    ├──→ AQUIS-002: Attribution Modeling Task     [se viabilidade 🟢 ou 🟡]
    └──→ [Consultoria de Estruturação de Dados]   [se viabilidade 🔴 em todas]
```

> **Nota comercial:** clientes que chegam via DIAG-001 convertem para tasks subsequentes a uma taxa significativamente maior do que clientes que entram diretamente em tasks complexas, porque a incerteza sobre viabilidade já foi eliminada — e o cliente foi o próprio co-autor do diagnóstico.


---

## Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-24 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: campos adicionais de onboarding (CRM, produto, financeiro), sinais de dados saudáveis e sinais de risco específicos de SaaS |
