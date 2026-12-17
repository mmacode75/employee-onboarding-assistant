"""Carga y selección de contexto (dueño: A).

STUB del día 1: la carga de datos ya funciona; la selección devuelve los primeros
documentos sin filtrar. Mantened la firma de seleccionar_contexto.
"""

import json
import re
import unicodedata

from config import DATA_DIR, MAX_DOCS, MAX_FAQ, PUNTUACIONES_CONTEXTO, STOP_WORDS


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


def filtrar_por_dias(dia: int, faqs, docs, pesos=PUNTUACIONES_CONTEXTO) -> tuple[list[tuple[dict, float]], list[tuple[dict, float]]]:
    alias = {
        "primeras dos semanas" : [1, 14],
        "3-5 días" : [3, 5],
        "primer_dia" : [1, 1],
        "primera semana" : [1, 7],
        "dos semanas" : [1, 14]
    }

    patron_base = re.compile(rf"día {dia}\b", flags=re.IGNORECASE)

    selected_faqs=[]
    selected_docs=[]
    for faq in faqs:
        puntuacion=0.0
        tags=faq.get("tags",[])
        pregunta_y_respuesta=faq.get("pregunta","")+" "+faq.get("respuesta_corta","")
        for k, v in alias.items():
            if dia in range(v[0], v[1]+1):
                patron = re.compile(k, flags=re.IGNORECASE)
                for tag in tags:
                    if re.search(patron, tag):
                        puntuacion+=pesos["MATCH_TAG_DAY"]
                if re.search(patron, pregunta_y_respuesta):
                    puntuacion+=pesos["MATCH_DAY_RANGE"]
        for tag in tags:
            if re.search(patron_base, tag):
                puntuacion+=pesos["MATCH_EXACT_DAY"]
        if re.search(patron_base, pregunta_y_respuesta):
            puntuacion+=pesos["MATCH_EXACT_DAY"]
        if puntuacion > 0:
            selected_faqs.append((faq, puntuacion))

    for doc in docs:
        puntuacion=0.0
        tags=doc.get("tags",[])
        titulo_y_cuerpo=doc.get("titulo","")+" "+doc.get("cuerpo","")
        for k, v in alias.items():
            if dia in range(v[0], v[1]+1):
                patron = re.compile(k, flags=re.IGNORECASE)
                for tag in tags:
                    if re.search(patron, tag):
                        puntuacion+=pesos["MATCH_TAG_DAY"]
                if re.search(patron, titulo_y_cuerpo):
                    puntuacion+=pesos["MATCH_DAY_RANGE"]
        for tag in tags:
            if re.search(patron_base, tag):
                puntuacion+=pesos["MATCH_EXACT_DAY"]
        if re.search(patron_base, titulo_y_cuerpo):
            puntuacion+=pesos["MATCH_EXACT_DAY"]
        if puntuacion > 0:
            selected_docs.append((doc, puntuacion))

    return selected_faqs, selected_docs


def clean(parte: str) -> str:
    sin_acentos = []
    for c in unicodedata.normalize("NFD", parte):
        if unicodedata.category(c) == "Mn":                 
            if c == "\u0303" and sin_acentos and sin_acentos[-1] in "nN":
                sin_acentos.append(c)                     
            continue
        sin_acentos.append(c)
    texto = unicodedata.normalize("NFC", "".join(sin_acentos))  
    texto = re.sub(r"[^\w\s]", " ", texto)                      
    return " ".join(texto.split())                              

def filtrar_por_keywords(consulta: str, faqs, docs, pesos=PUNTUACIONES_CONTEXTO) -> tuple[list[tuple[dict, float]], list[tuple[dict, float]]]:
    selected_faqs=[]
    selected_docs=[]
    palabrasC = set([p for p in clean(consulta).lower().split(" ") if p and p not in STOP_WORDS])
    for faq in faqs:
        palabrasFaq = set([p.lower() for p in clean((faq.get("pregunta","")+" "+faq.get("respuesta_corta",""))).lower().split() if p and p not in STOP_WORDS])
        puntuacion=len(palabrasC & palabrasFaq)*0.5
        tags=faq.get("tags",[])
        for tag in tags:
            if re.search(re.compile(re.escape(tag), flags=re.IGNORECASE), consulta):
                puntuacion+=1.0
        puntuacion=puntuacion*pesos["KEYWORD_MATCH_WEIGHT"]
        if puntuacion > 0:
            selected_faqs.append((faq, puntuacion))

    for doc in docs:
        palabrasDoc = set([p for p in clean((doc.get("titulo","")+" "+doc.get("cuerpo",""))).lower().split() if p and p not in STOP_WORDS])
        puntuacion=len(palabrasC & palabrasDoc)*0.5
        tags=doc.get("tags",[])
        for tag in tags:
            if re.search(re.compile(re.escape(tag), flags=re.IGNORECASE), consulta):
                puntuacion+=1.0
        puntuacion=puntuacion*pesos["KEYWORD_MATCH_WEIGHT"]
        if puntuacion > 0:
            selected_docs.append((doc, puntuacion))

    return selected_faqs, selected_docs


def filtrar_por_departamento(empleado: dict, faqs, docs, pesos=PUNTUACIONES_CONTEXTO) -> tuple[list[tuple[dict, float]], list[tuple[dict, float]]]:
    departamento=empleado.get("departamento","")
    if not departamento:
        return [], []
    patron = re.compile(re.escape(departamento), flags=re.IGNORECASE)

    selected_faqs=[]
    selected_docs=[]
    for faq in faqs:
        tags=faq.get("tags",[])
        puntuacion=0.0
        for doc in docs:
            if doc.get("departamento","")==departamento and doc.get("id","")==faq.get("doc_id",""):
                puntuacion+=pesos["MATCH_DEPARTAMENTO"]
        for tag in tags:
            if re.search(patron, tag):
                puntuacion+=pesos["MATCH_DEPARTAMENTO"]
                break
        if puntuacion > 0.0:
            selected_faqs.append((faq,puntuacion))

    for doc in docs:
        tags=doc.get("tags",[])
        puntuacion=0.0
        if doc.get("departamento","")==departamento:
            puntuacion+=pesos["MATCH_DEPARTAMENTO"]
        for tag in tags:
            if re.search(patron, tag):
                puntuacion+=pesos["MATCH_DEPARTAMENTO"]
                break
        if puntuacion > 0.0:
            selected_docs.append((doc, puntuacion))
    return selected_faqs, selected_docs

def _agrupar_por_id(listas: list[list[tuple[dict, float]]]) -> list[tuple[dict, float]]:
    agrupados={}
    for lista in listas:
        for item, puntuacion in lista:
            id_item=item["id"]
            if id_item in agrupados:
                agrupados[id_item][1]+=puntuacion
            else:
                agrupados[id_item]=[item, puntuacion]
    return [(v[0], v[1]) for v in agrupados.values()]

def seleccionar_contexto(consulta: str, empleado: dict, dia: int, pesos=PUNTUACIONES_CONTEXTO) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día.

    TODO (A, D2): filtrar por departamento del empleado, keywords de la consulta
    y día de onboarding; máximo MAX_DOCS docs y MAX_FAQ FAQ.
    """
    
    faqs = cargar_faq()
    docs = cargar_docs()

    faqs_dias, docs_dias = filtrar_por_dias(dia, faqs, docs, pesos)
    faqs_keywords, docs_keywords = filtrar_por_keywords(consulta, faqs, docs, pesos)
    faqs_departamento, docs_departamento = filtrar_por_departamento(empleado, faqs, docs, pesos)

    faqs_agrupadas = _agrupar_por_id([faqs_dias, faqs_keywords, faqs_departamento])
    docs_agrupados = _agrupar_por_id([docs_dias, docs_keywords, docs_departamento])

    faqs_agrupadas.sort(key=lambda x: x[1], reverse=True)
    docs_agrupados.sort(key=lambda x: x[1], reverse=True)

    top_faqs = [faq for faq, puntuacion in faqs_agrupadas[:MAX_FAQ]]
    top_docs = [doc for doc, puntuacion in docs_agrupados[:MAX_DOCS]]

    return top_docs, top_faqs
