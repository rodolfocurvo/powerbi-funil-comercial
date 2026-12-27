[Português](README.md) · [English](README.en.md) · **Español**

# Dashboard Comercial B2B — Power BI

Dashboard ejecutivo de embudo comercial para **Vetta Câmbio**, corredora de divisas B2B **ficticia**, construido en Power BI Desktop a partir de un dataset sintético generado en Python. El proyecto une mi experiencia real en operaciones comerciales y financieras con el análisis de datos: modelo en esquema estrella, tratamiento en Power Query, medidas DAX y tres páginas de lectura ejecutiva.

> **Datos sintéticos.** Ningún dato real de empresa o persona. El escenario fue generado por el script [`gerar_dados.py`](gerar_dados.py) con semilla fija, así cualquiera reproduce exactamente los mismos números.

## El escenario

1.993 oportunidades comerciales de 2025, 6 vendedores, 6 segmentos (Importación, Exportación, E-commerce, Industria, Agro y Servicios), 5 orígenes de lead y embudo completo: Prospección → Reunión → Propuesta → Negociación → Cerrado/Perdido.

**Resultados del año:** 216 oportunidades cerradas, R$ 11,8 millones en volumen cerrado, conversión general del 11% y ticket promedio de R$ 54,7 mil.

## Páginas del dashboard

1. **Visión Ejecutiva** — KPIs (ingreso cerrado, cerradas, conversión, ticket promedio), ingreso por mes, embudo por etapa, ingreso por vendedor y caja de lectura ejecutiva.
2. **Desempeño** — ranking de vendedores: oportunidades, cerradas, conversión, ingreso, ticket promedio y ciclo promedio de venta.
3. **Segmentos** — ingreso por segmento y origen del pipeline.

## Lecturas que entrega el dashboard

- **Diego Santos** lidera en ingreso (R$ 3,0 mi) con ticket de R$ 79 mil — perfil de cuentas enterprise: cierra menos y más grande.
- **Ana Ribeiro y Bruno Costa** tienen la mayor conversión del equipo (13%).
- La **prospección activa** genera el 46% del pipeline; el inbound responde por el 20%.
- **Agro e Importación** son los segmentos de mayor ingreso; E-commerce, el menor.
- El ingreso crece en el segundo semestre, con pico en octubre.

## Modelo de datos

Esquema estrella clásico:

- `fato_oportunidades` — 1.993 filas: fecha, vendedor, segmento, origen, etapa, valor estimado y ciclo en días.
- `dim_vendedores` — vendedor y región.
- `dim_segmentos` — segmento de mercado.
- `dim_data` — tabla de fechas creada en DAX (`CALENDAR` + `ADDCOLUMNS` con año, mes, nombre del mes y trimestre), relacionada con la fecha de creación.

## Tratamiento en Power Query

El CSV usa punto como separador decimal; Power BI en portugués lee el punto como separador de miles e infla los valores. La corrección se hizo en la raíz, con tipo y localidad explícitos en el paso de transformación:

```powerquery
= Table.TransformColumnTypes(#"Cabeçalhos Promovidos",
    {{"id_oportunidade", Int64.Type}, {"data_criacao", type date},
     {"id_vendedor", Int64.Type}, {"id_segmento", Int64.Type},
     {"valor_estimado", type number}, {"ciclo_dias", type number}}, "en-US")
```

El error se detectó verificando la cuenta: ticket promedio × cerradas no coincidía con el ingreso. Verificar el número antes de publicar es parte del trabajo.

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

## Archivos

- [`funil-comercial-cambio.pbix`](funil-comercial-cambio.pbix) — dashboard completo (abrir en Power BI Desktop, gratuito).
- [`dados/`](dados/) — los tres CSV del modelo.
- [`gerar_dados.py`](gerar_dados.py) — script que genera el dataset sintético.
- [`logo-vetta-cambio.png`](logo-vetta-cambio.png) — identidad visual de la empresa ficticia.

## Cómo reproducir

1. Ejecuta `python gerar_dados.py` para regenerar los CSV.
2. Abre el `.pbix` en Power BI Desktop — o importa los CSV desde cero y recrea modelo, medidas y visuales siguiendo este README.

---

**Rodolfo Curvo** — Analista de Datos Junior · Ciberseguridad Junior · [rodolfocurvo.dev.br](https://rodolfocurvo.dev.br)
