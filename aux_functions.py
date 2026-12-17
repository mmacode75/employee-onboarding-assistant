import state as st   # tu state.py
from context import buscar_empleado

def unpack_datos(resp: dict, clave: str = "respuesta") -> dict:
    """Saca el dict que contiene `clave` de lo que devuelva respuesta_ok (ajústalo a tu formato)."""
    if clave in resp:
        return resp
    for v in resp.values():
        if isinstance(v, dict) and clave in v:
            return v
    return {}


def mostrar(resp: dict) -> None:
    datos = unpack_datos(resp)
    if not datos:
        print("Error:", resp)
        return
    print(f"\nAsistente: {datos['respuesta']}")
    print(f"  (docs: {', '.join(datos.get('docs_usados', [])) or '-'})")


def elegir_empleado() -> dict | None:
    id_emp = input("ID de empleado (emp_01..emp_05) [emp_01]: ").strip() or "emp_01"
    empleado = buscar_empleado(id_emp)
    if not empleado:
        print(f"No existe el empleado {id_emp}")
    return empleado