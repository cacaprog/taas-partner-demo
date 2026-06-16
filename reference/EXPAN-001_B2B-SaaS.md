## EXPAN-001
# Task Spec: LTV e Segmentação de Clientes
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           EXPAN-001
Versão:       1.1.0
Domínio:      Expansão / CRM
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

> Empresas de SaaS em crescimento tendem a tratar a base de contas como um bloco homogêneo. O esforço do CS é distribuído de forma igual — independentemente de quanto cada conta representa em MRR atual e potencial de expansão.

Sem LTV calculado por segmento e sem mapeamento de oportunidades de upsell, o CS não sabe onde focar. Protege contas que não têm risco e ignora oportunidades de expansão que estão paradas à espera de uma call.

Em B2B SaaS, a pergunta não é apenas "quem são os melhores clientes" — é "quais contas têm potencial de crescer dentro da nossa base, e quais estão em risco de contrair?"

**Esta task responde:** quem são as contas que sustentam o negócio, quais têm potencial de expansão não capturado, e o que você deveria fazer diferente para cada grupo.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head de CS, VP of Customer Success, CEO |
| **Base de contas** | Mínimo 200 contas ativas com histórico de 12+ meses |
| **Modelo de receita** | Assinatura mensal ou anual com MRR por conta registrado |
| **Momento** | CAC crescendo, MRR por conta estagnado, CS sem critério de priorização |
| **Sinal de compra** | "O CS não sabe em quais contas focar" ou "temos contas com potencial de upsell que nunca acionamos" |

---

## 3. Escopo

### O que esta task faz

- Calcula LTV por conta com horizonte de 12 e 24 meses, usando histórico real de expansão e contração
- Entrega Net LTV (MRR atual + expansão esperada - contração esperada) quando há dados históricos suficientes
- Constrói segmentação acionável com 5 grupos e estratégia distinta para cada
- Identifica oportunidades de expansão de conta: contas cujo porte ou uso indicam potencial de upsell não capturado
- Entrega perfil da conta de alto LTV como insumo para aquisição e posicionamento

> **Nota sobre unidade de análise:** a unidade em B2B SaaS é a **conta (empresa)**, não o contato. Um contato que sai não é churn — a conta que cancela é churn. Toda a modelagem usa `account_id` como unidade.

### O que esta task **não** faz

- Não executa as campanhas de CS ou upsell para cada segmento
- Não configura automações de marketing ou CRM
- Não substitui análise de churn prediction (ver RETEN-001)

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para B2B SaaS

| Input | Descrição | Formato aceito |
|---|---|---|
| **Histórico de contratos (24 meses)** | MRR por conta com datas, plano, upgrades, downgrades e cancelamentos | CSV, XLSX, Stripe/RecorrePay export |
| **Cadastro de contas** | Status, data de início, plano, segmento (SMB/Mid-Market/Enterprise), vertical | CSV, XLSX |
| **CAC por canal** | Custo de aquisição por canal de origem — para calcular LTV:CAC por segmento | CSV, XLSX |
| **Dados de uso do produto** | Atividade por conta: DAU, feature adoption, last login | Mixpanel / Amplitude / DB próprio |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| NPS/CSAT por conta | Impossibilita identificar contas com potencial de referral ou risco de saída |
| Histórico de interações com CS (QBRs, EBRs) | Impossibilita análise de correlação entre engajamento com CS e LTV |
| Número de usuários licenciados vs. ativos por conta | Impossibilita detectar oportunidade de expansão de seats |
| Segmento de vertical por conta | Churn e expansão variam por vertical — feature relevante na segmentação |

### 4.3 Definição de LTV para B2B SaaS

```
LTV simplificado (padrão):
  LTV = MRR × (1 / Churn Rate mensal da coorte correspondente)

Net LTV (quando há histórico de expansão):
  Net LTV = MRR atual + expansão esperada (upsell/cross-sell histórico) - contração esperada
  → Requer dados de histórico de expansão por coorte para ser calculado

LTV por conta vs. LTV por contato:
  Unidade de análise: CONTA (account_id)
  Um contato que sai não é churn — a conta que cancela é churn.
```

### 4.4 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail de contato, CPF, nome de pessoa física
- **Manter:** `account_id` anonimizado, MRR, plano, segmento, dados de uso agregados por conta
- **Nota:** nome da empresa pode ser mantido no score file operacional para uso pelo CS — remover apenas em versões analíticas compartilhadas externamente

### 4.5 Formulário de onboarding

```
1. Você já tem alguma segmentação de contas hoje? Como foi construída?
2. Qual é o MRR médio por conta e qual a faixa de MRR dos seus contratos?
3. Você tem claro quais contas têm potencial de upsell? O CS identifica isso de alguma forma?
4. Qual é o principal uso esperado da segmentação: priorização do CS, upsell, mídia, pricing?
5. Você tem histórico de expansão (upgrade de plano ou aumento de seats)? Em que % das contas?
6. Qual é o seu NRR atual? (se souber)
```

---

## 5. Output Specification

### Entregável 1 — Mapa de Segmentos com LTV Projetado
**Formato:** PDF + XLSX

**Segmentos entregues — específicos para B2B SaaS:**

| Segmento                  | Critério                                                                                  | Ação recomendada                                                                  |
| ------------------------- | ----------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| **Champions**             | Alto MRR + alta adoção + histórico de expansão                                            | Programa de referência, case study, Advisory Board                                |
| **Growth Accounts**       | MRR médio, alta adoção, expansão recente ou potencial de seats                            | Proactive upsell pelo CS — plano superior ou mais seats                           |
| **At Risk — High Value**  | Alto MRR + baixa adoção ou queda recente                                                  | Intervenção imediata: QBR urgente + escalada para AE para renegociação preventiva |
| **Hibernating SMB**       | Baixo MRR + baixa adoção                                                                  | Sequência automatizada de feature adoption + avaliação de custo de retenção       |
| **Expansion Opportunity** | MRR atual baixo, mas porte da empresa >> plano atual, ou usage atingindo limites do plano | Proactive expansion call pelo CS ou AE                                            |

### Entregável 2 — Score File de Segmentação
**Formato:** CSV

| Coluna | Descrição |
|---|---|
| account_id | ID anonimizado da conta |
| account_name | Nome da empresa (para uso operacional do CS) |
| account_segment | SMB / Mid-Market / Enterprise |
| segment | Nome do segmento (Champions, Growth Accounts, etc.) |
| mrr | MRR atual |
| ltv_12m | LTV projetado em 12 meses |
| ltv_24m | LTV projetado em 24 meses |
| net_ltv_12m | Net LTV (com expansão esperada) — quando dados disponíveis |
| expansion_opportunity | flag: há potencial de upsell não capturado? |
| recommended_action | Ação de CS recomendada |
| cs_owner | Responsável de CS pela conta |

### Entregável 3 — Perfil da Conta de Alto LTV
**Formato:** seção no PDF
**Conteúdo:** características de vertical, porte, plano inicial, canal de aquisição e comportamento de uso das contas de maior valor — insumo para estratégia de aquisição e ICP.

### Entregável 4 — Relatório Executivo
**Formato:** PDF (máx. 15 páginas)
**Conteúdo inclui:**
- NRR e GRR atuais com decomposição por segmento
- MRR de expansão potencial na base atual (não capturado)
- Distribuição de MRR por segmento (concentração de receita)
- Recomendações de alocação de esforço do CS por segmento

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 5 segmentos identificados e nomeados com estratégia distinta
- [ ] LTV projetado com metodologia declarada e intervalo de confiança para cada segmento
- [ ] 100% da base ativa segmentada no score file
- [ ] Perfil da conta de alto LTV com mínimo de 5 features caracterizantes
- [ ] NRR e GRR calculados como métricas de referência do relatório

### Critérios de conformidade
- [ ] Score file operacional pode conter account_name; score file analítico usa apenas account_id anonimizado
- [ ] Relatório executivo sem dados de contato individual

### Critérios de entrega
- [ ] Entregáveis via Google Drive
- [ ] Handoff com head de CS e/ou decisor de CRM presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding
Dia 2    → Prazo para inputs

Dia 3–4  → EDA + construção de features RFM e de uso do produto
Dia 5–6  → Modelagem de LTV (simplificado e Net LTV) + clustering de segmentos
Dia 7    → Geração do score file + identificação de oportunidades de expansão
Dia 8    → Redação do relatório executivo com NRR/GRR decompostos
Dia 9    → Revisão interna
Dia 10   → Envio + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Base de 200–2.000 contas, histórico 12–24 meses, MRR por conta disponível | R$ [X] |
| **Complex** | Base de 2.000–20.000 contas, múltiplos planos, dados de uso fragmentados | R$ [1,4X] |
| **Custom** | 20.000+ contas, modelagem por vertical, integração com CS platform | Sob consulta |

---

## 9. Protocolos de Exceção

Seguir protocolos padrão de OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
EXPAN-001 (esta task)
    │
    ├──→ RETEN-001: Churn Prediction             [proteger o segmento "At Risk — High Value"]
    ├──→ MÍDIA-001: Atribuição de Mídia          [usar perfil da conta de alto LTV como target]
    └──→ AQUIS-002: Cohort por Canal             [cruzar canal de origem com segmento de destino]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: unidade de análise por conta, Net LTV, segmentos SaaS (Champions, Growth, At Risk, Hibernating, Expansion Opportunity), score file com colunas de CS |
