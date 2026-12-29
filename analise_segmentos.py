"""Conversão por vendedor x segmento e receita por oportunidade.

Reproduz as tabelas da seção "Conversão dentro do segmento" dos READMEs
a partir dos CSVs sintéticos em dados/, sem alterar nenhum dado.

Uso: python analise_segmentos.py
"""
import csv
import collections
from pathlib import Path

BASE = Path(__file__).parent / "dados"


def load(name):
    with open(BASE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


vendedores = {r["id_vendedor"]: r["vendedor"] for r in load("dim_vendedores.csv")}
segmentos = {r["id_segmento"]: r["segmento"] for r in load("dim_segmentos.csv")}
rows = load("fato_oportunidades.csv")


def aggregate(key):
    out = collections.defaultdict(lambda: [0, 0, 0.0])  # opp, fechadas, receita
    for r in rows:
        cell = out[key(r)]
        cell[0] += 1
        if r["etapa"] == "Fechado":
            cell[1] += 1
            cell[2] += float(r["valor_estimado"])
    return out


def show(title, data):
    print(f"\n{title}")
    print(f"{'':<16}{'Opp':>6}{'Fech':>6}{'Conv%':>8}{'Receita':>14}{'Rec/Opp':>10}")
    for name, (opp, fech, rec) in sorted(data.items(), key=lambda x: -x[1][2]):
        print(f"{name:<16}{opp:>6}{fech:>6}{100 * fech / opp:>7.1f}%"
              f"{rec:>14,.0f}{rec / opp:>10,.0f}")


show("POR VENDEDOR", aggregate(lambda r: vendedores[r["id_vendedor"]]))
show("POR SEGMENTO", aggregate(lambda r: segmentos[r["id_segmento"]]))

matrix = aggregate(lambda r: (vendedores[r["id_vendedor"]],
                              segmentos[r["id_segmento"]]))
seg_names = list(segmentos.values())
print("\nMATRIZ VENDEDOR x SEGMENTO — conversão % (oportunidades)")
print(f"{'':<16}" + "".join(f"{s:>16}" for s in seg_names))
for seller in sorted(vendedores.values()):
    cells = []
    for seg in seg_names:
        opp, fech, _ = matrix[(seller, seg)]
        cells.append(f"{100 * fech / opp:.1f}% ({opp})")
    print(f"{seller:<16}" + "".join(f"{c:>16}" for c in cells))
