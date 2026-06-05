# Design — Narrativas Comerciais dos Cases Conectivo

**Data:** 2026-06-05
**Autor:** Cairo Cananéa
**Status:** Aprovado

---

## Objetivo

Criar um case study comercial em markdown para cada um dos três cases demo da Conectivo
(`dp-pet-001`, `dp-moda-001`, `dp-saas-001`). Os arquivos serão usados em materiais de
venda (decks, PDFs, site) tendo como público-alvo gestores prospects que ainda não
conhecem a Conectivo.

---

## Abordagem: P/S/R (Problema → Solução → Resultado)

Estrutura clássica de case study para vendas. Seções rotuladas, métricas em destaque,
escaneável em 30 segundos. Quote fictícia do gestor ancora o problema emocionalmente.

---

## Estrutura de cada arquivo

```
# Case Study: [Setor genérico]

[Resumo executivo — 2 linhas]

> "Quote do gestor âncora o problema"
> — [Persona genérica]

## Cenário

Empresa, tamanho, modelo de negócio, maturidade de dados.

## Desafio

O que o gestor enfrentava: decisões por intuição, dados dispersos, sem modelo preditivo.

## O que a Conectivo fez

Tasks entregues em ordem: DIAG-001 → modelo principal → análise secundária.
O que cada task revelou e decidiu.

## Resultados

Métricas reais dos outputs + implicação de negócio para o gestor.

## Próximos passos

O que a empresa pode fazer agora com os dados gerados.
```

---

## Mapeamento por case

### dp-pet-001 — E-commerce pet

| Campo | Valor |
|-------|-------|
| Setor genérico | E-commerce de produtos para pets, ~40k pedidos/período |
| Persona | Head de CRM |
| Tasks narradas | DIAG-001, RETEN-001, AQUIS-002 |
| Número âncora | 61.7% da base em risco crítico de churn |
| Desafio central | Alta rotatividade de clientes, incapacidade de priorizar ações de retenção |
| Resultado principal | Modelo AUC 0.96, Precision@Top20% = 1.0 — zero desperdício de budget de retenção |
| Resultado secundário | TikTok identificado como canal #1 (LTV R$1.109, retenção D90 86%) |

### dp-moda-001 — Varejista de moda mid-market

| Campo | Valor |
|-------|-------|
| Setor genérico | Varejista de moda mid-market, ~20k pedidos/período |
| Persona | Diretora de Marketing |
| Tasks narradas | DIAG-001, RETEN-001, EXPAN-001, AQUIS-002 |
| Número âncora | R$1,6M de LTV projetado em 12 meses na base ativa |
| Desafio central | Sem visão de quem são os clientes de alto valor; budget de mídia alocado sem base |
| Resultado principal | Segmentação RFM: 19.5% Champions (LTV R$873), 42.7% em risco crítico mapeados |
| Resultado secundário | Influencer como canal #1 (LTV R$965); realocação de budget recomendada |

### dp-saas-001 — SaaS B2B

| Campo | Valor |
|-------|-------|
| Setor genérico | Empresa B2B SaaS, ARR R$2M–R$20M |
| Persona | VP de Vendas |
| Tasks narradas | DIAG-001, RETEN-001, AQUIS-001 (bloqueado) |
| Número âncora | 21.8% da base em churn crítico identificados antes de qualquer perda |
| Desafio central | SDR sem critério objetivo de priorização; suspeita de que canais de inbound convertem mais |
| Resultado principal | Churn crítico mapeado com playbook de ação imediata para CS |
| Diferencial narrativo | Lead scoring bloqueado automaticamente (AUC 0.51) — a plataforma protege o cliente de modelos ruins |

---

## Localização dos arquivos de saída

```
cases/dp-pet-001/outputs/narrative.md
cases/dp-moda-001/outputs/narrative.md
cases/dp-saas-001/outputs/narrative.md
```

---

## Diretrizes de tom

- Linguagem executiva, direta — sem jargão de data science desnecessário
- Métricas sempre com contexto de negócio ("AUC 0.96 → zero desperdício no top 20% de risco")
- Quote fictícia verossímil, genérica o suficiente para ser substituída por uma real
- Tamanho alvo: 400–600 palavras por case (escaneável, não exaustivo)
