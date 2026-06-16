## OPS-001
# Task Spec: Priorização de Experimentos (Test & Learn Framework)
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           OPS-001
Versão:       1.1.0
Domínio:      Operações Analíticas
ICP:          B2B SaaS (ARR R$2M–20M)
Tier:         3
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> O problema central e a estrutura de entrega variam pouco por ICP — as adaptações estão
> principalmente no backlog priorizado de experimentos relevantes para este segmento.
> O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Empresas de SaaS com equipe de growth ativa raramente têm escassez de ideias para testar. O problema é a seleção. Os testes que acontecem tendem a ser os mais fáceis de executar — não os que têm maior impacto em MRR.

Existe também um segundo problema silencioso: testes mal dimensionados. Em SaaS B2B, onde o volume de conversões é menor do que em e-commerce, a janela de significância estatística pode ser longa demais para a velocidade da operação. Decisões tomadas com base em resultados sem significância real — o teste "deu resultado", mas o resultado foi ruído.

**Esta task entrega um framework de priorização e execução de experimentos** calibrado para o volume de dados e a capacidade operacional de uma empresa de SaaS — com backlog priorizado para os experimentos de maior impacto neste segmento.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head of Growth, Head of Marketing |
| **Equipe** | Mínimo 3 pessoas de marketing/growth interno |
| **Volume** | Tráfego e leads suficientes para testes com poder estatístico adequado |
| **Momento** | Gestor percebeu que toma decisões demais baseadas em intuição; ou já contratou outro serviço Conectivo e quer internalizar capacidade analítica |
| **Sinal de compra** | "Testamos coisas mas nunca sabemos ao certo se funcionou" |

---

## 3. Escopo

### O que esta task faz

**Backlog priorizado de experimentos:**
- Mapeamento das hipóteses de crescimento disponíveis — incluindo as específicas de SaaS listadas abaixo
- Avaliação de cada hipótese por: impacto esperado em MRR, facilidade de implementação, velocidade de resultado
- Estimativa de uplift potencial e tamanho de amostra necessário para cada experimento

**Protocolo de execução:**
- Definição de métricas primária e secundárias para cada teste
- Critérios de parada, janela mínima de duração e regras de decisão
- Definição do que constitui resultado conclusivo vs. inconclusivo

**Relatório de aprendizado acumulado:**
- Mapa do que funciona e do que não funciona para aquele negócio específico
- Evidência proprietária que se acumula a cada ciclo de testes

### O que esta task **não** faz

- Não executa os experimentos — o time interno os opera
- Não substitui uma plataforma de A/B testing
- Não cobre experimentos de produto que requerem engenharia de software

---

## 4. Input Contract

### 4.1 Inputs obrigatórios

| Input | Descrição | Formato aceito |
|---|---|---|
| **Lista de hipóteses e ideias de teste** | O que o time quer testar — sem filtro de viabilidade | Documento ou formulário |
| **Métricas e dados de baseline** | Performance atual: taxas de conversão por etapa, MRR, NRR, churn | CSV, GA4, CRM export |
| **Volume de leads e contratos por canal** | Para cálculo de poder estatístico e dimensionamento de amostras | Analytics + CRM export |
| **Capacidade operacional do time** | Quantas pessoas, quantas horas/semana disponíveis para testes | Formulário de onboarding |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Resultados de testes anteriores | Framework não incorpora aprendizado acumulado existente |
| Objetivos de negócio priorizados (MRR, NRR, churn) | Backlog fica menos alinhado com prioridades da liderança |

### 4.3 Formulário de onboarding

```
1. Quais são as 3 métricas que mais importam para o negócio hoje?
   (MRR, NRR, churn de contrato, conversão de trial, CAC, payback period?)
2. Liste as 10 ideias de melhoria que seu time mais discute — sem filtrar por viabilidade.
3. Qual foi o último teste que você fez? O que aconteceu?
4. Qual é o volume médio mensal de leads e de novos contratos?
5. Quantas pessoas no time têm tempo para operar experimentos?
```

---

## 5. Output Specification

### Entregável 1 — Backlog Priorizado de Experimentos
**Formato:** XLSX + PDF

**Backlog inclui as hipóteses de maior impacto para B2B SaaS:**

```
Alta prioridade (impacto direto em pipeline e MRR):
  - Sequência de onboarding: e-mail vs. in-app vs. CS call no D1, D7, D30
    → Métrica primária: feature adoption rate em 14 dias / TTV
  - Critérios de MQL: testar qual combinação de sinais prediz melhor SQL
    → Métrica primária: taxa de conversão MQL→SQL em 30 dias
  - Oferta de demo: self-serve vs. agendado vs. trial sem fricção
    → Métrica primária: taxa de conversão lead→demo realizada
  - Segmentação de nurture: por vertical vs. por cargo vs. por tamanho de empresa
    → Métrica primária: taxa de abertura e clique / taxa de SQL em 60 dias

Média prioridade (impacto em expansão e retenção):
  - Timing de upsell: quando no ciclo de vida o cliente é mais receptivo a upgrade
    → Métrica primária: expansion MRR rate em 90 dias
  - Formato de QBR: presencial vs. remoto vs. assíncrono (deck + vídeo)
    → Métrica primária: NPS pós-QBR / health score em 30 dias
  - Pricing page: annual vs. monthly como default, trial vs. freemium
    → Métrica primária: taxa de conversão página de preços → sign-up

Baixa prioridade (testar depois):
  - Redesign de onboarding no produto (escopo de produto, não de analytics)
  - Chatbot no site (escopo de IA-003 — não duplicar)
```

| Hipótese | Área | Impacto esperado em MRR | Facilidade | Velocidade | Uplift estimado | Amostra necessária | Prioridade |
|---|---|---|---|---|---|---|---|
| Sequência de onboarding: D1 CS call | Onboarding | Alto | Média | 4 semanas | +12–20% TTV | 200 sign-ups | 🔴 Alta |
| Critério de MQL: usar score AQUIS-001 | Qualificação | Alto | Fácil | 2 semanas | +15–25% SQL rate | 400 MQLs | 🔴 Alta |

### Entregável 2 — Protocolo de Execução por Experimento
**Formato:** template reutilizável (Google Docs) + exemplos preenchidos para os 3 experimentos de maior prioridade
**Conteúdo por experimento:**
- Hipótese em formato testável ("Se fizermos X, esperamos Y porque Z")
- Controle e tratamento
- Métrica primária em linguagem de MRR/NRR/churn + métricas secundárias de guarda-chuva
- Tamanho de amostra e duração mínima calculados com poder estatístico de 80%
- Critério de parada: quando declarar vencedor, empate ou inconclusivo

### Entregável 3 — Guia de Interpretação Estatística
**Formato:** PDF (máx. 8 páginas)
**Conteúdo:** como o time deve ler e interpretar resultados de testes — sem jargão estatístico, com exemplos práticos de B2B SaaS e regras de decisão simples.

### Entregável 4 — Sessão de Kickoff do Framework
**Formato:** videochamada de 90 minutos (gravada)
**Estrutura:**
- 30 min: apresentação e discussão do backlog priorizado com as hipóteses de SaaS
- 30 min: walkthrough do protocolo de execução com os 3 experimentos prioritários
- 30 min: treinamento de interpretação de resultados com o time

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 10 hipóteses avaliadas e priorizadas no backlog — incluindo ao menos 3 das hipóteses de alta prioridade de B2B SaaS listadas acima
- [ ] Tamanho de amostra calculado para cada experimento de alta prioridade com poder estatístico de 80% e nível de significância de 95%
- [ ] Métrica primária de cada experimento expressa em linguagem de MRR, churn ou NRR (não apenas taxa de clique ou abertura)
- [ ] Protocolo de execução preenchido para os 3 experimentos de maior prioridade

### Critérios de entrega
- [ ] Backlog acessível via Google Sheets com permissão de edição para o time
- [ ] Sessão de kickoff realizada com time de growth/marketing presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding + coleta de hipóteses
Dia 2    → Prazo para inputs

Dia 3–4  → Análise de hipóteses + cálculo de poder estatístico por métrica
Dia 5–6  → Priorização do backlog + redação dos protocolos de execução
Dia 7    → Guia de interpretação estatística com exemplos de SaaS
Dia 8    → Revisão interna + preparação da sessão de kickoff
Dia 9    → Envio do backlog e materiais
Dia 10–11 → Sessão de kickoff com o time
```

---

## 8. Precificação

| Tier         | Condição                                                                                         | Preço-base |
| ------------ | ------------------------------------------------------------------------------------------------ | ---------- |
| **Standard** | Até 15 hipóteses, 1 área de foco, time de 3–5 pessoas                                            | R$ [X]     |
| **Complex**  | 15+ hipóteses, múltiplas áreas (onboarding + aquisição + retenção), análise de testes anteriores | R$ [1,4X]  |
| **Retainer** | Ciclos mensais de priorização + revisão de resultados                                            | R$ [Y]/mês |

---

## 9. Protocolos de Exceção

### 9.1 Volume insuficiente para testes estatisticamente válidos
Em B2B SaaS com volume baixo de conversões (< 50 novos contratos/mês), testes com 80% de poder estatístico em menos de 8 semanas são inviáveis para a maioria das hipóteses. Neste caso, a Conectivo documenta a limitação e ajusta o backlog para:
- Experimentos com efeitos maiores (detectáveis com amostras menores)
- Métricas de etapas superiores do funil com maior volume (ex: MQL em vez de contrato fechado)
- Testes qualitativos complementares (entrevistas, revisão de sessões) para hipóteses que não têm volume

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
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: backlog de experimentos específicos de SaaS, métricas primárias em linguagem de MRR/NRR/churn, protocolo para baixo volume de conversões |
