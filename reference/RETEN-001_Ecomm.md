## RETEN-001
# Task Spec: Churn Prediction + Win-Back
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           RETEN-001
Versão:       1.1.0
Domínio:      Retenção
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         1
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência (clube ou recompra frequente). Substitui o documento base
> (v1.0.0) para este ICP. O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Churn em e-commerce com recorrência raramente aparece com aviso. O assinante foi esfriando — parou de abrir e-mails, pausou a assinatura, fez uma devolução — e a empresa só soube quando o cancelamento chegou. O custo não é só a receita perdida: é o CAC já gasto que virou despesa sem retorno.

Além do churn ativo, toda operação de e-commerce com recorrência tem um segundo problema escondido: uma base de inativos que já conhece o produto e a marca, mas nunca foi reativada de forma segmentada. Essa base vale mais do que parece — e custa muito menos do que adquirir clientes novos.

**Esta task entrega dois modelos conectados:** predição antecipada de churn (clube ou recompra) com 60+ dias de antecedência, e segmentação de win-back por probabilidade de reativação, valor histórico e motivo de saída.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | Head de E-commerce, CMO, Diretor de CRM/Retenção |
| **Plataforma** | VTEX (preferencial), Shopify, Nuvemshop |
| **GMV anual** | R$5M–50M |
| **Modelo de receita** | Clube/assinatura ou recompra frequente |
| **Stack** | VTEX + Klaviyo/RD Station + GA4 + CRM (ou planilha) |
| **Momento** | Churn de assinantes subindo; base de inativos crescendo sem estratégia de reativação |
| **Sinal de compra** | "Meu churn subiu e não sei o motivo" ou "tenho inativos que nunca foram reativados de forma inteligente" |

---

## 3. Escopo

### O que esta task faz

**Modelo de churn prediction:**
- Identifica, com 60+ dias de antecedência, quais clientes/assinantes têm maior probabilidade de churn — com score, tier de risco e os principais sinais que dispararam o alerta
- Prioriza a intervenção por: score de risco × ticket médio × tempo de assinatura
- Score file formatado para importação no ESP do cliente (Klaviyo, RD Station)

**Modelo de win-back:**
- Segmenta inativos em 5 grupos com estratégia, canal e timing distintos
- Foco em inativos recentes (90–365 dias) — taxa de reativação cai significativamente após 1 ano

### O que esta task **não** faz

- Não executa as intervenções (ver IA-001)
- Não configura fluxos de automação no ESP ou plataforma
- Não acessa sistemas do cliente diretamente — trabalha com extrações
- Não substitui estratégia de CRM ou programa de fidelidade

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para e-commerce

| Campo | Fonte | Formato | Observação |
|---|---|---|---|
| **Histórico de pedidos (24 meses)** | VTEX / plataforma | CSV, Parquet | `order_id`, `customer_id`, `date`, `value`, `status`, `items` |
| **Status de assinatura (se clube)** | Sistema de recorrência | CSV | `subscription_id`, `start_date`, `status`, `cancel_date`, `cancel_reason` |
| **Histórico de e-mail (12 meses)** | Klaviyo / RD Station | CSV | `email`, `sent`, `open`, `click`, `date` por campanha |
| **Histórico de suporte (se disponível)** | Help desk / CRM | CSV | `ticket_id`, `date`, `status`, `category` — proxy de insatisfação |

### 4.2 Inputs desejáveis

| Campo | Por que agrega |
|---|---|
| Dados de navegação (sessões, páginas visitadas) | Queda em engajamento no site precede cancelamento |
| Histórico de devoluções | Alta taxa de devolução é preditor forte de churn |
| Categorias compradas por pedido | Concentração em uma única categoria = risco de substituição |
| NPS ou CSAT histórico | Quando disponível, é preditor de alto peso |
| Histórico de promoções usadas | Clientes que só compram em promoção têm LTV menor e churn maior |

### 4.3 Definição de churn para e-commerce

> Em e-commerce com recorrência existem dois tipos de churn com dinâmicas diferentes. Definir qual modelar — ou modelar separadamente.

```
Tipo A — Churn de assinatura (clube/recorrência explícita):
  Label: subscription_status mudou para "cancelled" ou "churned"
  Janela: evento ocorreu nos próximos 30 dias
  Vantagem: label limpo, sem ambiguidade

Tipo B — Churn de recompra (recorrência implícita, sem assinatura):
  Label: cliente não fez pedido em N dias após o intervalo médio de recompra
  Fórmula: avg_purchase_cycle_days × 2 (dobro do ciclo médio)
  Exemplo: cliente compra em média a cada 45 dias → churn se não comprar em 90 dias
  Atenção: calibrar N por categoria — ciclo de beleza ≠ ciclo de eletrodoméstico

Recomendação: se o cliente tem clube, modelar Tipo A primeiro.
Se não tem clube, modelar Tipo B com janela calibrada por categoria.
Nunca misturar os dois no mesmo label sem uma flag de tipo.
```

### 4.4 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail, nome completo, CPF, telefone, endereço
- **Substituir por:** `customer_id` anonimizado (hash SHA-256)
- **Manter:** datas, valores, categorias, flags de comportamento, status de assinatura

### 4.5 Formulário de onboarding

```
1. Como você define churn no seu negócio? (cancelamento de clube / 90 dias sem compra / outro?)
2. Qual é a taxa de churn mensal atual que você observa?
3. Qual plataforma você usa? (VTEX / Shopify / Nuvemshop) — a integração com o ESP está ativa?
4. Qual ESP você usa para e-mail? (Klaviyo / RD Station / outro)
5. Você tem dados de motivo de cancelamento registrados para ex-assinantes?
6. Quem vai operar o output do modelo? (analista de CRM, gestor de retenção, agência?)
```

---

## 5. Output Specification

### Entregável 1 — Modelo de Churn Prediction
**Formato:** modelo serializado (.pkl) + score file (.csv)

**Score file — colunas padrão + adaptações e-commerce:**

| Coluna | Descrição |
|---|---|
| customer_id | ID anonimizado |
| churn_probability | Probabilidade de churn (0.0–1.0) |
| risk_tier | critical / high / medium / low |
| top_signal_1 | Principal sinal de risco (ex: "Sem abertura de e-mail há 45 dias") |
| top_signal_2 | Segundo sinal |
| top_signal_3 | Terceiro sinal |
| customer_segment | VIP / regular / at_risk_of_losing_value (baseado em RFM) |
| avg_order_value | Ticket médio histórico (para priorização de intervenção) |
| days_overdue | Quanto o cliente está "atrasado" em relação ao ciclo médio de recompra |
| top_category | Categoria mais comprada (personalização da intervenção) |
| last_promo_used | Última promoção usada (orienta o tipo de oferta de retenção) |
| subscription_tenure | Tempo como assinante (clientes mais antigos = maior impacto financeiro do churn) |
| recommended_action | Ação sugerida para o tier |
| score_date | Data de geração |

### Entregável 2 — Dashboard Operacional de Churn
**Formato:** link de dashboard (Looker Studio ou similar)
**Conteúdo:**
- Total de clientes por tier de risco, evolução semanal
- Lista priorizada de `critical` e `high` ordenada por: score × ticket médio
- KPIs de retenção: churn de assinantes atual, taxa de recompra, receita em risco
- Alertas de pausa de assinatura acionados no período

### Entregável 3 — Segmentação de Win-Back
**Formato:** segmentação (.csv) + relatório de segmentos (.pdf)

| Segmento | Critério | Abordagem | Canal |
|---|---|---|---|
| Reativação de alto valor | LTV histórico > média da base AND inativo há 90–180 dias | Oferta personalizada com produto da categoria favorita + desconto moderado (10–15%) | E-mail 1:1 + WhatsApp se disponível |
| Ex-assinantes recentes | Cancelou clube há < 60 dias | Sequência de win-back com benefício de retorno (ex: frete grátis no 1º mês) | E-mail sequência 3 touchpoints em 2 semanas |
| Inativos médios | Inativo há 180–365 dias, LTV médio | Campanha de reengajamento com conteúdo + oferta leve | E-mail campanha + fluxo de nutrição |
| Inativos antigos | Inativo há > 365 dias | Campanha de última chance antes de limpar da base ativa | E-mail único — se não responder, mover para lista suprimida |
| Não vale o esforço | LTV histórico < custo estimado de reativação OU cancelou por "produto ruim" / "não era o que esperava" | Nenhuma intervenção ativa | — |

### Entregável 4 — Relatório Técnico e Executivo
**Formato:** PDF (máx. 20 páginas)
**Conteúdo:**
- Taxa de churn atual vs. detectável com 60 dias de antecedência
- Performance do modelo (AUC-ROC, Precision no segmento VIP) com interpretação executiva
- Análise dos principais sinais preditivos de churn nesta base
- Estimativa de receita protegível com ação proativa nos próximos 90 dias
- Estimativa de receita recuperável da base inativa via win-back (segmentos 1 e 2)

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos — calibrados para e-commerce

| Critério | Threshold | Justificativa |
|---|---|---|
| AUC-ROC | ≥ 0.78 | Bases de e-commerce têm mais dados comportamentais — modelo deve performar melhor |
| F1-score | ≥ 0.65 | Mantém |
| Precision no segmento VIP | ≥ 0.70 | Erro em cliente de alto valor tem custo maior — exigir mais do modelo neste subgrupo |
| Cobertura de clientes ativos | ≥ 95% | Documentar clientes sem histórico suficiente para pontuar |

### Critérios de conformidade
- [ ] Score file contém apenas `customer_id` anonimizado — sem nome, e-mail ou CPF
- [ ] Relatório contém apenas métricas agregadas

### Critérios de entrega
- [ ] Score file em formato compatível com o ESP do cliente (Klaviyo / RD Station)
- [ ] Dashboard acessível com permissão de visualização para o cliente
- [ ] Handoff com gestor de CRM/retenção presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato assinado + pagamento confirmado
Dia 1    → Formulário de onboarding enviado
Dia 2    → Prazo para inputs

Dia 3–4  → EDA, validação de qualidade, definição de label (Tipo A ou B, calibrado por categoria)
Dia 5–6  → Feature engineering com features de comportamento, e-mail e assinatura + modelagem
Dia 7    → Acceptance Gate (5 thresholds calibrados para e-commerce)
Dia 7–8  → Segmentação de win-back em 5 grupos
Dia 8–9  → Dashboard + geração do score file com colunas de e-commerce
Dia 9    → Redação do relatório executivo em linguagem de churn/recompra/LTV
Dia 10   → Revisão interna + envio dos entregáveis
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Até 50k clientes ativos, VTEX ou Shopify com histórico 12–24 meses, ESP integrado | R$ [X] |
| **Complex** | 50k–500k clientes, dados fragmentados, clube em sistema separado sem integração | R$ [1,4X] |
| **Custom** | 500k+ clientes, múltiplos modelos por categoria, integração em tempo real | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega.

**Re-scoring:** o modelo envelhece em 90 dias. Re-scoring contratado separadamente com tier reduzido.

---

## 9. Protocolos de Exceção

### 9.1 Alta proporção de guest checkout (> 40%)
Se mais de 40% das compras não tiverem `customer_id` identificado, o modelo opera apenas sobre a base identificada. Comunicar ao cliente antes de iniciar com estimativa de impacto na cobertura. Recomendar incentivo de cadastro como ação paralela.

### 9.2 Clube em planilha separada sem integração
Requer ETL manual — acionar o protocolo de inputs incompletos (OPS-RUNBOOK-001 §9.1) e estimar esforço adicional de extração antes de iniciar.

### 9.3 AUC-ROC abaixo do acceptance criteria
Se o modelo não atingir AUC-ROC ≥ 0.78 após 3 iterações: oferecer (a) análise de regras heurísticas baseadas em RFM como alternativa, ou (b) extensão de 5 dias para coleta de dados adicionais.

### 9.4 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
RETEN-001 (esta task)
    │
    ├──→ IA-001: Agente de Monitoramento de Churn    [automação das intervenções com lógica de e-commerce]
    ├──→ EXPAN-001: LTV e Segmentação               [aprofundar segmentação RFM após o modelo]
    └──→ OPS-001: Test & Learn Framework            [testar eficácia das ações de retenção por segmento]
```

---

## 11. Feature Engineering — Referência Completa

### Features de comportamento de compra

```
Recência:
- days_since_last_order         → dias desde o último pedido
- days_since_last_open_email    → dias desde a última abertura de e-mail
- is_overdue_by_avg_cycle       → está atrasado em relação ao ciclo médio de recompra?

Frequência:
- orders_last_90d               → pedidos nos últimos 90 dias
- orders_last_180d              → pedidos nos últimos 180 dias
- order_frequency_trend         → frequência está crescendo, estável ou caindo?

Valor:
- avg_order_value               → ticket médio histórico
- aov_trend                     → ticket médio está caindo?
- revenue_last_90d              → receita concentrada no período recente
- revenue_last_365d

Engajamento com comunicação:
- email_open_rate_30d           → taxa de abertura nos últimos 30 dias
- email_open_rate_trend         → estava abrindo e parou?
- days_since_last_click         → último clique em e-mail

Comportamento de assinatura (se clube):
- subscription_tenure_months    → tempo como assinante
- n_pauses                      → número de pausas — preditor forte
- days_since_last_pause         → pausa recente = risco iminente
- has_downgraded_plan           → downgrades precedem cancelamento

Sinais de insatisfação:
- n_returns_last_180d           → devoluções recentes
- n_support_tickets_last_90d    → tickets abertos recentemente
- has_open_complaint            → reclamação aberta = risco crítico
```

### Features a evitar (data leakage em e-commerce)

```
NUNCA usar como feature preditiva:
- cancel_reason                       → gerado APÓS o churn — vaza o label
- last_order_status = "returned"      → devolução do ÚLTIMO pedido pode ser pós-churn
- subscription_end_date               → vaza diretamente o label de churn
- campos preenchidos pelo CS após contato de cancelamento
```

---

## 12. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: tipos A/B de churn, input contract VTEX+ESP, feature engineering comportamental, acceptance gate calibrado, score file com colunas de CRM, win-back em 5 segmentos |
