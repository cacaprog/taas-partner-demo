## MÍDIA-001
# Task Spec: Atribuição de Mídia
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           MÍDIA-001
Versão:       1.1.0
Domínio:      Mídia Paga
ICP:          B2B SaaS (ARR R$2M–20M)
Tier:         1
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> Substitui o documento base (v1.0.0) para este ICP. O que não está explicitamente alterado
> segue o padrão da versão base.

---

## 1. Problem Statement

> Empresas de SaaS que investem em mídia paga tomam decisões de budget com base no último clique. O Google leva crédito pela conversão que o LinkedIn iniciou. O remarketing parece extraordinário porque intercepta quem já estava decidido. E o canal de conteúdo orgânico que planta demanda fica invisível nos relatórios.

Em B2B SaaS, há uma armadilha específica que distorce toda a análise: a **atribuição inflada de Google Search branded**. Leads que vieram de LinkedIn ou conteúdo orgânico buscam o nome da empresa momentos antes de converter — e o Google "fecha" mas não "causou" a conversão. Quando mais de 40% das conversões são atribuídas a branded search, o ROAS do Google está inflado e o CAC de outros canais está subestimado.

**Esta task responde objetivamente:** qual é o crédito real de cada canal na jornada de compra de contas B2B — considerando ciclos de 30 a 90+ dias e múltiplos decisores no processo.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head of Performance, Head of Growth |
| **Empresa** | B2B SaaS — ARR R$2M–20M |
| **Investimento em mídia** | R$ 20k–150k/mês em canais pagos simultâneos |
| **Ciclo de compra** | 30–90+ dias (múltiplos touchpoints, múltiplos decisores) |
| **Sinal de compra** | "Google leva todo o crédito mas não sei se é de verdade" ou "LinkedIn parece caro mas nossos melhores clientes vêm de lá" |

---

## 3. Escopo

### O que esta task faz

- Mapeia todas as jornadas de conversão registradas no período com foco no ciclo de compra B2B (janela de 90 dias por padrão)
- Identifica e trata a atribuição inflada de branded search — separando-a de canais de aquisição reais
- Compara o modelo atual (last-click) com modelos baseados em dados — distribuição por posição na jornada e valor marginal de cada canal
- Identifica quais canais iniciam jornadas versus quais apenas fecham
- Simula cenários de realocação de budget com estimativa de impacto em novos contratos e MRR
- Entrega recomendação concreta de realocação com priorização por canal

### O que esta task **não** faz

- Não configura ou altera campanhas nas plataformas
- Não substitui a gestão de mídia em curso
- Não acessa APIs de plataformas diretamente — trabalha com extrações
- Não cobre canais offline sem rastreamento digital
- Não cobre dark social (Slack communities, WhatsApp de grupos de gestores) sem dados disponíveis

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para B2B SaaS

| Input | Descrição | Formato aceito |
|---|---|---|
| **Export de dados de conversão** | Histórico de conversões com touchpoints por jornada — **mínimo 90 dias**, idealmente 180 | CSV, BigQuery export (GA4) |
| **Export de investimento por canal** | Gasto mensal por canal/campanha no período | CSV, XLSX |
| **Dados de MRR por contrato** | Valor do primeiro contrato (MRR) por conversão — para calcular ROAS real em MRR, não apenas leads | CSV, XLSX, Stripe export |
| **Lista de canais ativos** | Quais canais estão sendo operados no período | Formulário de onboarding |
| **Segmentação branded vs. non-branded** | Keywords de branded search identificadas | Formulário de onboarding ou Google Ads export |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Dados de jornada em nível de sessão (GA4 event-level) | Análise de sequência fica limitada ao nível de campanha |
| Segmentação de contas novas vs. expansão | Impossibilita análise de atribuição separada por tipo de conversão |
| Histórico de 180+ dias | Modelos data-driven perdem poder com ciclos B2B longos |
| Dados de CRM com lead source | Permite cruzar atribuição digital com contrato fechado real |
| Intent data (G2 reviews, Capterra) | Canais de review têm presença diferente em jornadas B2B |

### 4.3 Fontes típicas de B2B SaaS

```
Quase sempre presentes:
  Google Ads (Search — intenção alta) + LinkedIn Ads (audience quality)
  Orgânico (SEO + conteúdo — frequentemente o maior canal de leads)
  E-mail marketing (nurture de leads)

Frequentemente presentes:
  Webinars / eventos (difícil de rastrear, mas alto intent)
  Parceiros / integrações (referral de outras ferramentas)
  Product Hunt / G2 / Capterra (review sites — conversão alta, volume baixo)

Raramente estruturados (documentar como limitação):
  Dark social (Slack communities, WhatsApp de grupos de gestores)
  Indicação direta (frequentemente sem rastreamento em estágios iniciais)
```

### 4.4 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail, nome de contato, CPF, telefone
- **Substituir por:** ID interno anonimizado (hash SHA-256 do `account_id` ou `order_id`)
- **Manter:** datas, MRR, canais, campanhas, IDs de sessão não identificáveis

### 4.5 Formulário de onboarding

```
1. Quais canais pagos você opera e qual o investimento mensal médio por canal?
2. Qual é o modelo de atribuição atual (last-click, data-driven, outro)?
3. Qual é o ciclo médio de compra do seu cliente? (SMB vs. Mid-Market vs. Enterprise)
4. Qual % das suas conversões é atribuída a Google Search branded?
   (Se > 40%, há provável viés de atribuição — este é o primeiro diagnóstico a confirmar)
5. Você sente que LinkedIn parece caro mas seus melhores clientes vêm de lá?
6. Qual é a principal decisão de budget que esta análise precisa subsidiar?
```

---

## 5. Output Specification

### Entregável 1 — Mapa de Jornadas de Conversão
**Formato:** PDF (máx. 10 páginas)
**Conteúdo:**
- Distribuição de jornadas por número de touchpoints (em B2B SaaS: mediana de 4–8 touchpoints)
- Sequências de canal mais frequentes até a conversão por segmento (SMB vs. Mid-Market)
- Janela temporal média por jornada (ciclo real de compra por segmento)
- Proporção de jornadas com branded search como touchpoint final
- Comparação de jornadas de contas de alto MRR vs. baixo MRR

### Entregável 2 — Análise Comparativa de Atribuição com Tratamento de Branded Search
**Formato:** PDF + XLSX

**Análise de branded search (diagnóstico prioritário para B2B SaaS):**

```
Diagnóstico de viés de branded search:
  1. Proporção de conversões com branded search como touchpoint final
  2. Comparação: leads de branded search com vs. sem touchpoints anteriores
  3. Se branded search > 40% das conversões em last-click: confirmar viés

Protocolo de separação:
  1. Branded search tratado como "custo de fechamento", não de aquisição
  2. CAC recalculado excluindo branded search do numerador de aquisição
  3. Crédito redistribuído para canais que iniciaram a jornada
```

| Canal | Crédito last-click | Crédito ajustado | Delta | MRR associado | ROAS real (em MRR) |
|---|---|---|---|---|---|
| Google Search (branded) | X% | X% | -Xpp | R$ X | X.Xx |
| Google Search (non-branded) | X% | X% | -Xpp | R$ X | X.Xx |
| LinkedIn Ads | X% | X% | +Xpp | R$ X | X.Xx |
| Orgânico / SEO | X% | X% | +Xpp | R$ X | X.Xx |

### Entregável 3 — Simulação de Cenários de Realocação
**Formato:** seção dentro do PDF + aba XLSX interativa
**Conteúdo:** 3 cenários de realocação de budget com estimativa de impacto em novos contratos e MRR:
- Cenário conservador: realocação de até 15% do budget total
- Cenário base: realocação de 15–30%
- Cenário agressivo: realocação de 30%+

### Entregável 4 — Recomendação Executiva
**Formato:** slide deck de 5 slides
**Conteúdo:**
- O índice de misalocação identificado (% do budget no canal errado, incluindo branded search inflado)
- A realocação recomendada com priorização
- Estimativa de impacto em MRR de novos contratos nos próximos 90 dias
- Próximos passos operacionais

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada com consentimento). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 3 modelos de atribuição comparados (incluindo o modelo atual do cliente)
- [ ] Diagnóstico de branded search completo: proporção, impacto e CAC recalculado
- [ ] Todas as jornadas com mais de 1 touchpoint mapeadas no período analisado
- [ ] Pelo menos 3 cenários de realocação simulados com metodologia documentada
- [ ] ROAS real estimado em MRR (não apenas em leads) para cada canal ativo

### Critérios de conformidade
- [ ] Nenhum dado pessoal identificável em qualquer entregável
- [ ] Declaração de tratamento de dados conforme LGPD

### Critérios de entrega
- [ ] Todos os documentos entregues via Google Drive
- [ ] Sessão de handoff realizada com o decisor de budget presente
- [ ] Gravação enviada ao cliente em até 24h

### Critério de aceite formal
- [ ] Cliente confirma aceite por e-mail em até 5 dias úteis após o handoff

---

## 7. Cronograma padrão

```
Dia 0    → Contrato assinado + pagamento confirmado
Dia 1    → Formulário de onboarding enviado
Dia 2    → Prazo limite para recebimento dos inputs
           ⚠ Se inputs não chegarem até Dia 3, task é suspensa e cliente notificado

Dia 3–4  → Mapeamento de jornadas (janela de 90 dias) + diagnóstico de branded search
Dia 5–6  → Construção dos modelos de atribuição e cálculo de crédito por canal (com branded separado)
Dia 7    → Simulação de cenários de realocação com impacto em MRR
Dia 8    → Redação do relatório e slide deck executivo
Dia 9    → Revisão interna
Dia 10   → Envio dos entregáveis + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier         | Condição                                                                           | Preço-base   |
| ------------ | ---------------------------------------------------------------------------------- | ------------ |
| **Standard** | Até 4 canais, dados de GA4 estruturados, janela de 90–180 dias                     | R$ [X]       |
| **Complex**  | 5+ canais, dados fragmentados, múltiplos domínios ou produtos                      | R$ [1,4X]    |
| **Custom**   | Atribuição cross-device, múltiplos países, integração com CRM para MRR por jornada | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega dos entregáveis principais (antes do handoff).

---

## 9. Protocolos de Exceção

### 9.1 Dados insuficientes para modelagem data-driven
Se o volume de conversões for inferior ao mínimo estatístico para modelos data-driven (< 600 conversões no período — comum em ciclos B2B longos), a Conectivo:
1. Notifica o cliente em até 24h após validação dos dados
2. Oferece análise com modelos baseados em posição (linear, time-decay, U-shaped) como alternativa
3. Documenta a limitação explicitamente no relatório

### 9.2 Branded search > 60% das conversões em last-click
Grau severo de viés de atribuição. Task é pausada para alinhamento antes de continuar — a análise requer que o cliente entenda que o resultado principal será a revisão do CAC de Google Search, não apenas a redistribuição de budget.

### 9.3 Divergência entre dados de plataforma e CRM
Se houver divergência > 20% entre conversões reportadas pelas plataformas e o CRM, task é pausada para alinhamento — a análise de atribuição requer uma fonte de verdade definida.

### 9.4 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task se viabilidade incerta
    │
MÍDIA-001 (esta task)
    │
    ├──→ AQUIS-002: Cohort Analysis por Canal   [aprofundar NRR por canal após realocação]
    ├──→ CONT-001: Atribuição de Conteúdo       [se canais orgânicos e de conteúdo forem relevantes]
    └──→ OPS-001: Test & Learn Framework        [para testar realocações recomendadas com rigor estatístico]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: tratamento de branded search, fontes típicas SaaS, janela de 90 dias, ROAS em MRR, protocolo de branded search severo |
