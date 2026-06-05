## DIAG-001
# Task Spec: Data Readiness Audit
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           DIAG-001
Versão:       1.1.0
Domínio:      Diagnóstico
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. O DIAG-001 varia pouco por ICP — as adaptações são
> pontuais e estão nos campos adicionais do formulário de onboarding e nos sinais
> de dados saudáveis vs. sinais de risco específicos deste segmento.
> O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

O escopo e problem statement seguem o padrão do documento base (DIAG-001 v1.0.0).

Em e-commerce com recorrência, há um risco específico que merece atenção adicional: a alta proporção de **guest checkout**. Bases com mais de 40% de compras não identificadas (sem `customer_id`) comprometem a modelagem de comportamento individual — e esse problema só é descoberto depois de contratar a task analítica seguinte, se o diagnóstico não for feito antes.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head de E-commerce, Diretor de CRM/Retenção |
| **Empresa** | E-commerce com recorrência — GMV R$5M–50M |
| **Plataforma** | VTEX (preferencial), Shopify, Nuvemshop |
| **Stack** | VTEX + Klaviyo/RD Station + GA4 + CRM (ou planilha) |
| **Momento** | Planeja um projeto de dados/ML mas tem dúvida sobre viabilidade técnica |
| **Sinal de compra** | Já tentou algo com dados antes e não chegou a lugar nenhum, ou quer começar com segurança |

---

## 3. Escopo

O escopo segue o padrão do documento base. As especificações de entrada e saída são idênticas. As adaptações estão no §4 (campos adicionais) e nas notas de avaliação específicas de e-commerce.

---

## 4. Input Contract — Adaptações para E-commerce

### 4.1 Campos adicionais a verificar no onboarding de e-commerce

```
Plataforma:
- Qual plataforma? (VTEX / Shopify / Nuvemshop) — define qualidade e estrutura da API de dados
- Os pedidos têm customer_id preenchido? Qual é a proporção de guest checkout?
  (> 40% de guest checkout é sinal de risco crítico para qualquer modelagem individual)

Integração plataforma ↔ ESP:
- A integração entre VTEX/Shopify e o ESP (Klaviyo, RD Station) está ativa e funcionando?
- Os eventos de e-mail (abertura, clique) são rastreados por customer_id ou apenas por e-mail?

Clube e assinatura:
- Se tem clube: o sistema de recorrência é nativo da plataforma ou externo?
- Se externo: os dados do clube estão integrados com o histórico de pedidos?
  (clube em planilha separada requer ETL manual — sinal de risco)

Campo de origem do cliente:
- O campo de canal de aquisição (UTM) está sendo gravado no pedido na plataforma?
  (essencial para AQUIS-002 e MÍDIA-001)

GA4:
- GA4 com enhanced e-commerce ativo? (eventos de add_to_cart, purchase, etc.)
- O User ID do GA4 está configurado para conectar sessão ao customer_id?
  (necessário para análise de jornada em CONT-001 e DIAG-001b)
```

### 4.2 Sinais de dados saudáveis para e-commerce com recorrência

```
✅ Histórico de pedidos:
   ≥ 18 meses com customer_id identificado (não apenas guest checkout)

✅ Taxa de identificação de compradores:
   ≥ 60% (compras com cadastro vs. guest)
   — abaixo disso, a modelagem de comportamento individual é limitada

✅ ESP com histórico de eventos:
   Abertura, clique e events de conversão por customer_id — mínimo 12 meses

✅ UTM no pedido:
   Campo de canal de origem gravado em ≥ 70% dos pedidos
   — necessário para AQUIS-002 e MÍDIA-001

✅ GA4 com enhanced e-commerce:
   Eventos de purchase conectados ao customer_id via User ID
```

### 4.3 Sinais de risco específicos de e-commerce

```
⚠️ Guest checkout > 40%:
   Impossibilita modelagem de comportamento individual.
   Diagnóstico: RETEN-001 e EXPAN-001 só operam sobre a base identificada.
   Recomendar incentivo de cadastro como ação paralela antes de task analítica.

⚠️ Clube em planilha separada sem integração:
   Requer ETL manual para qualquer análise.
   Diagnóstico: adicionar ao Remediation Roadmap com esforço estimado de integração.

⚠️ UTM ausente em > 30% dos pedidos:
   Impossibilita AQUIS-002 (cohort por canal) com cobertura adequada.
   Diagnóstico: recomendar configuração de UTM na plataforma antes de contratar AQUIS-002.

⚠️ Integração VTEX ↔ ESP inativa ou desatualizada:
   Impossibilita análise de influência de e-mail no comportamento de compra.
   Diagnóstico: reativar integração como pré-condição para CONT-001 e IA-001.
```

### 4.4 Formulário de onboarding — versão E-commerce

```
1. Qual problema de negócio você quer resolver com dados?
   (churn de assinantes / taxa de recompra baixa / ROAS não fecha / base parada?)
2. Qual plataforma você usa? (VTEX / Shopify / Nuvemshop / outra)
3. Qual % aproximado das suas compras são de clientes com cadastro vs. guest checkout?
4. Você tem ESP conectado à plataforma? Qual? (Klaviyo / RD Station / outro)
5. Você tem clube ou assinatura? O sistema é nativo da plataforma ou externo?
6. Você já tentou algum projeto de analytics antes? O que aconteceu?
7. Existe equipe técnica interna (analista, desenvolvedor)? Se sim, qual o nível?
```

---

## 5–11. Demais seções

Os demais itens do Task Spec (Output Specification, Acceptance Criteria, Cronograma, Precificação, Protocolos de Exceção, Dependências) seguem integralmente o padrão da versão base (DIAG-001 v1.0.0).

A única adaptação no Viability Assessment (Entregável 3) é calibrar os critérios de viabilidade com os sinais de risco listados no §4.3, mencionando explicitamente o impacto do guest checkout e da integração plataforma ↔ ESP na viabilidade de cada task.

---

## Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-24 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: campos adicionais de onboarding (plataforma, guest checkout, clube, UTM, ESP), sinais de dados saudáveis e sinais de risco específicos de e-commerce com recorrência |
