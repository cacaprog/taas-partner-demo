## EXPAN-001
# Task Spec: LTV e Segmentação de Clientes
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           EXPAN-001
Versão:       1.1.0
Domínio:      Expansão / CRM
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         2
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. Substitui o documento base (v1.0.0) para este ICP.
> O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Operações de e-commerce com recorrência tendem a tratar a base de clientes como um bloco homogêneo. A comunicação é a mesma para quem comprou duas vezes e para quem compra todo mês há dois anos. O esforço de retenção é distribuído de forma igual — independentemente de quanto cada cliente representa na receita real e potencial.

Sem LTV calculado por segmento, todas as decisões de CRM são baseadas em comportamento passado recente — que é um proxy ruim para valor futuro. E sem saber quem são os Champions, os clientes em risco de alto valor e os dormentes com potencial, o time de CRM opera no escuro.

**Esta task responde:** quem são os clientes que realmente sustentam o negócio — e o que você deveria fazer diferente para cada grupo?

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head de CRM, Head de E-commerce, Diretor de Retenção |
| **Base de clientes** | Mínimo 300 clientes ativos com histórico de 12+ meses |
| **Plataforma** | VTEX, Shopify ou Nuvemshop com histórico de pedidos estruturado |
| **Verticais** | Beleza, moda, pet, casa & decoração, alimentos, suplementos |
| **Momento** | Crescer a base está ficando mais caro sem resultado proporcional; ticket médio caindo |
| **Sinal de compra** | "Tenho clientes VIP mas não sei exatamente quem são" ou "minha base está parada, ninguém recompra" |

---

## 3. Escopo

### O que esta task faz

- Constrói features RFM calibradas para a vertical do cliente (escalas de recência e frequência ajustadas por ciclo de compra)
- Projeta LTV com horizonte de 12 e 24 meses por cliente e por segmento
- Entrega segmentação acionável com 6 grupos e estratégia distinta para cada
- Identifica o perfil do cliente de alto LTV como insumo para aquisição e ICP de mídia

### O que esta task **não** faz

- Não executa as campanhas de CRM para cada segmento
- Não configura automações no ESP (Klaviyo, RD Station)
- Não substitui análise de churn prediction (ver RETEN-001)

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para e-commerce

| Input | Descrição | Formato aceito |
|---|---|---|
| **Histórico de pedidos (24 meses)** | Compras com data, valor, status e itens — mínimo 12 meses | CSV, Parquet, VTEX export |
| **Cadastro de clientes** | Status, data de primeiro pedido, canal de aquisição (se disponível) | CSV, XLSX |
| **CAC por canal** | Custo de aquisição por canal de origem — para calcular LTV:CAC | CSV, XLSX |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Dados de ESP (abertura, clique por cliente) | Impossibilita enriquecimento do RFM com sinal de engajamento digital |
| Histórico de devoluções por cliente | Impossibilita cálculo de receita líquida por cliente |
| Dados de clube/assinatura | Impossibilita distinguir assinantes de compradores eventuais no mesmo segmento |
| Categorias compradas por pedido | Impossibilita análise de concentração de categoria como fator de risco |

### 4.3 Definição de RFM calibrada para e-commerce

```
R — Recência: dias desde o último pedido
  Calibrar a escala por vertical:
    Beleza / suplementos / pet (ciclo curto):
      R5=0–30d | R4=31–60d | R3=61–90d | R2=91–180d | R1=180d+
    Moda / casa & decoração (ciclo longo):
      R5=0–60d | R4=61–120d | R3=121–180d | R2=181–365d | R1=365d+

F — Frequência: número de pedidos em 12 meses
  Calibrar pelo percentil da base (não por valor absoluto):
    F5 = top 10% da base por frequência
    F1 = bottom 20%

M — Valor monetário: receita total nos últimos 12 meses
  Usar janela de 12 meses, não histórico completo —
  evita viés de clientes antigos com muitos pedidos de baixo valor
  vs. clientes novos de alto ticket
```

### 4.4 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail, nome completo, CPF, telefone, endereço
- **Manter:** `customer_id` anonimizado, datas, valores, categorias, canal de aquisição
- **Score file operacional** pode conter identificadores para uso interno de CRM — sem PII sensíveis

### 4.5 Formulário de onboarding

```
1. Você já tem alguma segmentação de clientes hoje? Como foi construída?
2. Qual é o ticket médio e a frequência de compra esperada para um bom cliente?
3. Você tem clube ou assinatura? Os assinantes estão identificados na base de pedidos?
4. Qual é o principal uso esperado da segmentação: CRM, mídia paga, CS, pricing?
5. Qual vertical(is) você opera? (define a calibração do RFM)
6. Você tem ESP com histórico de eventos? (Klaviyo / RD Station)
```

---

## 5. Output Specification

### Entregável 1 — Mapa de Segmentos com LTV Projetado
**Formato:** PDF + XLSX

**Segmentos entregues — específicos para e-commerce com recorrência:**

| Segmento | Critério RFM | Ação recomendada |
|---|---|---|
| **Champions** (R5F5M5) | Top de recência, frequência e valor | Programa de embaixadores, acesso antecipado a lançamentos, frete prioritário |
| **Loyal Customers** (R4-5, F4-5, M3-5) | Alta fidelidade, bons compradores | Clube de fidelidade, benefícios progressivos, upsell de plano superior de assinatura |
| **Potential Loyalists** (R4-5, F2-3, M2-4) | Recentes, engajados, frequência ainda baixa | Sequência de ativação pós-segunda compra, incentivo de frequência |
| **At Risk** (R2-3, F3-5, M3-5) | Bons clientes que estão esfriando | Campanha de reengajamento urgente — "sentimos sua falta" |
| **Hibernating** (R1-2, F1-2, M1-3) | Inativos com histórico fraco | Campanha de última chance + avaliação de custo de reativação |
| **Lost** (R1, F1-2, M1-2) | Inativos sem potencial de retorno | Nenhuma intervenção — limpeza de base para melhorar deliverability |

### Entregável 2 — Score File de Segmentação
**Formato:** CSV

| Coluna | Descrição |
|---|---|
| customer_id | ID anonimizado |
| segment | Nome do segmento (Champions, Loyal Customers, etc.) |
| ltv_12m | LTV projetado em 12 meses |
| ltv_24m | LTV projetado em 24 meses |
| rfm_score | Score composto RFM (calibrado pela vertical) |
| recency_score | Score de recência (R1–R5) |
| frequency_score | Score de frequência (F1–F5) |
| monetary_score | Score de valor (M1–M5) |
| top_category | Categoria mais comprada (para personalização) |
| is_subscriber | Flag: é assinante ativo do clube? |
| recommended_action | Ação de CRM recomendada |

### Entregável 3 — Perfil do Cliente de Alto LTV
**Formato:** seção no PDF
**Conteúdo:** características de canal de aquisição, categoria de entrada, frequência de compra, comportamento com e-mail e ticket médio dos clientes Champions e Loyal — insumo para estratégia de mídia e ICP de aquisição.

### Entregável 4 — Relatório Executivo
**Formato:** PDF (máx. 15 páginas)
**Conteúdo inclui:**
- Distribuição de receita por segmento (concentração: normal que top 20% represente 60–70% da receita)
- LTV:CAC por canal de aquisição cruzado com segmento de destino
- Oportunidade de migração: Potential Loyalists → Loyal Customers (impacto em receita)
- Receita em risco no segmento At Risk (candidatos a RETEN-001)

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 6 segmentos identificados e nomeados com estratégia distinta
- [ ] Calibração de RFM documentada por vertical (escalas de recência e frequência declaradas)
- [ ] LTV projetado com metodologia declarada e intervalo de confiança para cada segmento
- [ ] 100% da base ativa segmentada no score file
- [ ] Perfil do cliente de alto LTV com mínimo de 5 features caracterizantes

### Critérios de conformidade
- [ ] Nenhum dado pessoal nos entregáveis analíticos
- [ ] Score file com apenas `customer_id` anonimizado na versão de análise

### Critérios de entrega
- [ ] Entregáveis via Google Drive
- [ ] Handoff com decisor de CRM e/ou marketing presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding
Dia 2    → Prazo para inputs

Dia 3–4  → EDA + construção de features RFM calibradas pela vertical
Dia 5–6  → Modelagem de LTV + clustering de segmentos
Dia 7    → Geração do score file + perfil de alto LTV
Dia 8    → Redação do relatório executivo
Dia 9    → Revisão interna
Dia 10   → Envio + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Base de 300–50k clientes, histórico 12–24 meses, VTEX com histórico estruturado | R$ [X] |
| **Complex** | Base de 50k–500k clientes, múltiplas verticais, dados de assinatura em sistema separado | R$ [1,4X] |
| **Custom** | 500k+ clientes, múltiplas marcas, integração com CDP | Sob consulta |

---

## 9. Protocolos de Exceção

### 9.1 Alta proporção de guest checkout (> 40%)
Se mais de 40% das compras não tiverem `customer_id` identificado, a segmentação cobre apenas a base identificada. Comunicar ao cliente e documentar como limitação — recomendar incentivo de cadastro.

### 9.2 Vertical com ciclo de compra muito longo (> 180 dias)
RFM padrão não se aplica bem — calibrar manualmente as escalas e documentar a metodologia alternativa no relatório.

### 9.3 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
EXPAN-001 (esta task)
    │
    ├──→ RETEN-001: Churn Prediction             [proteger o segmento "At Risk"]
    ├──→ MÍDIA-001: Atribuição de Mídia          [usar perfil de alto LTV como target de mídia]
    └──→ AQUIS-002: Cohort por Canal             [cruzar canal de origem com segmento de destino]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: RFM calibrado por vertical, 6 segmentos acionáveis de e-commerce (Champions → Lost), score file com top_category e is_subscriber, LTV em janela de 12 meses |
