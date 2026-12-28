"""Gera dataset sintético de funil comercial B2B (câmbio) para o projeto Power BI.
Cenário de estudo: nenhum dado real de empresa ou pessoa."""
import csv, random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
OUT = Path(__file__).parent / "dados"

vendedores = [
    (1, "Ana Ribeiro", "Sudeste"), (2, "Bruno Costa", "Sudeste"),
    (3, "Carla Mendes", "Sul"), (4, "Diego Santos", "Centro-Oeste"),
    (5, "Elisa Prado", "Nordeste"), (6, "Felipe Rocha", "Sudeste"),
]
segmentos = [
    (1, "Importação"), (2, "Exportação"), (3, "E-commerce"),
    (4, "Indústria"), (5, "Agro"), (6, "Serviços"),
]
origens = ["Prospecção ativa", "Indicação", "Inbound", "Evento", "Parceria"]
# probabilidade de avançar a cada etapa (funil realista)
etapas = ["Prospecção", "Reunião", "Proposta", "Negociação", "Fechado", "Perdido"]

rows = []
oid = 1
start = date(2025, 1, 1)
for month in range(12):
    # sazonalidade: cresce ao longo do ano, pico no 2º semestre
    n = int(120 + month * 9 + random.uniform(-15, 15))
    for _ in range(n):
        d = start + timedelta(days=month * 30 + random.randint(0, 27))
        if d.year != 2025:
            d = date(2025, 12, random.randint(1, 28))
        vid, vnome, regiao = random.choice(vendedores)
        sid, seg = random.choice(segmentos)
        origem = random.choices(origens, weights=[45, 15, 20, 10, 10])[0]
        # funil: cada etapa filtra
        etapa = "Prospecção"
        if random.random() < 0.55: etapa = "Reunião"
        if etapa == "Reunião" and random.random() < 0.62: etapa = "Proposta"
        if etapa == "Proposta" and random.random() < 0.58: etapa = "Negociação"
        fechado = etapa == "Negociação" and random.random() < 0.52
        if fechado: etapa = "Fechado"
        elif etapa in ("Proposta", "Negociação") and random.random() < 0.75: etapa = "Perdido"
        valor = round(random.lognormvariate(10.6, 0.75), 2)  # ~R$ 40k mediana
        ciclo = random.randint(7, 75) if etapa in ("Fechado", "Perdido") else ""
        # data de fechamento: só para oportunidades encerradas (ganho ou perda);
        # abertas ficam sem data. Permite ler receita pela data de ganho,
        # não pela coorte de entrada (relacionamento inativo + USERELATIONSHIP).
        fechamento = (d + timedelta(days=ciclo)).isoformat() if ciclo != "" else ""
        rows.append([oid, d.isoformat(), vid, sid, origem, etapa, valor, ciclo, fechamento])
        oid += 1

with open(OUT / "fato_oportunidades.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_oportunidade", "data_criacao", "id_vendedor", "id_segmento",
                "origem", "etapa", "valor_estimado", "ciclo_dias", "data_fechamento"])
    w.writerows(rows)
with open(OUT / "dim_vendedores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id_vendedor", "vendedor", "regiao"]); w.writerows(vendedores)
with open(OUT / "dim_segmentos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id_segmento", "segmento"]); w.writerows(segmentos)

from collections import Counter
print(len(rows), "oportunidades")
print(Counter(r[5] for r in rows))
fechados = [r for r in rows if r[5] == "Fechado"]
print("fechados:", len(fechados), "receita estimada: R$", f"{sum(r[6] for r in fechados):,.2f}")
