## CONT-001
# Task Spec: Atribuição de Conteúdo e SEO Analytics
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           CONT-001
Versão:       1.1.0
Domínio:      Conteúdo / Inbound
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         3
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. As adaptações estão no foco dos tipos de conteúdo
> relevantes para este segmento e nas métricas de atribuição calibradas para a
> jornada de e-commerce. O que não está explicitamente alterado segue o padrão da
> versão base.

---

## 1. Problem Statement

> Operações de e-commerce que investem em conteúdo enfrentam o mesmo problema de justificativa que qualquer empresa inbound: o artigo gera tráfego, às vezes gera cadastro, mas a conexão entre uma postagem específica e uma assinatura de clube fechada três semanas depois é invisível nos relatórios padrão.

Em e-commerce com recorrência, o conteúdo tem papéis distintos em partes diferentes da jornada — e confundir esses papéis leva a decisões de pauta equivocadas. Conteúdo de ativação pós-compra (que reduz churn precoce) é radicalmente diferente de conteúdo de topo que captura intenção de compra. Sem análise de atribuição, tudo parece igual.

**Esta task responde:** quais peças de conteúdo aparecem nas jornadas de clientes que se tornaram recorrentes — e onde você está perdendo visibilidade para buscas que precedem a primeira ou segunda compra?

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head de Conteúdo, Head de E-commerce |
| **Empresa** | E-commerce com blog, newsletter ou conteúdo como canal de aquisição/retenção relevante |
| **Investimento em conteúdo** | Produção de conteúdo há 12+ meses com tráfego orgânico mensurável |
| **Verticais** | Beleza, saúde, pet, alimentos — onde conteúdo educacional tem papel forte |
| **Sinal de compra** | "Produzimos conteúdo mas não sabemos o que realmente influencia a compra ou a recompra" |

---

## 3. Escopo

### O que esta task faz

- Cruza dados de comportamento no site (GA4), jornadas de conversão e histórico de pedidos para identificar quais conteúdos aparecem nas jornadas de clientes que compraram e recompraram
- Distingue conteúdo que influencia a primeira compra de conteúdo que influencia a recompra e retenção
- Analisa gap de SEO: termos que os melhores clientes pesquisam antes de converter, onde a empresa tem vs. não tem visibilidade
- Entrega recomendação de pauta orientada por LTV — não só por volume de tráfego

**Tipos de conteúdo relevantes para e-commerce com recorrência:**
- **Conteúdo de ativação pós-compra:** reduz churn precoce ao aumentar engajamento nos primeiros 30 dias
- **Conteúdo educacional sobre uso do produto:** aumenta engajamento e frequência de recompra
- **Conteúdo de comunidade (reviews, UGC, embaixadores):** amplia prova social e aumenta taxa de indicação
- **SEO de long tail de produto e problema:** captura intenção de compra alta antes da primeira visita

**Três camadas de análise:**
1. **Mapa de influência por conteúdo:** quais artigos e materiais aparecem nas jornadas de clientes que viraram recorrentes — incluindo jornadas de recompra, não só de primeira compra
2. **Análise de gap de SEO:** termos com intenção transacional e informacional que precedem conversão ou recompra, e onde a empresa não tem visibilidade
3. **Recomendação de pauta orientada por LTV:** temas a produzir com base no que os dados mostram que funciona para cada etapa (ativação, recompra, retenção)

### O que esta task **não** faz

- Não produz o conteúdo (ver IA-005)
- Não configura o GA4 ou resolve problemas de rastreamento
- Não substitui auditoria de SEO técnico

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para e-commerce

| Input | Descrição | Formato aceito |
|---|---|---|
| **GA4 export com dados de página** | Sessões, pageviews, eventos de conversão com URL de página | BigQuery export ou CSV |
| **Jornadas de conversão** | Sequência de páginas visitadas antes da primeira compra por usuário | GA4 export |
| **Histórico de pedidos com customer_id** | Para cruzar jornada de conteúdo com comportamento pós-compra (recompra) | VTEX export, CSV |
| **Google Search Console** | Impressões, cliques, posição por termo de busca | CSV export do GSC |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Dados de e-mail (cliques por conteúdo) | Impossibilita análise de influência de conteúdo enviado por e-mail |
| Segmentação de visitantes por cliente identificado vs. anônimo | Análise não distingue clientes recorrentes dos visitantes de primeira vez |
| Histórico de pauta publicado com datas | Impossibilita análise de performance relativa por tema e por momento da jornada |

### 4.3 Tratamento de dados pessoais (LGPD)

- GA4 e GSC: dados agregados por padrão, sem PII
- Histórico de pedidos: remover nome, e-mail, CPF; manter `customer_id` anonimizado

### 4.4 Formulário de onboarding

```
1. Qual é o volume mensal de conteúdo produzido? E há quanto tempo?
2. Você produz conteúdo para diferentes etapas do funil?
   (topo: aquisição / meio: ativação / fundo: recompra e retenção)
3. Você tem CRM com dados de pedidos que consegue cruzar com comportamento no site?
4. Quais temas ou formatos você suspeita que funcionam — mas não tem dados para provar?
5. Qual é a principal decisão de pauta que esta análise precisa subsidiar?
```

---

## 5. Output Specification

### Entregável 1 — Mapa de Influência por Conteúdo
**Formato:** PDF + XLSX

| URL / Conteúdo | Aparece em X% das jornadas de conversão | Etapa do funil | Frequência em recorrentes | Frequência em compradores únicos | Veredicto |
|---|---|---|---|---|---|
| /blog/como-usar-o-produto-X | 38% | Ativação pós-compra | Alta | Baixa | ✅ Influencia recompra |
| /blog/tendencias-2024 | 25% | Topo | Baixa | Alta | ⚠️ Tráfego sem conversão |

> **Diferencial para e-commerce:** a análise distingue conteúdo que influencia
> a **primeira compra** de conteúdo que influencia a **recompra** — o segundo
> é geralmente mais valioso e menos mapeado.

### Entregável 2 — Análise de Gap de SEO
**Formato:** PDF + XLSX
**Conteúdo:** termos que precedem conversão ou recompra, segmentados por: visibilidade boa, visibilidade fraca (oportunidade), sem visibilidade (gap).

**Métricas de atribuição específicas de e-commerce:**
- Conteúdo que aparece nas jornadas de clientes Champions (alto LTV)
- Conteúdo presente nas jornadas de recompra (não só de primeira compra)
- SEO por intenção: informacional (educação) vs. transacional (compra imediata) vs. comparativo

### Entregável 3 — Recomendação de Pauta Orientada por LTV
**Formato:** PDF + planilha de pauta (Google Sheets)
**Conteúdo:** lista de 10–15 temas recomendados com tema, formato sugerido, etapa do funil (aquisição / ativação / recompra / retenção), justificativa baseada em dados e volume de busca estimado.

### Entregável 4 — Relatório Executivo
**Formato:** PDF (máx. 12 páginas)

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 30 URLs/conteúdos analisados quanto à influência em conversão
- [ ] Análise distingue influência em jornadas de primeira compra vs. jornadas de recompra
- [ ] Mínimo de 20 termos de busca identificados como precedendo conversão ou recompra
- [ ] Recomendação de pauta com mínimo de 10 temas fundamentados em dados, distribuídos por etapa do funil

### Critérios de conformidade e entrega
- [ ] Nenhum dado pessoal nos entregáveis
- [ ] Entregáveis via Google Drive
- [ ] Handoff com decisor de conteúdo presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding + acesso aos dados
Dia 2    → Prazo para inputs

Dia 3–4  → Processamento de jornadas de conversão + cruzamento com histórico de pedidos
Dia 5    → Análise de influência: primeira compra vs. recompra
Dia 6    → Análise de gap de SEO (GSC + behavior patterns)
Dia 7    → Construção da recomendação de pauta por etapa do funil
Dia 8    → Redação do relatório executivo
Dia 9    → Revisão interna
Dia 10   → Envio + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Blog com 50–300 URLs, GSC configurado, histórico 12 meses, VTEX para cruzamento | R$ [X] |
| **Complex** | Hub com 300+ URLs, múltiplos domínios, dados de e-mail integrados | R$ [1,4X] |
| **Custom** | Multi-marca, múltiplos hubs de conteúdo | Sob consulta |

---

## 9. Protocolos de Exceção

### 9.1 GA4 sem rastreamento de jornada configurado
Se os eventos de GA4 não permitirem reconstrução de jornadas, a análise é limitada ao nível de página agregado. Documentar limitação e recomendar instrumentação antes de task subsequente.

### 9.2 Impossibilidade de cruzar conteúdo com dados de recompra
Se o `customer_id` do histórico de pedidos não puder ser conectado às sessões do GA4 (ausência de User ID configurado), a análise de recompra fica limitada. Documentar e recomendar configuração de User ID no GA4.

### 9.3 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
CONT-001 (esta task)
    │
    ├──→ IA-005: Geração de Conteúdo Orientada por Dados   [executar a pauta recomendada]
    └──→ OPS-001: Test & Learn Framework                   [testar formatos e CTAs nos conteúdos]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: tipos de conteúdo relevantes (ativação, educacional, comunidade, SEO transacional), distinção primeira compra vs. recompra, cruzamento com VTEX, pauta por etapa do funil |
