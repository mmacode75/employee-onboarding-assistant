import json
from context import _cargar, seleccionar_contexto, buscar_empleado
from config import MAX_DOCS, MAX_FAQ
import math
import random
from itertools import product

PESOS_INICIALES = {'KEYWORD_MATCH_WEIGHT': 0.55, 'MATCH_DEPARTAMENTO': 0.1, 'MATCH_EXACT_DAY': 0.05, 'MATCH_TAG_DAY': 0.25, 'MATCH_DAY_RANGE': 0.05}
PESOS_FIJOS = {"KEYWORD_MATCH_WEIGHT"}   # solo importan las proporciones: fijamos uno
LIMITES = (0.0, 5.0)

#Pesos finales:   {'KEYWORD_MATCH_WEIGHT': 0.5, 'MATCH_DEPARTAMENTO': 0.3, 'MATCH_EXACT_DAY': 0.1, 'MATCH_TAG_DAY': 0.05, 'MATCH_DAY_RANGE': 0.1}

train = _cargar("trainset_docs.json")
training_set = [d for d in train if d.get("split", "") == "train"]
validation_set = [d for d in train if d.get("split", "") == "val"]


def dcg(ranking: list[str], gold: dict[str, int], k: int) -> float:
    return sum(gold.get(d, 0) / math.log2(i + 2) for i, d in enumerate(ranking[:k]))


def ndcg(ranking, gold, k):
    ideal = sorted(gold.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg(ranking, gold, k) / idcg if idcg else 0.0


def fitness(pesos, dataset, alpha=0.6) -> float:
    total = 0.0
    for q in dataset:
        empleado = buscar_empleado(q.get("empleado_id"))
        docs_rank, faqs_rank = seleccionar_contexto(q.get("pregunta"), empleado, q.get("dia"), pesos)
        ranking_docs = [d["id"] for d in docs_rank]
        ranking_faqs = [d["id"] for d in faqs_rank]
        total += alpha * ndcg(ranking_docs, q["docs"], MAX_DOCS) \
               + (1 - alpha) * ndcg(ranking_faqs, q["faqs"], MAX_FAQ)
    return total / len(dataset)


def evaluar_detalle(pesos, dataset, alpha=0.6) -> None:
    """Imprime el nDCG de docs y FAQs por pregunta."""
    for q in dataset:
        empleado = buscar_empleado(q.get("empleado_id"))
        docs_rank, faqs_rank = seleccionar_contexto(q.get("pregunta"), empleado, q.get("dia"), pesos)
        ranking_docs = [d["id"] for d in docs_rank]
        ranking_faqs = [d["id"] for d in faqs_rank]
        nd, nf = ndcg(docs_rank, q["docs"], MAX_DOCS), ndcg(faqs_rank, q["faqs"], MAX_FAQ)
        print(f"  {q['id']} [{q.get('foco', '-'):<12}] docs={nd:.3f} faqs={nf:.3f} "
              f"total={alpha * nd + (1 - alpha) * nf:.3f}")

def normalizar(p: dict) -> dict:
    s = sum(p.values())
    return {k: v / s for k, v in p.items()}


def rejilla(n_pesos: int, paso: int = 10):
    """Todas las combinaciones de enteros múltiplos de `paso` que suman 100."""
    for c in product(range(0, 101, paso), repeat=n_pesos - 1):
        s = sum(c)
        if s <= 100:
            yield (*c, 100 - s)

CLAVES = list(PESOS_INICIALES.keys())


def fuerza_bruta(dataset, paso=5, alpha=0.6, tol=1e-9, cada=50):
    total = sum(1 for _ in rejilla(len(CLAVES), paso))
    print(f"[BF] {total} combinaciones (paso={paso}%)")

    mejor, f_mejor, empates = None, -1.0, 0
    for i, comb in enumerate(rejilla(len(CLAVES), paso), 1):
        pesos = {k: v / 100 for k, v in zip(CLAVES, comb)}
        f = fitness(pesos, dataset, alpha)

        if f > f_mejor + tol:
            mejor, f_mejor, empates = pesos, f, 1
            print(f"[BF] {i}/{total} NUEVO MEJOR fitness={f:.4f} "
                  f"pesos={ {k: round(v, 2) for k, v in pesos.items()} }")
        else:
            if abs(f - f_mejor) <= tol:
                empates += 1
            if i % cada == 0:
                print(f"[BF] {i}/{total} fitness={f:.4f} mejor={f_mejor:.4f}")

    print(f"[BF] combinaciones empatadas con el mejor: {empates}")
    return mejor, f_mejor

def simulated_annealing(dataset, pesos_ini, iters=1000, t0=0.9, t1=0.001,
                        step=0.03, alpha=0.05, seed=0):
    rng = random.Random(seed)
    libres = [k for k in pesos_ini if k not in PESOS_FIJOS]

    actual = dict(pesos_ini)
    f_actual = fitness(actual, dataset, alpha)
    mejor, f_mejor = dict(actual), f_actual
    print(f"[SA] inicio  fitness={f_actual:.4f}  pesos={actual}")

    for i in range(1, iters + 1):
        t = t0 * (t1 / t0) ** (i / iters)               # enfriamiento geométrico
        cand = dict(actual)
        k = rng.choice(libres)                           # mueve un peso por iteración
        cand[k] = min(LIMITES[1], max(LIMITES[0], cand[k] + rng.gauss(0, step)))

        f_cand = fitness(cand, dataset, alpha)
        delta = f_cand - f_actual
        acepta = delta >= 0 or rng.random() < math.exp(delta / t)
        if acepta:
            actual, f_actual = cand, f_cand
        if f_actual > f_mejor:
            mejor, f_mejor = dict(actual), f_actual

        print(f"[SA] it={i:03d} T={t:.4f} mueve={k:<20} cand={f_cand:.4f} "
              f"{'ACEPTA' if acepta else 'rechaza'} actual={f_actual:.4f} mejor={f_mejor:.4f} dictM={mejor}")

    return mejor, f_mejor


if __name__ == "__main__":
    print(f"train={len(training_set)} preguntas | val={len(validation_set)} preguntas")

    f_tr_ini = fitness(PESOS_INICIALES, training_set)
    f_val_ini = fitness(PESOS_INICIALES, validation_set)

    mejores, f_tr_fin = simulated_annealing(training_set, pesos_ini=PESOS_INICIALES)
    f_val_fin = fitness(mejores, validation_set)

    print("\n========== RESULTADO ==========")
    print("Pesos iniciales:", PESOS_INICIALES)
    print("Pesos finales:  ", {k: round(v, 3) for k, v in mejores.items()})
    print(f"Train:      {f_tr_ini:.4f} -> {f_tr_fin:.4f}")
    print(f"Validación: {f_val_ini:.4f} -> {f_val_fin:.4f}")

    #print("\nValidación por pregunta (pesos iniciales):")
    #evaluar_detalle(PESOS_INICIALES, validation_set)
    #print("\nValidación por pregunta (pesos finales):")
    #evaluar_detalle(mejores, validation_set)