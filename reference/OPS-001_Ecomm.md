## OPS-001
# Task Spec: Priorização de Experimentos (Test & Learn Framework)
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           OPS-001
Versão:       1.1.0
Domínio:      Operações Analíticas
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         3
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. O problema central e a estrutura de entrega variam pouco
> por ICP — as adaptações principais estão no backlog priorizado de experimentos
> relevantes para este segmento. O que não está explicitamente alterado segue o
> padrão da versão base.

---

## 1. Problem Statement

> Operações de e-commerce com equipe de CRM ativa raramente têm escassez de ideias para testar. O problema é a seleção. Os testes que acontecem tendem a ser os mais fáceis de executar — não os que têm maior impacto em LTV.

Existe também um segundo problema: em e-commerce, o volume de transações é geralmente maior do que em B2B, o que pode dar uma falsa sensação de que os resultados são conclusivos mais rápido. Mas testes de retenção e recompra precisam de janelas longas o suficiente para capturar o comportamento do ciclo real — e muitas decisões são tomadas cedo demais.

**Esta task entrega um framework de priorização e execução de experimentos** calibrado para o ritmo e o volume de uma operação de e-commerce — com backlog priorizado para os experimentos de maior impacto em LTV e taxa de recompra.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head de CRM, Head de E-commerce |
| **Equipe** | Mínimo 2–3 pessoas de CRM/marketing interno com acesso ao ESP |
| **Volume** | Tráfego e base de clientes com volume suficiente para testes com poder estatístico |
| **Momento** | Gestor percebeu que toma decisões de CRM baseadas em intuição; ou já contratou outro serviço Conectivo e quer internalizar capacidade analítica |
| **Sinal de compra** | "Testamos e-mails mas não sabemos se o resultado foi real ou sorte" |

---

## 3. Escopo

### O que esta task faz

**Backlog priorizado de experimentos:**
- Mapeamento das hipóteses de crescimento disponíveis — incluindo as específicas de e-commerce listadas abaixo
- Avaliação por: impacto esperado em LTV, facilidade de implementação, velocidade de resultado
- Estimativa de uplift potencial e tamanho de amostra necessário

**Protocolo de execução:**
- Definição de métricas primária e secundárias para cada teste
- Critérios de parada, janela mínima e regras de decisão
- Definição do que constitui resultado conclusivo vs. inconclusivo

**Relatório de aprendizado acumulado:**
- Mapa do que funciona e do que não funciona para aquela operação específica
- Evidência proprietária que se acumula a cada ciclo de testes

### O que esta task **não** faz

- Não executa os experimentos — o time interno os opera
- Não substitui uma plataforma de A/B testing
- Não cobre experimentos de UX que requerem desenvolvimento de produto

---

## 4. Input Contract

### 4.1 Inputs obrigatórios

| Input | Descrição | Formato aceito |
|---|---|---|
| **Lista de hipóteses e ideias de teste** | O que o time quer testar — sem filtro de viabilidade | Documento ou formulário |
| **Métricas e dados de baseline** | Taxa de recompra atual, LTV por segmento, taxas de abertura e clique por fluxo | CSV, Klaviyo export, dashboard |
| **Volume de clientes e pedidos por mês** | Para cálculo de poder estatístico e dimensionamento de amostras | Plataforma + ESP export |
| **Capacidade operacional do time** | Quantas pessoas, quantas horas/semana disponíveis para testes | Formulário de onboarding |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Resultados de testes anteriores | Framework não incorpora aprendizado acumulado existente |
| Segmentação RFM (EXPAN-001) | Backlog fica menos alinhado com valor real de cada segmento |

### 4.3 Formulário de onboarding

```
1. Quais são as 3 métricas que mais importam para o negócio hoje?
   (taxa de recompra / churn de assinantes / LTV / ticket médio / receita por e-mail?)
2. Liste as 10 ideias de melhoria que seu time mais discute — sem filtrar por viabilidade.
3. Qual foi o último teste que você fez? O que aconteceu?
4. Qual é o volume médio mensal de pedidos e de clientes ativos?
5. Quantas pessoas no time têm tempo para operar experimentos?
```

---

## 5. Output Specification

### Entregável 1 — Backlog Priorizado de Experimentos
**Formato:** XLSX + PDF

**Backlog inclui as hipóteses de maior impacto para e-commerce com recorrência:**

```
Alta prioridade (impacto direto em LTV):
  - Onboarding pós-primeira compra (sequência de e-mails de ativação D1, D7, D30)
    → Métrica primária: taxa de segunda compra em 90 dias
  - Frequência e timing de campanhas de recompra por segmento RFM
    → Métrica primária: receita por e-mail enviado / taxa de recompra em 60 dias
  - Oferta de upgrade para clube no momento da segunda compra
    → Métrica primária: taxa de conversão para assinante em 30 dias
  - Segmentação de win-back por categoria vs. campanha genérica
    → Métrica primária: taxa de reativação em 45 dias

Média prioridade:
  - Formato de e-mail: texto simples vs. HTML rico por segmento
    → Métrica primária: taxa de clique / receita por e-mail
  - Desconto vs. frete grátis como incentivo de recompra
    → Métrica primária: taxa de conversão / margem líquida pós-incentivo
  - Assunto de e-mail para segmento "at risk" (personalizado vs. genérico)
    → Métrica primária: taxa de abertura / taxa de pedido em 7 dias

Baixa prioridade (testar depois):
  - Redesign de página de produto (escopo de UX, não de CRM/analytics)
  - Checkout flow (escopo de produto, não de analytics)
```

| Hipótese | Área | Impacto esperado em LTV | Facilidade | Velocidade | Uplift estimado | Amostra necessária | Prioridade |
|---|---|---|---|---|---|---|---|
| Onboarding D1-D7-D30 pós-1ª compra | CRM | Alto | Média | 90 dias | +8–15% taxa 2ª compra | 1.200 primeiros compradores | 🔴 Alta |
| Upgrade clube na 2ª compra | Clube | Alto | Fácil | 60 dias | +5–12% conversão assinante | 800 2ªs compras | 🔴 Alta |

### Entregável 2 — Protocolo de Execução por Experimento
**Formato:** template reutilizável (Google Docs) + exemplos preenchidos para os 3 experimentos de maior prioridade
**Conteúdo por experimento:**
- Hipótese em formato testável ("Se fizermos X, esperamos Y porque Z")
- Controle e tratamento
- Métrica primária em linguagem de LTV/recompra + métricas secundárias
- Tamanho de amostra e duração mínima calculados com poder estatístico de 80%
- Critério de parada: quando declarar vencedor, empate ou inconclusivo

> **Atenção à janela de teste em e-commerce:** experimentos de recompra precisam de
> janelas longas o suficiente para capturar o ciclo real da vertical. Para beleza (ciclo
> de 30–45 dias), a janela mínima de observação é de 60 dias. Para moda (ciclo de 60–90
> dias), a janela mínima é de 90–120 dias. Declarar resultado antes dessas janelas é
> um dos erros mais comuns neste segmento.

### Entregável 3 — Guia de Interpretação Estatística
**Formato:** PDF (máx. 8 páginas)
**Conteúdo:** como o time deve ler e interpretar resultados de testes — sem jargão estatístico, com exemplos práticos de e-commerce e regras de decisão simples.

### Entregável 4 — Sessão de Kickoff do Framework
**Formato:** videochamada de 90 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 10 hipóteses avaliadas e priorizadas no backlog — incluindo ao menos 3 das hipóteses de alta prioridade de e-commerce listadas acima
- [ ] Tamanho de amostra calculado com poder estatístico de 80% e significância de 95%
- [ ] Janela mínima de observação declarada para cada experimento (calibrada pelo ciclo de compra da vertical)
- [ ] Métrica primária de cada experimento expressa em linguagem de LTV, recompra ou receita por e-mail
- [ ] Protocolo de execução preenchido para os 3 experimentos de maior prioridade

### Critérios de entrega
- [ ] Backlog acessível via Google Sheets com permissão de edição para o time
- [ ] Sessão de kickoff realizada com time de CRM/marketing presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding + coleta de hipóteses
Dia 2    → Prazo para inputs

Dia 3–4  → Análise de hipóteses + cálculo de poder estatístico com janelas calibradas por vertical
Dia 5–6  → Priorização do backlog + redação dos protocolos de execução
Dia 7    → Guia de interpretação estatística com exemplos de e-commerce
Dia 8    → Revisão interna + preparação da sessão de kickoff
Dia 9    → Envio do backlog e materiais
Dia 10–11 → Sessão de kickoff com o time
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Até 15 hipóteses, 1 área de foco (CRM ou aquisição), time de 2–4 pessoas | R$ [X] |
| **Complex** | 15+ hipóteses, múltiplas áreas (CRM + mídia + clube), análise de testes anteriores | R$ [1,4X] |
| **Retainer** | Ciclos mensais de priorização + revisão de resultados | R$ [Y]/mês |

---

## 9. Protocolos de Exceção

### 9.1 Volume insuficiente para testes estatisticamente válidos
Em operações com volume baixo de pedidos mensais (< 500 pedidos/mês), testes de recompra com 80% de poder estatístico exigem janelas longas. Neste caso, a Conectivo ajusta o backlog para experimentos com efeitos maiores (detectáveis com amostras menores) e documenta a limitação.

### 9.2 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001b: Diagnóstico de Funil — gera o backlog inicial de hipóteses mais relevantes
    │
OPS-001 (esta task)
    │
    └──→ Retainer mensal de Test & Learn     [ciclos contínuos de priorização e revisão]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: backlog de experimentos de CRM/recompra/clube, métricas em linguagem de LTV/recompra, janelas mínimas calibradas por vertical, aviso sobre erro de janela curta |
