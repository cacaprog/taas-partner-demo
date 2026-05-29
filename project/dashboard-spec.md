# Dashboard Spec — Conectivo TaaS · Design Partner
**Spec Driven Design · v1.0.0**

```
ID:           DASH-SPEC-001
Versão:       1.0.0
Status:       Aprovado para desenvolvimento
Data:         2026-05-29
Autor:        Cairo Cananéa
Depende de:   MVP-SPEC-001, SYNTH-SPEC-001
```

---

## 0. Visão Geral

O dashboard é a interface de entrega dos outputs de cada task contratada.
Cada cliente acessa **apenas as seções das tasks que contratou** — o sistema
não mostra módulos vazios nem placeholders de tasks não adquiridas.

O dashboard tem três objetivos em ordem de prioridade:

1. **Operacional:** permitir que o decisor tome ações imediatas com os dados
   (ex: exportar lista de clientes críticos para o ESP)
2. **Analítico:** acompanhar a evolução dos KPIs ao longo do tempo (12 semanas)
3. **Evidência:** demonstrar o valor das tasks entregues de forma concreta (ROI)

---

## 1. Princípios de Design

```
P1 — Só mostra o que o cliente contratou
     Nenhum módulo aparece vazio. Se a task não foi contratada, a seção
     não existe no DOM. Sem "upgrade para ver" ou estados locked.

P2 — Ação acima de análise
     KPIs de negócio no topo. Métricas de modelo (AUC, KS) ficam em
     seção colapsável de "detalhes técnicos" — não no hero.

P3 — Temporalidade explícita
     Todo número tem contexto de tempo. "19% de churn" não existe —
     existe "19% de churn · janela 55 dias · atualizado 28/mai/26".

P4 — Fonte de dados visível
     Cada módulo declara de onde o número vem e quando foi calculado.
     O cliente nunca questiona a validade de um dado.

P5 — Periodicidade adaptada à task
     RETEN-001 e AQUIS-001 têm visão semanal (dados mudam toda semana).
     EXPAN-001 e AQUIS-002 têm visão mensal (análise de coorte, estável).
     DIAG-001 é snapshot único com data explícita.

P6 — Filtros não quebram o contexto
     Filtrar por canal ou segmento não remove seções — filtra os dados
     dentro das seções existentes. Estado de filtro visível e persistente.
```

---

## 2. Arquitetura de Acesso

### 2.1 Configuração por cliente

Cada instância do dashboard é gerada a partir de um `client_config.json`:

```json
{
  "client_id": "dp-pet-001",
  "client_name": "[Nome do cliente — anonimizado]",
  "vertical": "ecommerce-pet",
  "tasks_contracted": ["DIAG-001", "RETEN-001", "AQUIS-002"],
  "score_cadence": "weekly",
  "last_run": "2026-05-28T03:00:00Z",
  "data_sources": {
    "orders": { "source": "VTEX export", "last_updated": "2026-05-27" },
    "esp_events": { "source": "Klaviyo API", "last_updated": "2026-05-27" },
    "subscriptions": { "source": "Sistema de recorrência", "last_updated": "2026-05-26" }
  },
  "timezone": "America/Sao_Paulo",
  "currency": "BRL"
}
```

### 2.2 Mapeamento tasks → módulos do dashboard

| Task | Módulos gerados | Periodicidade padrão |
|---|---|---|
| DIAG-001 | Data Health · Scorecard de fontes | Snapshot (único) |
| RETEN-001 (Ecomm) | Churn Overview · Evolução 12s · Score List · Win-Back · MRR em risco | Semanal |
| RETEN-001 (SaaS) | Churn Overview · MRR em risco · Contas críticas · CS Workqueue | Semanal |
| AQUIS-001 (SaaS) | Lead Scoring · SDR Queue · Pipeline Value | Semanal |
| AQUIS-002 (Ecomm) | Cohort por canal · LTV D30/90/180/365 · Budget allocation | Mensal |
| EXPAN-001 (Ecomm) | Segmentação RFM · LTV projetado · Perfil do segmento | Mensal |
| MÍDIA-001 | Atribuição multi-touch · Realocação de budget | Mensal |

---

## 3. Estrutura de Páginas

### 3.1 Navegação global

```
┌─────────────────────────────────────────────────────┐
│  SIDEBAR (fixo, 220px)                               │
│  ─────────────────────────────────────────           │
│  Logo + nome do cliente                              │
│  Última análise: 28 mai · 03:00                      │
│                                                      │
│  [só tasks contratadas aparecem]                     │
│  ● Visão geral                                       │
│  ● Churn & Retenção        ← RETEN-001               │
│  ● Cohort por Canal        ← AQUIS-002               │
│  ● Diagnóstico de dados    ← DIAG-001                │
│                                                      │
│  ─── Filtros globais ───                             │
│  Período: [Semana / Mês]                             │
│  Canal: [Todos ▾]                                    │
│  Segmento: [Todos ▾]                                 │
└─────────────────────────────────────────────────────┘
```

### 3.2 Hierarquia de páginas

```
/ (visão geral)
  └─ KPI strip cross-tasks
  └─ Cards de resumo por task

/churn          ← RETEN-001
  └─ Evolução 12 semanas
  └─ Distribuição de risco (hoje)
  └─ Lista de ação (score file)
  └─ Win-back pipeline
  └─ MRR em risco
  └─ [colapsável] Detalhes do modelo

/cohort         ← AQUIS-002
  └─ LTV por canal (D30/90/180/365)
  └─ Payback por canal
  └─ Recomendação de budget

/segmentos      ← EXPAN-001
  └─ Mapa de segmentos RFM
  └─ LTV projetado por segmento
  └─ Perfil do cliente de alto valor

/lead-scoring   ← AQUIS-001 (SaaS)
  └─ SDR Queue por tier
  └─ Evolução de pipeline

/diagnostico    ← DIAG-001
  └─ Scorecard de fontes
  └─ Gaps identificados
  └─ Viabilidade por task
```

---

## 4. Especificação por Módulo

---

### 4.1 Header Global (todas as páginas)

**Componentes:**
- Nome da empresa (anonimizado na demo)
- Última análise: data + hora + fonte (`Score rodado em 28/mai · 03:00 · via VTEX + Klaviyo`)
- Indicador de status: `Dados atualizados` / `Análise em processamento` / `Dados desatualizados (>7d)`
- Seletor de período: Semana atual / Últimas 4 semanas / Últimas 12 semanas / Personalizado

**Comportamento:**
- Status muda para laranja se `last_run` > 7 dias (semanal) ou > 35 dias (mensal)
- Seletor de período propaga o filtro para todos os módulos da página
- Período selecionado persiste via `localStorage` entre sessões

---

### 4.2 Módulo: Visão Geral

**Periodicidade:** atualiza com a task de menor cadência contratada

**KPI Strip (cards de métricas):**

| Métrica | Fonte | Formato | Contexto temporal |
|---|---|---|---|
| Clientes em risco crítico | RETEN-001 | número inteiro | esta semana vs. semana anterior |
| MRR em risco | RETEN-001 | R$ formatado | últimos 30 dias |
| Taxa de churn atual | RETEN-001 | % com 1 decimal | vs. semana anterior |
| [condicional] LTV médio melhor canal | AQUIS-002 | R$ formatado | vs. mês anterior |
| [condicional] Leads hot | AQUIS-001 | número | esta semana |

**Cards de resumo por task:**
- Um card por task contratada
- Cada card: título da task, KPI principal, delta semana/semana, status (`Atualizado` / `Pendente`)
- Clique no card navega para a página da task

---

### 4.3 Módulo: Churn & Retenção (RETEN-001)

**Periodicidade padrão:** Semanal

#### 4.3.1 Evolução 12 Semanas

**Gráfico de linha temporal:**
- Eixo X: 12 semanas (semana -11 até semana atual, formato `S-11` a `Esta semana`)
- Eixo Y primário: % de clientes em risco (critical + high como área preenchida, total como linha)
- Eixo Y secundário: MRR em risco (linha tracejada, escala separada)
- Tooltip ao hover: semana, % em risco, MRR em risco, número absoluto de clientes
- Marcador de evento: linha vertical com label quando há evento relevante (ex: "Black Friday", "Mudança de produto")

**Interatividade:**
- Toggle entre: `% em risco` / `Número absoluto` / `MRR em risco`
- Toggle entre: `Todos os tiers` / `Só critical` / `Só high`
- Para vertical Pet: toggle adicional `Churn produto` / `Churn operacional`
- Para SaaS: toggle `SMB` / `Mid-Market` / `Enterprise`

#### 4.3.2 Distribuição de Risco (snapshot atual)

**Gráfico de barras horizontais:**

| Campo | Especificação |
|---|---|
| Segmentos | Critical · High · Medium · Low |
| Barra | Comprimento proporcional ao % da base |
| Labels | % e número absoluto à direita |
| Cores | Escala semântica: vermelho → amarelo → verde |
| Referência | Linha vertical pontilhada na média histórica (últimas 12 semanas) |

**Abaixo das barras:**
- Para Pet: breakdown `Churn tipo produto` vs. `Churn operacional` por tier
- Para SaaS: breakdown por segmento de conta (SMB / Mid-Market)

#### 4.3.3 Lista de Ação (Score File)

**Tabela interativa — visão padrão: Critical + High**

| Coluna | Tipo | Descrição |
|---|---|---|
| ID cliente | texto | Identificador anonimizado |
| Score | % + barra mini | Probabilidade de churn 0–100% |
| Tier | badge colorido | Critical / High / Medium / Low |
| Tipo | badge | produto / operacional / unclear (só Pet) |
| Ticket médio | R$ | Para priorização de intervenção |
| Dias em risco | número | Há quantas semanas está no tier atual |
| Sinal principal | texto | Top feature que disparou o score |
| Ação recomendada | texto | Ação sugerida pelo modelo |
| Exportar | botão | Exporta linha individual para CSV |

**Filtros da tabela:**
- Tier: All / Critical / High / Medium / Low
- Tipo de churn: Todos / Produto / Operacional (Pet)
- Segmento: Todos / SMB / Mid-Market (SaaS)
- CS Owner: dropdown (SaaS)
- Ordenar por: Score desc (padrão) / Ticket médio desc / Dias em risco desc

**Ações em lote:**
- Checkbox multi-seleção
- Botão `Exportar selecionados` → CSV formatado para ESP/CRM
- Contador: `87 clientes selecionados · R$124k MRR`

#### 4.3.4 Win-Back Pipeline

**Visão de funil por segmento:**

| Segmento | Critério | Campos exibidos |
|---|---|---|
| Reativação prioritária | LTV alto + inativo 90–180d | Contagem, LTV médio, ação |
| Ex-assinantes recentes | Cancelou < 60d | Contagem, motivo de cancelamento mais frequente |
| Inativos médios | 180–365d | Contagem, % com e-mail ativo |
| Última chance | >365d | Contagem, custo estimado de tentativa |
| Suprimir | LTV < threshold | Contagem (sem ação recomendada) |

**Para cada segmento:**
- Card com KPIs resumidos
- Estimativa de receita recuperável (se taxa de reativação histórica disponível)
- Botão `Exportar segmento`

#### 4.3.5 MRR em Risco (SaaS — RETEN-001)

**Visualização adicional para B2B SaaS:**

| Componente | Descrição |
|---|---|
| Donut chart | % do MRR total em cada tier de risco |
| Lista de contas | account_name, MRR, dias até renovação, CS owner, ação |
| Filtro por CS owner | Para o CS ver somente sua carteira |
| Filtro por dias para renovação | ≤ 30d / 31–60d / 61–90d |
| Ordenação padrão | dias para renovação crescente × score decrescente |

---

### 4.4 Módulo: Cohort por Canal (AQUIS-002)

**Periodicidade padrão:** Mensal

#### 4.4.1 Tabela de LTV por Canal

| Canal | D30 | D90 | D180 | D365 | CAC | Payback | Qualidade |
|---|---|---|---|---|---|---|---|
| Referral | R$X | R$X | R$X | R$X | R$X | Xd | ★★★ |
| E-mail | … | | | | | | |

**Interatividade:**
- Ordenar por qualquer coluna
- Toggle entre LTV absoluto / LTV relativo (índice: média = 1.0)
- Selecionar dois canais para comparação lado a lado
- Tooltip: intervalo de confiança do LTV projetado

#### 4.4.2 Gráfico de Curva de Retenção por Canal

- Eixo X: meses pós-aquisição (M1 a M12)
- Eixo Y: % de clientes ainda ativos
- Uma linha por canal (máximo 6 canais visíveis simultaneamente)
- Toggle para mostrar/ocultar canais individuais
- Linha de referência: média da base

#### 4.4.3 Recomendação de Alocação

- Tabela: canal, budget atual (se disponível), budget sugerido, variação (%), impacto esperado em LTV (R$)
- Nota metodológica inline: como a recomendação foi calculada
- Botão `Exportar recomendação` → PDF/CSV

---

### 4.5 Módulo: Segmentação RFM + LTV (EXPAN-001)

**Periodicidade padrão:** Mensal

#### 4.5.1 Mapa de Segmentos

- Grid de cards: um por segmento (Champion, Loyal, Potential, New, At Risk, Hibernating, Lost)
- Cada card: nome, % da base, número de clientes, LTV 12m projetado, LTV 24m projetado, ação recomendada
- Clique no card: abre painel lateral com perfil detalhado do segmento
- Painel: canal de entrada predominante, categoria de primeira compra, comportamento de e-mail, distribuição de ticket médio

#### 4.5.2 Gráfico de Pareto (receita vs. base)

- Eixo X: % acumulada da base (0 a 100%)
- Eixo Y: % acumulada da receita (0 a 100%)
- Linha de 45° como referência de distribuição uniforme
- Segmentos destacados com anotações

#### 4.5.3 LTV Projetado

- Gráfico de barras: LTV 12m vs. LTV 24m por segmento
- Toggle: absoluto / por cliente / receita total do segmento

---

### 4.6 Módulo: Lead Scoring (AQUIS-001 — SaaS)

**Periodicidade padrão:** Semanal

#### 4.6.1 SDR Queue

- Tabs por tier: Hot · Warm · Nurture · Suppress
- Cada tab: contagem de leads + variação vs. semana anterior
- Tabela por tier:

| Coluna | Descrição |
|---|---|
| Empresa | Nome da empresa |
| Contato | Nome + cargo |
| Score | % de conversão |
| Top fator | Principal sinal do score |
| SLA sugerido | Prazo recomendado para contato |
| Ação | Abordagem recomendada |
| Dias no CRM | Tempo sem avançar de etapa |

- Filtros: vertical, porte da empresa, lead source
- Exportar: CSV para CRM com todos os campos do score file

#### 4.6.2 Evolução de Pipeline (12 semanas)

- Stacked area: hot + warm por semana
- Linha: taxa de conversão observada semana a semana
- Tooltip: volume, conversões, taxa de conversão

---

### 4.7 Módulo: Diagnóstico de Dados (DIAG-001)

**Periodicidade:** Snapshot único (data da análise explícita)

**Scorecard por fonte:**

| Fonte | Completude | Consistência | Temporalidade | Granularidade | LGPD | Nota |
|---|---|---|---|---|---|---|
| VTEX (pedidos) | 9.2 | 8.8 | 10 | 9.0 | 10 | 9.4 |
| Klaviyo (ESP) | 8.1 | 7.9 | 9.5 | 8.2 | 10 | 8.7 |
| … | | | | | | |

**Gaps identificados:**
- Lista de gaps com: severidade (Bloqueante / Risco / Info), descrição, impacto, recomendação, status de resolução

**Viabilidade por task:**
- Matriz: task × status (Viável / Condicional / Inviável + motivo)

---

## 5. Componentes de UI

### 5.1 KPI Card

```
┌──────────────────────────────┐
│ TAXA DE CHURN · semana atual  │  ← label: 9px, caixa alta, muted
│                              │
│  19.4%                       │  ← valor: 28px, display font
│                              │
│  ↑ 1.2pp vs. semana anterior │  ← delta: 11px, cor semântica
│  janela 55 dias · mai/26     │  ← contexto: 10px, muito muted
└──────────────────────────────┘
```

**Estados:**
- `positive`: delta verde quando queda é boa (ex: churn caindo)
- `negative`: delta vermelho quando subida é ruim (ex: churn subindo)
- `neutral`: sem delta quando não há comparação disponível
- `warning`: borda laranja quando dado tem >7 dias

**Regra semântica de delta:** a direção do delta (positivo/negativo) é configurada por métrica no `client_config`. "Churn subindo" é negativo; "LTV subindo" é positivo.

### 5.2 Gráfico Temporal (12 semanas)

**Especificações técnicas:**
- Biblioteca: Chart.js (já disponível no ambiente)
- Tipo: linha + área preenchida (para séries primárias)
- Grid: linhas horizontais suaves (1px, opacidade 8%)
- Eixos: sem bordas, só labels
- Tooltip: customizado com fundo escuro, dados estruturados
- Hover: linha vertical de crosshair + highlight do ponto mais próximo
- Responsivo: rebaixa o número de labels no eixo X em telas menores
- Animação de entrada: linha "desenhando" da esquerda para direita (500ms)

**Formatação de datas no eixo X:**
- Semana: `S-11`, `S-10`, … `Esta sem.`
- Mensal: `dez/25`, `jan/26`, … `mai/26`
- Tooltip: `Semana de 19 a 25 mai · 2026`

### 5.3 Tabela Interativa

**Comportamento:**
- Paginação: 20 linhas por página (configurável: 10 / 20 / 50)
- Ordenação: clique no header, toggle asc/desc, indicador visual (▴/▾)
- Linhas fixas: header ao fazer scroll vertical dentro da tabela
- Seleção: checkbox por linha + "selecionar tudo na página"
- Estado vazio: mensagem contextual ("Nenhum cliente em risco crítico nesta semana")
- Hover: highlight de linha
- Largura de colunas: fixas para colunas de ação, fluidas para nome/empresa

### 5.4 Filtros Globais

**Seletor de período:**
```
[ Semana ] [ Mês ] [ 12 semanas ] [ Personalizado ]
           ↑ toggle buttons, não dropdown
```

**Filtros secundários (dropdown):**
- Trigger: chips com label + chevron
- Estado com filtro ativo: fundo levemente preenchido + X para limpar
- Filtros ativos sempre visíveis como chips na barra de filtros
- "Limpar todos" quando há ≥2 filtros ativos

**Persistência:**
- Estado de filtros persistido em `localStorage` por página
- URL sincronizada: `?tier=critical&period=weekly` para compartilhamento

### 5.5 Indicador de Última Análise

```
● Dados atualizados · Score: 28 mai · 03:00 · VTEX + Klaviyo
```

**Estados e cores:**
| Estado | Condição | Cor |
|---|---|---|
| Atualizado | < 7 dias (semanal) | Verde |
| Atenção | 7–14 dias | Amarelo |
| Desatualizado | > 14 dias | Vermelho |
| Processando | Run em andamento | Azul (pulsante) |

**Tooltip ao hover:**
```
Última análise: qua 28 mai 2026 · 03:00
Fontes consultadas:
  · VTEX export — 27 mai 2026
  · Klaviyo API — 27 mai 2026
  · Sistema de assinatura — 26 mai 2026
Próxima análise: qui 04 jun 2026 · 03:00
Modelo: RETEN-001 v1.2 · seed 42
```

---

## 6. Design System

### 6.1 Tipografia

**Display (números KPI, headings de seção):**
`Fraunces` — variável opsz/wght, usado em peso 300–400, tamanho 24–42px

**Interface (tudo mais):**
`DM Sans` — clean, neutro, ótima legibilidade em tamanho pequeno

> **Rationale:** Fraunces para KPIs cria hierarquia visual imediata.
> DM Sans para interface — sem personalidade excessiva, máxima clareza.
> Combinação não-convencional que evita o padrão "Inter em tudo".

### 6.2 Paleta de Cores

```css
/* Base — tema escuro */
--bg:           #0c0c0c;   /* fundo da página */
--surface:      #131313;   /* cards, sidebar */
--surface2:     #1a1a1a;   /* hover, inputs */
--border:       rgba(255,255,255,0.07);
--border-em:    rgba(255,255,255,0.15);  /* emphasis */
--ink:          #f0ede8;   /* texto primário */
--muted:        rgba(240,237,232,0.45);  /* texto secundário */
--subtle:       rgba(240,237,232,0.20);  /* texto terciário / labels */

/* Semântico */
--success:      #7db87d;   /* positivo, crescimento, saudável */
--warning:      #d4a847;   /* atenção, risco médio */
--danger:       #e05252;   /* crítico, risco alto */
--info:         #6b9fd4;   /* informativo, neutro */

/* Risk tiers */
--risk-critical: #e05252;
--risk-high:     #e09252;
--risk-medium:   #d4c45a;
--risk-low:      #7db87d;

/* Verticais (para diferenciação visual em overview multi-case) */
--pet:          #7db87d;
--moda:         #c8956a;
--saas:         #6b9fd4;
```

### 6.3 Espaçamento

```
Sistema de 4px:
4px   — gap interno entre elementos de linha
8px   — gap entre componentes relacionados
12px  — padding interno de chips e badges
16px  — padding interno de cards pequenos
20px  — padding interno de cards padrão
24px  — gap entre seções
32px  — padding de página (horizontal)
48px  — separação entre módulos principais
```

### 6.4 Bordas e Raios

```
border:         0.5px solid var(--border)   — cards, tabelas
border-active:  1px solid var(--border-em)  — hover, foco
border-radius:  8px   — cards, inputs
border-radius:  6px   — chips, badges
border-radius:  4px   — tags menores
border-radius:  2px   — barras de progresso
```

### 6.5 Estados de Interação

```
hover:   background levemente mais claro (+5% opacidade)
         cursor: pointer em elementos clicáveis
active:  scale(0.98) — feedback tátil
focus:   outline 2px var(--info), offset 2px
select:  background var(--surface2), border var(--border-em)
```

---

## 7. Comportamento de Filtros por Módulo

### 7.1 Filtro de Período

| Módulo | Opções disponíveis | Padrão |
|---|---|---|
| Churn Overview | Semana / Mês / 12 semanas | Semana |
| Evolução temporal | Últimas 4s / Últimas 8s / Últimas 12s | 12 semanas |
| Score List | Esta semana / Últimas 4s | Esta semana |
| Cohort por Canal | Mês atual / Trim. / Semestre | Mês atual |
| Segmentação RFM | Mês atual / Tri. anterior | Mês atual |
| Lead Scoring | Esta semana / Últimas 4s | Esta semana |
| DIAG-001 | N/A (snapshot) | — |

### 7.2 Filtros por Vertical

**E-commerce (Pet + Moda):**
- Canal de aquisição (multi-select)
- Categoria de produto
- Status de assinatura: Assinante / Não-assinante / Ex-assinante
- Tipo de churn: Produto / Operacional / Unclear (aparece só no Pet)
- Segmento RFM (aparece só com EXPAN-001)

**B2B SaaS:**
- Segmento de conta: SMB / Mid-Market / Enterprise
- CS Owner (dropdown com todos os owners)
- Plano: Starter / Growth / Professional / Enterprise
- Dias para renovação: ≤30d / 31–60d / 61–90d / >90d

### 7.3 Propagação de filtros

- Filtros da sidebar (Canal, Segmento): propagam para TODOS os módulos da página ativa
- Filtros inline (dentro do módulo): afetam apenas o componente onde foram aplicados
- Filtro de período do header: propaga para todos
- Filtros não propagam entre páginas (cada página tem seu próprio estado)

---

## 8. Acessibilidade e Responsividade

### 8.1 Acessibilidade (WCAG 2.1 AA)

- Contraste de texto: mínimo 4.5:1 para texto normal, 3:1 para texto grande
- Todos os elementos interativos: focusable via teclado, ordem de tab lógica
- Gráficos: `role="img"` com descrição textual alternativa (dados-chave no `aria-label`)
- Tabelas: `<caption>` descritivo, `scope` em headers, summary no `aria-describedby`
- Status do sistema: não depender só de cor (usar ícone + cor + texto)
- Tooltips: acessíveis via teclado (não só hover)

### 8.2 Responsividade

| Breakpoint | Layout | Adaptações |
|---|---|---|
| > 1280px | Sidebar + conteúdo em 2 cols | Layout completo |
| 1024–1280px | Sidebar colapsável | Grid de 2 cols no conteúdo |
| 768–1024px | Sidebar como drawer | Grid de 1 col |
| < 768px | Bottom nav | Sem sidebar; navegação inferior |

**Mobile (< 768px):**
- KPI strip: 2 cards por linha (vs. 4 no desktop)
- Tabelas: horizontal scroll com shadow indicator
- Gráficos: altura reduzida, menos labels no eixo X
- Filtros: bottom sheet ao invés de dropdowns inline

---

## 9. Fontes de Dados e Atualização

### 9.1 Origem dos dados por módulo

| Módulo | Arquivo fonte | Atualização |
|---|---|---|
| Score List (churn) | `outputs/churn_scores.csv` | Semanal (toda segunda) |
| Evolução temporal | `outputs/churn_history.parquet` | Semanal |
| Win-Back | `outputs/winback_segments.csv` | Semanal |
| Cohort por canal | `outputs/cohort_by_channel.parquet` | Mensal (dia 1) |
| Segmentação RFM | `outputs/segments_score_file.csv` | Mensal (dia 1) |
| Lead Scoring | `outputs/lead_scores.csv` | Semanal (toda segunda) |
| DIAG scorecard | `outputs/diag_scorecard.json` | Snapshot |
| Metadados | `outputs/dashboard_meta.json` | A cada run |

### 9.2 Schema do `dashboard_meta.json`

```json
{
  "last_run": "2026-05-28T03:00:00Z",
  "next_scheduled_run": "2026-06-04T03:00:00Z",
  "model_versions": {
    "RETEN-001": "v1.2.0",
    "AQUIS-002": "v1.0.1"
  },
  "data_freshness": {
    "orders": { "source": "VTEX export", "date": "2026-05-27", "rows": 42500 },
    "esp_events": { "source": "Klaviyo API", "date": "2026-05-27", "rows": 85200 },
    "subscriptions": { "source": "Sistema de recorrência", "date": "2026-05-26", "rows": 1547 }
  },
  "quality_flags": {
    "customer_id_fill_rate": 0.72,
    "utm_fill_rate": 0.78,
    "warnings": ["customer_id abaixo de 80% — cobertura do score file: 96%"]
  },
  "score_coverage": 0.97,
  "records_scored": 4870
}
```

---

## 10. Critérios de Aceitação do Dashboard

```
Interface:
✅ Apenas módulos das tasks contratadas aparecem (zero módulos locked/empty)
✅ Toda métrica exibe contexto temporal (janela + data de atualização)
✅ Indicador de última análise presente em todas as páginas
✅ Tooltip de data source disponível em todos os KPIs
✅ Filtros de período funcionais e propagados corretamente

Dados:
✅ KPIs batem com os valores do score file correspondente
✅ Evolução de 12 semanas renderiza corretamente com dados históricos
✅ Tabela de score list exporta CSV idêntico ao score file original
✅ Win-Back segments exibem contagens corretas por grupo

UX:
✅ Filtro de tier na Score List filtra instantaneamente (< 50ms)
✅ Estado de filtros persiste ao navegar entre tabs e ao recarregar
✅ Estado vazio de tabelas exibe mensagem contextual (não tela em branco)
✅ Contraste WCAG 2.1 AA em todos os elementos de texto

Responsividade:
✅ Layout funcional em 1280px, 1024px, 768px e 375px
✅ Tabelas com scroll horizontal em < 768px
✅ KPI strip em 2 colunas em < 768px

Performance:
✅ First meaningful paint < 1.5s em conexão 4G simulada
✅ Gráfico de 12 semanas renderiza < 300ms após dados carregados
✅ Tabela de 1.000 linhas pagina sem jank
```

---

*Versão 1.0.0 — 2026-05-29*
*Próxima revisão: após primeira sessão de handoff com cliente real*
