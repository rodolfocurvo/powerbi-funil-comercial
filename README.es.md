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
- El ingreso crece en el segundo semestre; leído por la **fecha de cierre ganado** (no por la de creación), el pico del año es diciembre (R$ 2,1 mi cerrados en el mes).

## Modelo de datos

Esquema estrella clásico:

- `fato_oportunidades` — 1.993 filas: fecha de creación, vendedor, segmento, origen, etapa, valor estimado, ciclo en días y **fecha de cierre** (completa solo en las etapas Cerrado/Perdido; vacía en las oportunidades abiertas).
- `dim_vendedores` — vendedor y región.
- `dim_segmentos` — segmento de mercado.
- `dim_data` — tabla de fechas creada en DAX (`CALENDAR` + `ADDCOLUMNS` con año, mes, nombre del mes y trimestre). Relación **activa** con la fecha de creación y relación **inactiva** con la fecha de cierre (ver la sección USERELATIONSHIP abajo). Como 27 oportunidades creadas en 2025 cierran a inicios de 2026, `dim_data` debe cubrir 2025–2026: `CALENDAR(DATE(2025,1,1), DATE(2026,12,31))`.

## Tratamiento en Power Query

El CSV usa punto como separador decimal; Power BI en portugués lee el punto como separador de miles e infla los valores. La corrección se hizo en la raíz, con tipo y localidad explícitos en el paso de transformación:

```powerquery
= Table.TransformColumnTypes(#"Cabeçalhos Promovidos",
    {{"id_oportunidade", Int64.Type}, {"data_criacao", type date},
     {"id_vendedor", Int64.Type}, {"id_segmento", Int64.Type},
     {"valor_estimado", type number}, {"ciclo_dias", type number},
     {"data_fechamento", type date}}, "en-US")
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

## Ingreso por fecha de cierre ganado (USERELATIONSHIP)

Con `dim_data` vinculada solo a la fecha de creación, el gráfico de ingreso por mes muestra la **cohorte de entrada**: oportunidades creadas ese mes, aunque hayan cerrado meses después. Para leer el ingreso por el mes en que el dinero realmente se ganó, el modelo usa una segunda relación, **inactiva**, entre `dim_data[Date]` y `fato_oportunidades[data_fechamento]`, activada solo dentro de la medida:

```dax
Receita Fechada (data de ganho) =
CALCULATE(
    [Receita Fechada],
    USERELATIONSHIP(dim_data[Date], fato_oportunidades[data_fechamento])
)
```

Así, las oportunidades creadas se siguen leyendo por fecha de entrada y el ingreso cerrado por fecha de cierre ganado, sin duplicar la tabla de fechas y sin cruzar cohortes en la tasa de conversión. Es esta medida la que alimenta el gráfico "Ingreso cerrado por mes" de la Visión Ejecutiva.

> Refinamiento sugerido en un comentario de LinkedIn por un analista de datos de la comunidad — gracias por la revisión.

### Aplicarlo en el .pbix (2 minutos en Power BI Desktop)

El archivo `funil-vetta-v2.pbix` publicado aún trae el modelo anterior; la columna nueva ya está en el CSV y en el script generador. Para actualizar el dashboard:

1. Abre el `.pbix`, ve a **Transformar datos** y verifica que la consulta `fato_oportunidades` apunta al CSV actualizado; la columna `data_fechamento` entra como fecha (fórmula de Power Query arriba). **Cerrar y aplicar**.
2. Si `dim_data` solo cubre 2025, edita su fórmula a `CALENDAR(DATE(2025,1,1), DATE(2026,12,31))` manteniendo las columnas `Ano`, `Mes`, `MesNome` y `Trimestre`.
3. En la vista **Modelo**, arrastra `dim_data[Date]` hasta `fato_oportunidades[data_fechamento]`. Power BI crea la relación como **inactiva** (línea punteada), porque ya existe la activa con `data_criacao` — así debe ser, no la actives.
4. Crea la medida `Receita Fechada (data de ganho)` pegando el DAX de arriba.
5. En el gráfico "Ingreso cerrado por mes", cambia el valor de `Receita Fechada` a `Receita Fechada (data de ganho)`. Verifica: el total sigue en R$ 11,8 mi y el pico mensual pasa a ser diciembre.
6. Guarda y, si quieres, sube el `.pbix` actualizado a GitHub reemplazando el actual.

## Archivos

- [`funil-vetta-v2.pbix`](funil-vetta-v2.pbix) — dashboard completo (abrir en Power BI Desktop, gratuito).
- [`dados/`](dados/) — los tres CSV del modelo.
- [`gerar_dados.py`](gerar_dados.py) — script que genera el dataset sintético.
- [`logo-vetta-cambio.png`](logo-vetta-cambio.png) — identidad visual de la empresa ficticia.

## Cómo reproducir

1. Ejecuta `python gerar_dados.py` para regenerar los CSV.
2. Abre el `.pbix` en Power BI Desktop — o importa los CSV desde cero y recrea modelo, medidas y visuales siguiendo este README.

---

**Rodolfo Curvo** — Analista de Datos Junior · Ciberseguridad Junior · [rodolfocurvo.dev.br](https://rodolfocurvo.dev.br)
