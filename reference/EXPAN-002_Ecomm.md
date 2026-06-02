## EXPAN-002
# Task Spec: Demand Sensing e Análise de Mercado
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           EXPAN-002
Versão:       1.1.0
Domínio:      Expansão
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         3
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. As adaptações principais estão nas fontes de sinal de
> demanda relevantes para o segmento e na questão central de expansão.
> O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Decisões de expansão em operações de e-commerce são tomadas com base em intuição do gestor, benchmarks de concorrentes, ou relatórios de tendência genéricos que chegam tarde. O que está acontecendo com a demanda por determinada categoria hoje — crescendo, estável ou declinando — raramente é monitorado de forma sistemática.

Em e-commerce com recorrência, a questão de expansão tem uma dimensão específica: antes de investir em um novo produto, nova categoria ou nova praça, é preciso saber se a demanda está crescendo ou se a empresa está perdendo share em seu mercado atual.

**Esta task transforma uma tese de expansão em uma decisão informada — com sinais de comportamento do mercado mais recentes do que qualquer relatório publicado.**

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CEO, CMO, Head de E-commerce, Head de Produto |
| **Empresa** | E-commerce com recorrência — GMV R$5M–50M, dominando uma categoria inicial |
| **Momento** | Avaliando nova categoria de produto, nova praça ou novo vertical de clube |
| **Sinal de compra** | Tem tese de expansão mas sem evidência de demanda; ou sente pressão competitiva no core sem entender o sinal |

---

## 3. Escopo

### O que esta task faz

**Mapeamento de demanda e tendência — com sinais específicos de e-commerce:**
- Volume e trajetória de busca para os termos relevantes à categoria de produto em análise
- Sazonalidade específica da vertical (ex: beleza: datas comemorativas; pet: início do verão; alimentos: início do ano)
- Dados de marketplace (Amazon, Mercado Livre) como proxy de demanda e precificação de categoria
- Movimentos de preço e posicionamento de concorrentes diretos
- Novos entrantes com proposta de clube similar
- Decomposição de sazonalidade, tendência de longo prazo e aceleração recente

**Análise competitiva de visibilidade:**
- Onde os concorrentes estão capturando atenção no segmento alvo
- Gaps de presença que representam oportunidade de entrada
- Movimentos recentes de competidores: lançamentos de produto, clubes, precificação

**Estimativa de potencial endereçável:**
- Estimativa bottom-up baseada em comportamento de busca e taxas de conversão do próprio negócio
- Não o TAM genérico de relatório de consultoria

**Questão central para e-commerce:**
> "A demanda por esta categoria/produto está crescendo ou a empresa está perdendo share? Devo expandir ou defender posição no core primeiro?"

### O que esta task **não** faz

- Não substitui pesquisa qualitativa com clientes
- Não entrega plano de lançamento ou go-to-market
- Não cobre categorias com volume de busca muito baixo

---

## 4. Input Contract

### 4.1 Inputs obrigatórios

| Input | Descrição | Formato aceito |
|---|---|---|
| **Definição do mercado a analisar** | Categoria de produto, vertical ou praça em avaliação | Formulário de onboarding |
| **Lista de concorrentes relevantes** | Mínimo 3 concorrentes diretos ou referências no segmento | Formulário de onboarding |
| **Dados de conversão próprios** | Taxa de conversão atual por categoria (para calibrar estimativa) | CSV ou onboarding |
| **Hipótese de expansão** | Por que você acredita que há oportunidade | Formulário de onboarding |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Análise de cohort por vertical (AQUIS-002) | Impossibilita identificar onde há mais clientes como os de melhor LTV |
| Histórico de campanhas na categoria alvo | Impossibilita análise de ROAS histórico como baseline |
| Dados de performance em marketplace | Impossibilita validação de demanda por canal complementar |

### 4.3 Formulário de onboarding

```
1. Qual categoria, produto ou praça você está considerando para expansão?
2. Qual é a hipótese de oportunidade?
   (ex: "acreditamos que suplementos para pets tem demanda crescente e poucos concorrentes com clube")
3. Quais são os principais concorrentes neste segmento? Têm clube?
4. Qual é o prazo esperado para tomar a decisão de expansão?
5. O que faria você desistir da expansão? (critério de kill)
6. Você já vende algo nesta categoria? Se sim, qual a performance atual?
```

---

## 5. Output Specification

### Entregável 1 — Mapa de Demanda e Tendência
**Formato:** PDF + visualizações
**Conteúdo:**
- Curvas de volume de busca para os 20 termos mais relevantes à categoria
- Sazonalidade específica da vertical (com histórico de 24+ meses para identificar padrão)
- Dados de marketplace (Amazon BR, Mercado Livre) como proxy de demanda: volume de sellers, BSR de produtos similares, faixas de preço praticadas
- Decomposição de sazonalidade vs. tendência estrutural
- Sinal de aceleração ou desaceleração

### Entregável 2 — Análise Competitiva de Visibilidade
**Formato:** PDF + XLSX

| Concorrente | Tem clube? | Canais principais | Share of Voice (SEO) | Faixa de preço | Gaps identificados | Ameaça |
|---|---|---|---|---|---|---|
| Marca A | Sim | Google + Instagram | 28% | R$X–Y/mês | Sem presença em vertical Z | Alta |
| Marca B | Não | Meta + influencer | 15% | R$X–Y | Sem SEO estruturado | Média |

### Entregável 3 — Estimativa de Potencial Endereçável
**Formato:** seção no PDF + planilha de premissas (XLSX)
**Conteúdo:** estimativa bottom-up com metodologia declarada, premissas explícitas e range (conservador / base / otimista).

### Entregável 4 — Recomendação de Go / No-Go com Condições
**Formato:** 1 página executiva + slide de 1 página
**Conteúdo:** decisão recomendada com condições que mudariam a recomendação e sinais a monitorar.

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 20 termos de busca analisados com volume e tendência
- [ ] Dados de marketplace incluídos (Amazon BR e/ou Mercado Livre)
- [ ] Sazonalidade da vertical documentada com histórico de 24+ meses
- [ ] Mínimo de 3 concorrentes mapeados em visibilidade e presença de clube
- [ ] Estimativa de potencial com premissas declaradas e 3 cenários
- [ ] Recomendação de Go / No-Go com justificativa e critério de kill declarado

### Critérios de entrega
- [ ] Entregáveis via Google Drive
- [ ] Handoff com CEO ou decisor de produto/categoria presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding
Dia 2    → Prazo para inputs

Dia 3–4  → Mapeamento de demanda (busca + marketplace + sazonalidade da vertical)
Dia 5–6  → Análise competitiva de visibilidade (incluindo mapeamento de clube)
Dia 7    → Estimativa de potencial endereçável
Dia 8    → Recomendação Go/No-Go + redação do relatório
Dia 9    → Revisão interna
Dia 10   → Envio + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | 1 categoria/vertical, 3–5 concorrentes, análise nacional | R$ [X] |
| **Complex** | 2–3 categorias comparadas, análise regional detalhada, múltiplos marketplaces | R$ [1,4X] |
| **Custom** | Mercados internacionais, categorias sem dados de busca estruturados | Sob consulta |

---

## 9. Protocolos de Exceção

### 9.1 Volume de busca insuficiente
Se o volume de busca para os termos principais for inferior ao limiar de significância (< 1.000 buscas/mês), a Conectivo documenta a limitação e adapta a análise para sinais alternativos: dados de marketplace, reviews em plataformas, grupos de comunidade online.

### 9.2 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — opcional como pré-task
    │
EXPAN-002 (esta task)
    │
    ├──→ IA-004: Inteligência Competitiva Automatizada   [monitoramento contínuo pós-decisão]
    ├──→ AQUIS-002: Cohort por Canal                     [cruzar demanda com perfil do melhor cliente]
    └──→ MÍDIA-001: Atribuição de Mídia                  [calibrar budget na nova categoria após lançamento]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: sinais de demanda de e-commerce (marketplace, sazonalidade de vertical), mapeamento de clube nos concorrentes, questão central de share vs. expansão |
