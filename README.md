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
- Receita cresce no segundo semestre; lida pela **data de ganho** (não pela data de criação), o pico do ano é dezembro (R$ 2,1 mi fechados no mês).

## Modelo de dados

Esquema estrela clássico:

- `fato_oportunidades` — 1.993 linhas: data de criação, vendedor, segmento, origem, etapa, valor estimado, ciclo em dias e **data de fechamento** (preenchida só nas etapas Fechado/Perdido; vazia nas oportunidades abertas).
- `dim_vendedores` — vendedor e região.
- `dim_segmentos` — segmento de mercado.
- `dim_data` — tabela de datas criada em DAX (`CALENDAR` + `ADDCOLUMNS` com ano, mês, nome do mês e trimestre). Relacionamento **ativo** com a data de criação e relacionamento **inativo** com a data de fechamento (ver seção USERELATIONSHIP abaixo). Como 27 oportunidades criadas em 2025 fecham no início de 2026, a `dim_data` deve cobrir 2025–2026: `CALENDAR(DATE(2025,1,1), DATE(2026,12,31))`.

## Tratamento no Power Query

O CSV usa ponto como separador decimal; o Power BI em português lê o ponto como separador de milhar e infla os valores. A correção foi feita na raiz, com tipo e localidade explícitos na etapa de transformação:

```powerquery
= Table.TransformColumnTypes(#"Cabeçalhos Promovidos",
    {{"id_oportunidade", Int64.Type}, {"data_criacao", type date},
     {"id_vendedor", Int64.Type}, {"id_segmento", Int64.Type},
     {"valor_estimado", type number}, {"ciclo_dias", type number},
     {"data_fechamento", type date}}, "en-US")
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

## Receita pela data de ganho (USERELATIONSHIP)

Com a `dim_data` ligada só à data de criação, o gráfico de receita por mês mostra a **coorte de entrada**: oportunidades criadas naquele mês, mesmo que tenham fechado meses depois. Para ler a receita pelo mês em que o dinheiro foi ganho, o modelo usa um segundo relacionamento, **inativo**, entre `dim_data[Date]` e `fato_oportunidades[data_fechamento]`, ativado só dentro da medida:

```dax
Receita Fechada (data de ganho) =
CALCULATE(
    [Receita Fechada],
    USERELATIONSHIP(dim_data[Date], fato_oportunidades[data_fechamento])
)
```

Assim, oportunidades criadas continuam sendo lidas pela data de entrada e receita fechada pela data de ganho, sem duplicar a tabela de datas e sem cruzar coortes na taxa de conversão. É essa medida que alimenta o gráfico "Receita fechada por mês" da Visão Executiva.

> Refinamento sugerido num comentário do LinkedIn por um analista de dados da comunidade — obrigado pela revisão.

### Aplicar no .pbix (2 minutos no Power BI Desktop)

O arquivo `funil-vetta-v2.pbix` publicado ainda traz o modelo anterior; a coluna nova já está no CSV e no script gerador. Para atualizar o dashboard:

1. Abra o `.pbix`, vá em **Transformar dados** e confira se a consulta `fato_oportunidades` aponta para o CSV atualizado; a coluna `data_fechamento` entra como data (fórmula do Power Query acima). **Fechar e aplicar**.
2. Se a `dim_data` só cobre 2025, edite a fórmula dela para `CALENDAR(DATE(2025,1,1), DATE(2026,12,31))` mantendo as colunas `Ano`, `Mes`, `MesNome` e `Trimestre`.
3. Na exibição **Modelo**, arraste `dim_data[Date]` até `fato_oportunidades[data_fechamento]`. O Power BI cria o relacionamento como **inativo** (linha tracejada), porque já existe o ativo com `data_criacao` — é assim mesmo, não ative.
4. Crie a medida `Receita Fechada (data de ganho)` colando o DAX acima.
5. No gráfico "Receita fechada por mês", troque o valor de `Receita Fechada` para `Receita Fechada (data de ganho)`. Confira: o total continua R$ 11,8 mi e o pico mensal passa a ser dezembro.
6. Salve e, se quiser, suba o `.pbix` atualizado no GitHub substituindo o atual.

## Arquivos

- [`funil-vetta-v2.pbix`](funil-vetta-v2.pbix) — dashboard completo (abrir no Power BI Desktop, gratuito).
- [`dados/`](dados/) — os três CSVs do modelo.
- [`gerar_dados.py`](gerar_dados.py) — script que gera o dataset sintético.
- [`logo-vetta-cambio.png`](logo-vetta-cambio.png) — identidade visual da empresa fictícia.

## Como reproduzir

1. Rode `python gerar_dados.py` para regenerar os CSVs.
2. Abra o `.pbix` no Power BI Desktop — ou importe os CSVs do zero e recrie modelo, medidas e visuais seguindo este README.

---

**Rodolfo Curvo** — Analista de Dados Júnior · Cibersegurança Júnior · [rodolfocurvo.dev.br](https://rodolfocurvo.dev.br)
