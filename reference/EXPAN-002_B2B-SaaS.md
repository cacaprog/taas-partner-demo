## EXPAN-002
# Task Spec: Demand Sensing e Análise de Mercado
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           EXPAN-002
Versão:       1.1.0
Domínio:      Expansão
ICP:          B2B SaaS (ARR R$2M–20M)
Tier:         3
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> As adaptações principais estão nas fontes de sinal de demanda (intent data, review sites,
> movimentos de concorrentes por stack tecnológico) e na questão central de expansão para
> este segmento. O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> Decisões de expansão em empresas de SaaS são tomadas com base em intuição do fundador, benchmarks de concorrentes, ou pesquisa de mercado cara e lenta. O relatório de TAM genérico da consultoria diz que o mercado tem R$X bilhões — mas não diz se há demanda real para o produto atual, no segmento alvo, no momento certo.

Em B2B SaaS, existe uma terceira fonte de evidência que a maioria das empresas não usa sistematicamente: sinais digitais de comportamento que o mercado já está produzindo. Buscas por categoria de problema, crescimento de adoção de tecnologias complementares, intent data de terceiros (G2, Bombora), movimentos estratégicos de concorrentes (vagas abertas, mudanças de pricing, campanhas de conquista).

**Esta task transforma uma tese de expansão em uma decisão informada — sem o custo e o tempo de uma pesquisa de mercado tradicional, e com sinais mais recentes do que qualquer relatório publicado.**

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CEO, CMO, Head of Strategy, Head of Product |
| **Empresa** | B2B SaaS — ARR R$2M–20M, domina um segmento inicial e avalia onde crescer |
| **Momento** | Avaliando novo vertical, novo porte de empresa (ex: SMB → Mid-Market), ou novo produto adjacente |
| **Sinal de compra** | Tem tese de expansão mas sem evidência de demanda; ou reage a movimento de concorrente sem entender o sinal |

---

## 3. Escopo

### O que esta task faz

**Mapeamento de demanda e tendência — com sinais específicos de B2B SaaS:**
- Volume e trajetória de busca para os termos relevantes ao problema que o produto resolve (não apenas o nome do produto)
- Intent data de terceiros: tendências de comparação em G2, Capterra e Bombora
- Crescimento de adoção de tecnologias complementares (proxy de demanda adjacente)
- Vagas abertas pelos concorrentes no segmento alvo (indicam direção estratégica deles)
- Decomposição de sazonalidade, tendência de longo prazo e aceleração ou desaceleração recente

**Análise competitiva de visibilidade:**
- Onde os concorrentes estão capturando atenção no segmento alvo — canais, mensagens, segmentos
- Gaps de presença que representam oportunidade de entrada com menor disputa
- Movimentos recentes de competidores: pricing, posicionamento, campanhas de conquista

**Estimativa de potencial endereçável:**
- Estimativa bottom-up baseada em comportamento de busca e padrões de conversão do próprio negócio
- Não o TAM genérico de relatório de consultoria

**Questão central para B2B SaaS:**
> "O mercado está crescendo e há espaço para expandir — ou precisamos defender posição no core primeiro?"

### O que esta task **não** faz

- Não substitui pesquisa qualitativa com clientes do segmento alvo
- Não entrega plano de go-to-market ou estratégia de lançamento
- Não cobre mercados sem presença digital monitorável

---

## 4. Input Contract

### 4.1 Inputs obrigatórios

| Input                                | Descrição                                                                    | Formato aceito           |
| ------------------------------------ | ---------------------------------------------------------------------------- | ------------------------ |
| **Definição do mercado a analisar**  | Vertical, porte de empresa ou produto específico em avaliação                | Formulário de onboarding |
| **Lista de concorrentes relevantes** | Mínimo 3 concorrentes diretos ou referências no segmento alvo                | Formulário de onboarding |
| **Dados de conversão próprios**      | Taxa de conversão atual por segmento (para calibrar estimativa de potencial) | CSV ou onboarding        |
| **Hipótese de expansão**             | Por que você acredita que há oportunidade neste mercado ou segmento          | Formulário de onboarding |

### 4.2 Inputs desejáveis

| Input                                      | Impacto se ausente                                                   |
| ------------------------------------------ | -------------------------------------------------------------------- |
| Análise de cohort por segmento (AQUIS-002) | Impossibilita identificar onde há mais contas como as de melhor NRR  |
| Dados de CRM por vertical atual            | Impossibilita validar hipótese com dados internos de conversão       |
| Acesso a ferramentas SEO (SEMrush, Ahrefs) | Impossibilita análise de share of voice dos concorrentes no segmento |
| Histórico de campanhas no segmento alvo    | Impossibilita análise de ROAS histórico como baseline                |

### 4.3 Tratamento de dados pessoais (LGPD)

Análise de mercado usa dados públicos e dados próprios agregados — sem PII por padrão.

### 4.4 Formulário de onboarding

```
1. Qual segmento, vertical ou porte de empresa você está considerando para expansão?
2. Qual é a hipótese de oportunidade? (ex: "acreditamos que Mid-Market de fintech tem o mesmo
   problema que resolvemos para SMB de varejo")
3. Quais são os principais concorrentes neste segmento? Eles são os mesmos do core ou diferentes?
4. Qual é o prazo esperado para tomar a decisão de expansão?
5. O que faria você desistir da expansão? (critério de kill)
6. Você tem clientes atuais neste segmento? Se sim, qual a taxa de conversão e NRR deles?
```

---

## 5. Output Specification

### Entregável 1 — Mapa de Demanda e Tendência
**Formato:** PDF + visualizações
**Conteúdo:**
- Curvas de volume de busca para os 20 termos mais relevantes ao problema que o produto resolve (foco em busca por problema, não por nome de produto)
- Intent data de G2/Capterra: tendências de comparação e reviews no segmento
- Sinal de adoção de tecnologias complementares (proxy de demanda adjacente)
- Decomposição de sazonalidade vs. tendência estrutural
- Sinal de aceleração ou desaceleração

### Entregável 2 — Análise Competitiva de Visibilidade no Segmento
**Formato:** PDF + XLSX

| Concorrente | Canais principais no segmento | Share of Voice (SEO) | Gaps identificados | Vagas abertas (sinal estratégico) | Ameaça |
|---|---|---|---|---|---|
| Empresa A | Google + LinkedIn | 32% | Não cobre vertical X | 5 vagas de Sales para Mid-Market | Alta |
| Empresa B | SEO + conteúdo | 18% | Sem presença em vertical Y | 0 vagas no segmento | Baixa |

### Entregável 3 — Estimativa de Potencial Endereçável
**Formato:** seção no PDF + planilha de premissas (XLSX)
**Conteúdo:** estimativa bottom-up com metodologia declarada, premissas explícitas e range (conservador / base / otimista). Premissas derivadas dos dados de conversão e NRR atuais por segmento.

### Entregável 4 — Recomendação de Go / No-Go com Condições
**Formato:** 1 página executiva + slide de 1 página
**Conteúdo:** decisão recomendada com as condições que mudariam a recomendação, e os sinais a monitorar nos próximos 90 dias.

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 20 termos de busca analisados com volume e tendência (foco em busca por problema)
- [ ] Intent data de pelo menos 1 plataforma de review (G2, Capterra) incluído
- [ ] Mínimo de 3 concorrentes mapeados em visibilidade no segmento alvo
- [ ] Estimativa de potencial com premissas declaradas e 3 cenários
- [ ] Recomendação de Go / No-Go com justificativa baseada em dados e critério de kill declarado

### Critérios de entrega
- [ ] Entregáveis via Google Drive
- [ ] Handoff com CEO ou decisor de estratégia presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding
Dia 2    → Prazo para inputs

Dia 3–4  → Mapeamento de demanda (busca + intent data + tecnologias complementares)
Dia 5–6  → Análise competitiva de visibilidade no segmento (incluindo vagas abertas)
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
| **Standard** | 1 segmento / vertical, 3–5 concorrentes, análise nacional | R$ [X] |
| **Complex** | 2–3 segmentos comparados, análise de múltiplos portes de empresa | R$ [1,4X] |
| **Custom** | Mercados internacionais, múltiplos segmentos, integração com intent data pago (Bombora) | Sob consulta |

---

## 9. Protocolos de Exceção

### 9.1 Mercado com volume de busca insuficiente
Se o volume de busca para os termos principais for inferior ao limiar de significância (< 1.000 buscas/mês), a Conectivo documenta a limitação e adapta a análise para sinais alternativos: G2 reviews, Capterra comparações, vagas abertas por concorrentes, comunidades de Slack ou fóruns especializados.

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
    ├──→ AQUIS-002: Cohort por Canal                     [cruzar demanda com perfil das melhores contas]
    └──→ MÍDIA-001: Atribuição de Mídia                  [calibrar budget no novo segmento após lançamento]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: sinais de demanda (intent data, G2/Capterra, vagas abertas, tecnologias complementares), questão central de expansão SaaS |
