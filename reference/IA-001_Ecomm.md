## IA-001 — Agente de Monitoramento de Churn
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```yaml
task_id: IA-001
versao: 1.1.0
dominio: Retenção / IA Operacional
tier: IA (Sistema Entregável)
icp: E-commerce com recorrência (GMV R$5M–50M)
status: active
prerequisito: RETEN-001
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. As adaptações principais estão na lógica de intervenção
> por segmento RFM e nas regras especiais de e-commerce (pausa de assinatura,
> comprador apenas com promoção, concentração em uma categoria).
> O que não está explicitamente alterado segue o padrão da versão base.

---

### Problem Statement

> "Eu tenho o modelo de churn, mas a operação não age a tempo. Quando o time de CRM percebe o risco, o assinante já cancelou — ou o cliente recorrente já foi comprar em outro lugar."

Em e-commerce com recorrência, o modelo de churn entrega o score — mas a intervenção precisa ser personalizada: usar a categoria favorita do cliente, não oferecer mais desconto para quem só compra com desconto, e agir imediatamente quando alguém pausa a assinatura (que é o sinal mais forte de cancelamento iminente).

Este agente lê o score file de RETEN-001 e transforma em ações automatizadas no ESP — com lógica de personalização e regras específicas de e-commerce.

---

### Comprador Ideal

| Critério | Perfil |
|---|---|
| **Segmento** | E-commerce com recorrência — clube ou recompra frequente |
| **Base ativa** | 500+ clientes/assinantes ativos |
| **ESP** | Klaviyo, RD Station, ActiveCampaign ou similar com API |
| **Pré-requisito obrigatório** | Task RETEN-001 concluída (score file adaptado para e-commerce em produção) |
| **Sinal de compra** | "Temos o modelo, mas o CRM não executa a tempo" |

---

### Escopo

**O sistema faz:**
- Lê o score file gerado por RETEN-001 (versão e-commerce) em cadência semanal
- Classifica clientes em faixas de intervenção com lógica adaptada: score de churn + segmento RFM + sinais específicos (pausa, concentração de categoria, padrão de desconto)
- Dispara sequências de e-mail personalizadas por faixa via API do ESP, usando `top_category` e `last_promo_used` do score file
- Aplica regras especiais: não oferecer desconto adicional para clientes com padrão de compra apenas em promoção; adicionar recomendação de cross-sell para clientes com concentração alta em uma categoria
- Cria alertas para o time de CRM nos casos de alto valor
- Gera painel de acompanhamento semanal com métricas de e-commerce

**O sistema não faz:**
- Contato por WhatsApp (requer integração adicional não incluída no padrão)
- Substituir o julgamento humano para clientes VIP de alto valor
- Redesenhar a estratégia de retenção (escopo de RETEN-001)
- Garantir entregabilidade de e-mail (depende da reputação do domínio do cliente)

---

### Input Contract

**Obrigatórios:**
- Score file RETEN-001 (versão e-commerce) com colunas: `customer_id`, `churn_probability`, `risk_tier`, `customer_segment`, `avg_order_value`, `top_category`, `last_promo_used`, `subscription_tenure`, `days_overdue`
- Acesso de API ao ESP (escrita) — Klaviyo, RD Station ou similar
- Templates de e-mail por faixa de risco e segmento (co-criados na Semana 1)
- Definição de "cliente de alto valor" para alerta ao time de CRM (ex: LTV histórico > R$1.500)

**Desejáveis:**
- Histórico de interações no ESP (taxa de abertura por cliente — para personalização de horário de envio)
- Flag de opt-out de promoções (para não enviar desconto para clientes que optaram por não receber)
- Dados de navegação recente (páginas visitadas — enriquece a personalização)

**LGPD:**
- Dados pessoais processados apenas para fins de retenção — não compartilhados com terceiros
- Opt-out respeitado automaticamente via flag no ESP
- Logs de intervenção retidos por 12 meses e deletados sob solicitação

---

### Lógica de Intervenção — Específica para E-commerce

```yaml
tiers:
  critical:
    # E-commerce: clientes com assinatura ativa e score alto
    condition_override: "subscription_status == 'active' AND score >= 0.72"
    action_override:
      - type: email
        template: retention_ecomm_critical
        personalization_fields:
          - top_category       # Categoria favorita do cliente
          - last_promo_used    # Última promoção usada
          - subscription_tenure
        # Personalizar com produto da categoria favorita — não oferta genérica

  high:
    action_override:
      - type: email_sequence
        sequence_id: retention_high_ecomm
        # Sequência de 3 e-mails em 7 dias (não 1 e-mail único)
        personalization_fields:
          - top_category
          - days_overdue       # Quanto está atrasado em relação ao ciclo médio

special_rules:
  subscriber_pause_signal:
    # Pausa de assinatura é o sinal mais forte de cancelamento iminente
    condition: "n_pauses_last_90d >= 1 AND subscription_status == 'active'"
    escalate_to: cs_team
    add_tier: high
    note: "Pausas precedem cancelamento — não esperar o score subir para agir"

  single_category_buyer:
    # Cliente que compra apenas uma categoria é mais vulnerável a substituição
    condition: "top_category_concentration > 0.85 AND score >= 0.40"
    action: add_cross_sell_recommendation
    note: "Diversificação de categorias aumenta retenção — incluir produto de categoria adjacente"

  promo_only_buyer:
    # Clientes que compram apenas com promoção — não oferecer mais desconto
    condition: "promo_purchase_rate > 0.70"
    action_override:
      template: retention_ecomm_value  # Template de valor, não de desconto
    note: "Desconto adicional para cliente dependente de desconto piora a margem — reforçar valor"
```

---

### Output Specification

| # | Entregável | Formato | Conteúdo |
|---|---|---|---|
| 1 | **Sistema em produção** | Pipeline automatizado | Leitura de score, classificação com lógica e-commerce, disparo de sequências no ESP via API, log de ações |
| 2 | **Painel operacional semanal** | Dashboard | Intervenções por segmento RFM, taxa de resposta separada por assinantes vs. recorrentes, receita estimada protegida (score × avg_order_value × ciclos estimados), alertas de pausa acionados |
| 3 | **Playbook de intervenção** | PDF + Google Docs | Templates por faixa e regras especiais (pausa, concentração, promo-only), lógica de personalização por top_category |
| 4 | **Documentação técnica** | Markdown | Arquitetura, fluxo de dados, intervention_logic.yaml, guia de manutenção |
| 5 | **Handoff de operação** | Sessão gravada + checklist | Treinamento do time de CRM, como interpretar o painel, como fazer override manual, como ajustar templates |

**Métricas específicas do painel para e-commerce:**
- Intervenções por segmento RFM (Champions / Loyal / At Risk / Hibernating)
- Taxa de resposta separada: assinantes vs. compradores recorrentes
- Receita estimada protegida (score × avg_order_value × ciclos restantes estimados)
- Alertas de pausa de assinatura acionados no período
- Clientes `promo_only` ativos (para acompanhamento de margem)

---

### Cronograma

| Semana | Atividades |
|---|---|
| **1** | Discovery técnico, integração de APIs (ESP), co-criação de templates por segmento e regras especiais (pausa, cross-sell, valor vs. desconto) |
| **2** | Desenvolvimento do pipeline com lógica de intervenção de e-commerce, testes em sandbox com dados históricos |
| **3** | Deploy em produção, monitoramento supervisionado do primeiro ciclo semanal, ajustes finos |
| **4** | Painel operacional, documentação, handoff, primeiro ciclo autônomo ao vivo |

---

### Precificação

| Modalidade | Valor | Inclui |
|---|---|---|
| **Setup** | R$ 6.900 | 4 semanas, 1 ESP (Klaviyo ou RD Station), lógica de intervenção com regras especiais de e-commerce |
| **Setup Complex** | R$ 9.900 | Múltiplos ESPs, integração bidirecional com VTEX, lógica de cross-sell com catálogo de produtos |
| **Retainer mensal** | R$ 1.900/mês | Monitoramento, manutenção, ajuste de templates, 1 nova regra/mês |

*50% no início, 50% na entrega. Retainer com fidelidade mínima de 3 meses.*

---

### Protocolos de Exceção

| Situação | Protocolo |
|---|---|
| API do ESP fora do ar | Sistema pausa disparos, registra fila, retoma na próxima janela. Alerta enviado ao cliente |
| Score file atrasado | Sistema usa score anterior com flag de desatualização no painel |
| Taxa de opt-out > 5% em 30 dias | Revisão obrigatória de templates e frequência de envio antes de continuar disparos |
| Taxa de pausa de assinatura > 10% no período | Alerta especial ao time de CRM — verificar se há problema operacional (produto, logística) |
| Falha silenciosa (sem disparos) | Monitoramento de heartbeat diário com alerta por e-mail |

---

### Dependências e Fluxo

```
RETEN-001 — versão E-commerce (pré-requisito obrigatório)
    └── IA-001 — Agente de Monitoramento de Churn (versão E-commerce)
            ├── Alimenta: painel de retenção em EXPAN-001
            └── Recomendado em paralelo: OPS-001 (para testar variações de intervenção por segmento)
```

---

### Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2025-06-01 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: regras especiais (pausa de assinatura, concentração de categoria, promo-only buyer), personalização por top_category/last_promo_used, métricas de painel de e-commerce |
