**Português** · [English](README.en.md) · [Español](README.es.md)

# Dashboard Comercial B2B — Power BI

Dashboard executivo de funil comercial para a **Vetta Câmbio**, corretora de câmbio B2B **fictícia**, construído no Power BI Desktop a partir de um dataset sintético gerado em Python. O projeto junta minha experiência real em operações comerciais e financeiras com análise de dados: modelo em esquema estrela, tratamento no Power Query, medidas DAX e três páginas de leitura executiva.

> **Dados sintéticos.** Nenhum dado real de empresa ou pessoa. O cenário foi gerado pelo script [`gerar_dados.py`](gerar_dados.py) com semente fixa, então qualquer pessoa reproduz exatamente os mesmos números.

## O cenário

1.993 oportunidades comerciais de 2025, 6 vendedores, 6 segmentos (Importação, Exportação, E-commerce, Indústria, Agro e Serviços), 5 origens de lead e funil completo: Prospecção → Reunião → Proposta → Negociação → Fechado/Perdido.

**Resultados do ano:** 216 oportunidades fechadas, R$ 11,8 milhões em volume fechado, conversão geral de 11% e ticket médio de R$ 54,7 mil.

## Páginas do dashboard

1. **Visão Executiva** — KPIs (receita fechada, fechadas, conversão, ticket médio), receita por mês, funil por etapa, receita por vendedor e caixa de leitura executiva.
2. **Desempenho** — ranking dos vendedores: oportunidades, fechadas, conversão, receita, ticket médio e ciclo médio de venda.
3. **Segmentos** — receita por segmento e origem do pipeline.

## Leituras que o dashboard entrega

- **Diego Santos** lidera em receita (R$ 3,0 mi) com ticket de R$ 79 mil — perfil de contas enterprise, fecha menos e maior.
- **Ana Ribeiro e Bruno Costa** têm a maior conversão da equipe (13%).
- **Prospecção ativa** gera 46% do pipeline; inbound responde por 20%.
- **Agro e Importação** são os segmentos de maior receita; E-commerce, o menor.
- Receita cresce no segundo semestre, com pico em outubro.

## Modelo de dados

Esquema estrela clássico:

- `fato_oportunidades` — 1.993 linhas: data, vendedor, segmento, origem, etapa, valor estimado e ciclo em dias.
- `dim_vendedores` — vendedor e região.
- `dim_segmentos` — segmento de mercado.
- `dim_data` — tabela de datas criada em DAX (`CALENDAR` + `ADDCOLUMNS` com ano, mês, nome do mês e trimestre), relacionada à data de criação.

## Tratamento no Power Query

O CSV usa ponto como separador decimal; o Power BI em português lê o ponto como separador de milhar e infla os valores. A correção foi feita na raiz, com tipo e localidade explícitos na etapa de transformação:

```powerquery
= Table.TransformColumnTypes(#"Cabeçalhos Promovidos",
    {{"id_oportunidade", Int64.Type}, {"data_criacao", type date},
     {"id_vendedor", Int64.Type}, {"id_segmento", Int64.Type},
     {"valor_estimado", type number}, {"ciclo_dias", type number}}, "en-US")
```

O erro foi detectado conferindo a conta: ticket médio × fechadas não batia com a receita. Conferir número antes de publicar é parte do trabalho.

## Medidas DAX

```dax
Total Oportunidades = COUNTROWS(fato_oportunidades)

Fechadas = CALCULATE([Total Oportunidades], fato_oportunidades[etapa] = "Fechado")

Receita Fechada = CALCULATE(SUM(fato_oportunidades[valor_estimado]),
                    fato_oportunidades[etapa] = "Fechado")

Taxa de Conversao = DIVIDE([Fechadas], [Total Oportunidades])

Ticket Medio = DIVIDE([Receita Fechada], [Fechadas])

Pipeline Aberto = CALCULATE(SUM(fato_oportunidades[valor_estimado]),
                    fato_oportunidades[etapa] IN {"Prospecção", "Reunião", "Proposta", "Negociação"})

Ciclo Medio Dias = CALCULATE(AVERAGE(fato_oportunidades[ciclo_dias]),
                     fato_oportunidades[etapa] = "Fechado")

Perdidas = CALCULATE([Total Oportunidades], fato_oportunidades[etapa] = "Perdido")
```

## Arquivos

- [`funil-comercial-cambio.pbix`](funil-comercial-cambio.pbix) — dashboard completo (abrir no Power BI Desktop, gratuito).
- [`dados/`](dados/) — os três CSVs do modelo.
- [`gerar_dados.py`](gerar_dados.py) — script que gera o dataset sintético.
- [`logo-vetta-cambio.png`](logo-vetta-cambio.png) — identidade visual da empresa fictícia.

## Como reproduzir

1. Rode `python gerar_dados.py` para regenerar os CSVs.
2. Abra o `.pbix` no Power BI Desktop — ou importe os CSVs do zero e recrie modelo, medidas e visuais seguindo este README.

---

**Rodolfo Curvo** — Analista de Dados Júnior · Cibersegurança Júnior · [rodolfocurvo.dev.br](https://rodolfocurvo.dev.br)
