## MÍDIA-001
# Task Spec: Atribuição de Mídia
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           MÍDIA-001
Versão:       1.1.0
Domínio:      Mídia Paga
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         1
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. Substitui o documento base (v1.0.0) para este ICP.
> O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Operações de e-commerce que investem em múltiplos canais tomam decisões de budget com base no ROAS reportado pelas plataformas — que é sempre last-click. O Google Shopping leva crédito pela conversão que o Meta iniciou. O remarketing parece extraordinário porque intercepta quem já estava decidido. E o e-mail, que frequentemente fecha o carrinho, fica invisível no relatório.

Em e-commerce com recorrência, há uma armadilha adicional: o **Performance Max**. A campanha agrega Search, Display, YouTube e Shopping numa única estrutura com atribuição opaca, gerando a maior fonte de inconsistência de atribuição do segmento. Quando a receita atribuída pelo PMax diverge mais de 30% da receita real na plataforma, toda a análise de ROAS está comprometida.

**Esta task responde objetivamente:** qual é o crédito real de cada canal na jornada de compra — não apenas quem apareceu por último — com recomendação concreta de realocação de budget.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head of Performance, Diretor de E-commerce |
| **Empresa** | E-commerce com recorrência — GMV R$5M–50M |
| **Investimento em mídia** | R$30k–150k/mês em canais pagos simultâneos |
| **Plataforma** | VTEX (preferencial) — fonte da verdade de receita para cruzamento |
| **Sinal de compra** | "O ROAS do Google não bate com o financeiro" ou "o Meta parece caro mas talvez seja ele que inicia as jornadas" |

---

## 3. Escopo

### O que esta task faz

- Mapeia todas as jornadas de conversão com touchpoints múltiplos no período analisado
- Trata o Performance Max separadamente — cruzando receita atribuída pelo PMax com receita real na VTEX
- Compara o modelo atual (last-click) com modelos alternativos — distribuição por posição e valor marginal de cada canal
- Identifica quais canais iniciam jornadas versus quais apenas fecham
- Simula cenários de realocação de budget com estimativa de impacto em receita
- Entrega recomendação concreta de realocação com priorização por canal

### O que esta task **não** faz

- Não configura ou altera campanhas nas plataformas
- Não substitui a gestão de mídia em curso
- Não acessa APIs de plataformas diretamente — trabalha com extrações
- Não cobre canais offline sem rastreamento digital
- Não cobre influenciadores sem rastreamento estruturado (documentado como limitação)

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para e-commerce

| Input | Descrição | Formato aceito |
|---|---|---|
| **Export de dados de conversão** | Histórico de conversões com touchpoints por jornada (GA4 enhanced e-commerce) — mínimo 90 dias | CSV, BigQuery export |
| **Export de investimento por canal** | Gasto mensal por canal/campanha no período | CSV, XLSX |
| **Receita real por período (VTEX)** | Pedidos com data, valor e status — fonte da verdade para cruzamento com plataformas | VTEX export |
| **Lista de canais ativos** | Canais operados no período, incluindo identificação de campanhas PMax | Formulário de onboarding |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Dados de jornada em nível de sessão (GA4 event-level) | Análise de sequência fica limitada ao nível de campanha |
| Segmentação de clientes novos vs. recorrentes | Impossibilita análise de atribuição separada por tipo de comprador |
| Histórico de 180+ dias | Modelos data-driven perdem poder com janelas menores |
| Dados de e-mail marketing (Klaviyo) com revenue tracking | Permite incluir e-mail como touchpoint na análise de jornada |

### 4.3 Fontes típicas de e-commerce com recorrência

```
Quase sempre presentes:
  Google Ads (Search + Shopping + Performance Max)
  Meta Ads (Facebook + Instagram)
  GA4 com enhanced e-commerce ativo
  VTEX / plataforma como fonte da verdade de pedidos

Frequentemente presentes:
  E-mail marketing (Klaviyo, RD Station) — frequentemente ignorado na atribuição
  Google Shopping (separado de Search em alguns setups)
  TikTok Ads (crescendo nas verticais de moda, beleza, pet)
  Influenciadores (sem rastreamento estruturado — documentar como limitação)

Raramente estruturados:
  Afiliados (comissão por venda — frequentemente com atribuição duplicada)
  WhatsApp Business (recovery de carrinho — difícil de rastrear)
```

### 4.4 Ciclo de compra por vertical — impacto no modelo

```
Beleza / suplementos:  3–14 dias → time-decay faz mais sentido
Moda:                  7–21 dias → position-based (U-shape)
Casa & decoração:      14–45 dias → linear ou data-driven (se volume suficiente)
Pet:                   7–30 dias → time-decay ou position-based
Alimentos / assinatura: 1–7 dias → time-decay (ciclo muito curto)
```

### 4.5 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail, nome, CPF, telefone de usuários identificados
- **Substituir por:** ID interno anonimizado (hash SHA-256 do `customer_id` ou `order_id`)
- **Manter:** datas, valores, canais, campanhas, IDs de sessão não identificáveis

### 4.6 Formulário de onboarding

```
1. Quais canais pagos você opera e qual o investimento mensal médio por canal?
2. Você usa Performance Max? Qual % do budget do Google está em PMax?
3. Qual é o modelo de atribuição atual? (last-click é o padrão de plataforma)
4. O ROAS reportado pelo Google bate com a receita real na VTEX?
   (Se divergência > 20%: provável problema de atribuição — diagnóstico prioritário)
5. Você rastreia e-mail marketing como touchpoint de atribuição?
6. Qual é a principal decisão de budget que esta análise precisa subsidiar?
```

---

## 5. Output Specification

### Entregável 1 — Mapa de Jornadas de Conversão
**Formato:** PDF (máx. 10 páginas)
**Conteúdo:**
- Distribuição de jornadas por número de touchpoints
- Sequências de canal mais frequentes até a conversão (por vertical quando possível)
- Janela temporal média por jornada — calibrada pela vertical do cliente
- Comparação de jornadas de clientes de alto LTV vs. baixo LTV

### Entregável 2 — Diagnóstico de Performance Max + Análise Comparativa
**Formato:** PDF + XLSX

**Diagnóstico PMax (prioritário para e-commerce):**

```
Protocolo de tratamento do Performance Max:
  1. Separar PMax das demais campanhas na análise
  2. Comparar receita atribuída pelo PMax vs. receita real na VTEX para o mesmo período
  3. Se divergência > 30%: documentar e recomendar reestruturação de campanha
     (separar Shopping do PMax) para melhoria de rastreamento
  4. Nunca usar dados de conversão do PMax como fonte da verdade —
     sempre cruzar com VTEX
```

| Canal | Crédito atual (last-click) | Crédito ajustado | Delta | Receita associada | ROAS real estimado |
|---|---|---|---|---|---|
| Google Search | X% | X% | -Xpp | R$ X | X.Xx |
| Google Shopping / PMax | X% | X% | -Xpp | R$ X | X.Xx |
| Meta Ads | X% | X% | +Xpp | R$ X | X.Xx |
| E-mail / Klaviyo | X% | X% | +Xpp | R$ X | X.Xx |

### Entregável 3 — Simulação de Cenários de Realocação
**Formato:** seção dentro do PDF + aba XLSX interativa
**Conteúdo:** 3 cenários de realocação com estimativa de impacto em receita:
- Cenário conservador: realocação de até 15% do budget
- Cenário base: realocação de 15–30%
- Cenário agressivo: realocação de 30%+

### Entregável 4 — Recomendação Executiva
**Formato:** slide deck de 5 slides
**Conteúdo:**
- Índice de misalocação identificado
- Realocação recomendada com priorização
- Estimativa de impacto em receita nos próximos 90 dias
- Próximos passos operacionais

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 3 modelos de atribuição comparados (incluindo o modelo atual)
- [ ] Diagnóstico de Performance Max concluído: receita PMax vs. receita VTEX para o período
- [ ] Todas as jornadas com mais de 1 touchpoint mapeadas
- [ ] Pelo menos 3 cenários de realocação simulados com metodologia documentada
- [ ] ROAS real estimado calculado para cada canal ativo

### Critérios de conformidade
- [ ] Nenhum dado pessoal identificável em qualquer entregável
- [ ] Declaração LGPD incluída

### Critérios de entrega
- [ ] Entregáveis via Google Drive
- [ ] Handoff com decisor de budget presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato assinado + pagamento confirmado
Dia 1    → Formulário de onboarding enviado
Dia 2    → Prazo para inputs
           ⚠ Se inputs não chegarem até Dia 3, task é suspensa

Dia 3–4  → Mapeamento de jornadas + diagnóstico de Performance Max (cruzamento PMax × VTEX)
Dia 5–6  → Construção dos modelos de atribuição calibrados pela vertical
Dia 7    → Simulação de cenários de realocação
Dia 8    → Redação do relatório e slide deck executivo
Dia 9    → Revisão interna
Dia 10   → Envio dos entregáveis + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Até 3 canais, GA4 com enhanced e-commerce, VTEX como fonte da verdade, 90–180 dias | R$ [X] |
| **Complex** | 4+ canais, PMax com divergência relevante, dados fragmentados, múltiplas marcas | R$ [1,4X] |
| **Custom** | Atribuição cross-device, marketplace + D2C simultâneo, afiliados com atribuição duplicada | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega.

---

## 9. Protocolos de Exceção

### 9.1 Dados insuficientes para modelagem data-driven
Se o volume de conversões for inferior ao mínimo estatístico (< 600 conversões no período), a Conectivo oferece modelos baseados em posição (linear, time-decay, U-shaped) como alternativa e documenta a limitação.

### 9.2 Divergência PMax × VTEX > 30%
Task é pausada para alinhamento com o cliente — a análise de atribuição requer uma fonte de verdade definida. Recomendar reestruturação da campanha PMax (separar Shopping) antes de continuar.

### 9.3 Divergência entre plataformas e VTEX > 20% em outros canais
Mesma lógica — pausar e alinhar fonte da verdade antes de prosseguir.

### 9.4 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
MÍDIA-001 (esta task)
    │
    ├──→ AQUIS-002: Cohort Analysis por Canal   [aprofundar LTV por canal após realocação]
    ├──→ CONT-001: Atribuição de Conteúdo       [se canais orgânicos e de conteúdo forem relevantes]
    └──→ OPS-001: Test & Learn Framework        [para testar realocações com rigor estatístico]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: diagnóstico e protocolo de Performance Max, fontes típicas de e-commerce, modelo de atribuição calibrado por vertical/ciclo de compra, VTEX como fonte da verdade |
