# Input Contract — dp-saas-001 / AQUIS-001

**Cliente**: ACME SA
**Vertical**: B2B SaaS (ARR R$2M–20M)
**Data**: 2026-06-02

---

## Definição de MQL Atual

O cliente define um lead como **MQL (Marketing Qualified Lead)** quando atende **2 ou mais** dos critérios abaixo:

- Cargo é um dos: CMO, Head of Growth, VP Sales, CEO, Founder
- Empresa com 51–500 funcionários
- Solicitou demo ou está em trial ativo
- Abriu pelo menos 1 e-mail de nurture na última semana
- Visitou a página de preços pelo menos 1 vez

**Observação do cliente**: "Sabemos que esse critério é manual e subjetivo. O time de SDR suspeita que leads de inbound_seo convertem muito mais do que leads de cold_outbound, mas ainda não temos dados para confirmar."

## Definição de Conversão

Conversão primária: lead se tornou cliente pagante (MRR > 0 no CRM) em até 90 dias.

## CRM

HubSpot. Campos `lifecycle_stage`, `lead_source` e `close_date` estão preenchidos consistentemente desde Janeiro 2025.
