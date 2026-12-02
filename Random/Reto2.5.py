from abc import ABC, abstractmethod


# =====================================================================
# Módulo A: Abstracción y Encapsulamiento (Equipo)
# =====================================================================
class Equipo(ABC):
    def __init__(self, codigo: str, tarifa_base: float):
        self._codigo = codigo
        self.tarifa_base = tarifa_base  # Pasa por el setter para validar

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @tarifa_base.setter
    def tarifa_base(self, valor: float):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool) or valor <= 0:
            raise ValueError("La tarifa base debe ser un número mayor que 0.")
        self._tarifa_base = float(valor)

    @abstractmethod
    def calcular_tarifa_hora(self) -> float:
        pass

    @abstractmethod
    def obtener_resumen(self) -> str:
        pass

    def __str__(self) -> str:
        return f"[{self._codigo}] Tarifa base: ${self._tarifa_base:,.0f}/h"


# =====================================================================
# Módulo B: Especialización y Herencia (BicicletaElectrica y Herramienta)
# =====================================================================
class BicicletaElectrica(Equipo):
    def __init__(
        self,
        codigo: str,
        tarifa_base: float,
        autonomia_km: int,
        incluye_casco: bool,
    ):
        super().__init__(codigo, tarifa_base)
        if isinstance(autonomia_km, bool) or not isinstance(autonomia_km, int) or autonomia_km < 0:
            raise ValueError("La autonomía debe ser un número entero mayor o igual a 0.")
        if not isinstance(incluye_casco, bool):
            raise ValueError("'incluye_casco' debe ser un valor booleano (True/False).")

        self.autonomia_km = autonomia_km
        self.incluye_casco = incluye_casco

    def calcular_tarifa_hora(self) -> float:
        tarifa = self.tarifa_base
        if self.autonomia_km > 40:
            tarifa *= 1.20  # +20% sobre tarifa_base
        if self.incluye_casco:
            tarifa += 1500.0  # +$1.500 fijos
        return round(tarifa, 2)

    def obtener_resumen(self) -> str:
        casco_txt = "Incluye casco" if self.incluye_casco else "Sin casco"
        tarifa_final = self.calcular_tarifa_hora()
        return (
            f"Bicicleta Eléctrica ({self.codigo}) | Autonomía: {self.autonomia_km} km | "
            f"{casco_txt} | Tarifa/h: ${tarifa_final:,.0f}"
        )


class Herramienta(Equipo):
    CATEGORIAS_VALIDAS = ("Liviana", "Pesada")

    def __init__(
        self,
        codigo: str,
        tarifa_base: float,
        categoria_uso: str,
        requiere_fianza: bool,
    ):
        super().__init__(codigo, tarifa_base)
        if categoria_uso not in self.CATEGORIAS_VALIDAS:
            raise ValueError(
                f"Categoría inválida. Opciones permitidas: {self.CATEGORIAS_VALIDAS}"
            )
        if not isinstance(requiere_fianza, bool):
            raise ValueError("'requiere_fianza' debe ser un valor booleano (True/False).")

        self.categoria_uso = categoria_uso
        self.requiere_fianza = requiere_fianza

    def calcular_tarifa_hora(self) -> float:
        tarifa = self.tarifa_base * 1.10  # +10% mantenimiento base
        if self.categoria_uso == "Pesada":
            tarifa += self.tarifa_base * 0.15  # +15% adicional sobre tarifa_base
        return round(tarifa, 2)

    def obtener_resumen(self) -> str:
        fianza_txt = "Requiere fianza" if self.requiere_fianza else "Sin fianza"
        tarifa_final = self.calcular_tarifa_hora()
        return (
            f"Herramienta ({self.codigo}) | Uso: {self.categoria_uso} | "
            f"{fianza_txt} | Tarifa/h: ${tarifa_final:,.0f}"
        )


# =====================================================================
# Módulo C: Composición y Delegación (Socio, LineaArriendo y OrdenArriendo)
# =====================================================================
class Socio:
    DESCUENTOS = {
        "Basico": 0.0,
        "Plus": 0.12,
        "Premium": 0.25,
    }

    def __init__(self, nombre: str, rut: str, plan: str):
        if plan not in self.DESCUENTOS:
            raise ValueError(f"Plan inválido. Opciones: {list(self.DESCUENTOS.keys())}")
        self.nombre = nombre
        self.rut = rut
        self.plan = plan

    def obtener_descuento(self) -> float:
        return self.DESCUENTOS[self.plan]


class LineaArriendo:
    def __init__(self, equipo: Equipo, horas: int):
        if not isinstance(equipo, Equipo):
            raise ValueError("El objeto debe ser una instancia de Equipo.")
        self.equipo = equipo
        self.horas = horas  # Valida mediante setter

    @property
    def horas(self) -> int:
        return self._horas

    @horas.setter
    def horas(self, valor: int):
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
            raise ValueError("Las horas deben ser un número entero mayor o igual a 1.")
        self._horas = valor

    def calcular_importe(self) -> float:
        return round(self.horas * self.equipo.calcular_tarifa_hora(), 2)


class OrdenArriendo:
    def __init__(self, id_orden: int, socio: Socio):
        if not isinstance(socio, Socio):
            raise ValueError("Se requiere una instancia válida de Socio.")
        self.id_orden = id_orden
        self.socio = socio
        self._lineas: list[LineaArriendo] = []

    def agregar_linea(self, equipo: Equipo, horas: int):
        linea = LineaArriendo(equipo, horas)
        self._lineas.append(linea)

    def calcular_bruto(self) -> float:
        return round(sum(linea.calcular_importe() for linea in self._lineas), 2)

    def calcular_descuento(self) -> float:
        return round(self.calcular_bruto() * self.socio.obtener_descuento(), 2)

    def calcular_neto(self) -> float:
        return round(self.calcular_bruto() - self.calcular_descuento(), 2)

    def generar_comprobante(self) -> str:
        porcentaje_txt = int(self.socio.obtener_descuento() * 100)
        lineas_texto = [
            "=" * 64,
            f"TALLER & RUEDAS - COMPROBANTE DE ARRIENDO N° {self.id_orden}",
            f"Socio : {self.socio.nombre} ({self.socio.rut})",
            f"Plan  : {self.socio.plan} ({porcentaje_txt}% de descuento)",
            "-" * 64,
            "DETALLE DE EQUIPOS:",
        ]
        for linea in self._lineas:
            lineas_texto.append(
                f"  * {linea.horas}h -> {linea.equipo.obtener_resumen()} "
                f"| Importe: ${linea.calcular_importe():,.0f}"
            )
        lineas_texto.extend([
            "-" * 64,
            f"Total Bruto    : ${self.calcular_bruto():,.0f}",
            f"Descuento Plan : -${self.calcular_descuento():,.0f}",
            f"Total Neto     : ${self.calcular_neto():,.0f}",
            "=" * 64,
        ])
        return "\n".join(lineas_texto)


# =====================================================================
# Módulo D: Gestión de Turno (CajaTurno)
# =====================================================================
class CajaTurno:
    def __init__(self, id_caja: str, encargado: str):
        self.id_caja = id_caja
        self.encargado = encargado
        self._ordenes: list[OrdenArriendo] = []

    def registrar_orden(self, orden: OrdenArriendo):
        if not isinstance(orden, OrdenArriendo):
            raise ValueError("Solo se pueden registrar instancias de OrdenArriendo.")
        self._ordenes.append(orden)

    def resumen_turno(self) -> dict:
        total_ordenes = len(self._ordenes)
        if total_ordenes == 0:
            return {
                "id_caja": self.id_caja,
                "encargado": self.encargado,
                "total_ordenes": 0,
                "monto_bruto_acumulado": 0.0,
                "total_descuentos": 0.0,
                "monto_neto_recaudado": 0.0,
                "promedio_por_orden": 0.0,
                "orden_mayor_valor_neto": None,
            }

        bruto_total = round(sum(o.calcular_bruto() for o in self._ordenes), 2)
        descuento_total = round(sum(o.calcular_descuento() for o in self._ordenes), 2)
        neto_total = round(sum(o.calcular_neto() for o in self._ordenes), 2)
        promedio = round(neto_total / total_ordenes, 2)
        orden_max = max(self._ordenes, key=lambda o: o.calcular_neto())

        return {
            "id_caja": self.id_caja,
            "encargado": self.encargado,
            "total_ordenes": total_ordenes,
            "monto_bruto_acumulado": bruto_total,
            "total_descuentos": descuento_total,
            "monto_neto_recaudado": neto_total,
            "promedio_por_orden": promedio,
            "orden_mayor_valor_neto": {
                "id_orden": orden_max.id_orden,
                "socio": orden_max.socio.nombre,
                "neto": orden_max.calcular_neto(),
            },
        }


# =====================================================================
# Flujo de Ejemplo y Pruebas de Validación
# =====================================================================
if __name__ == "__main__":
    print("--- PRUEBAS DE VALIDACIÓN ---")
    try:
        equipo_abstracto = Equipo("EQ-00", 2000)
    except TypeError as e:
        print(f"[OK] No se puede instanciar Equipo directamente: {e}")

    try:
        bici_invalida = BicicletaElectrica("B-01", 0, 30, True)
    except ValueError as e:
        print(f"[OK] Tarifa inválida bloqueada: {e}")

    # Equipos válidos
    bici_urbana = BicicletaElectrica("B-10", 3000, autonomia_km=55, incluye_casco=True)
    # 3000 * 1.20 = 3600; + 1500 casco = 5100/h

    taladro_industrial = Herramienta("H-22", 2500, categoria_uso="Pesada", requiere_fianza=True)
    # 2500 * 1.10 = 2750; + (2500 * 0.15 = 375) = 3125/h

    lija_manual = Herramienta("H-05", 1200, categoria_uso="Liviana", requiere_fianza=False)
    # 1200 * 1.10 = 1320/h

    # Socios
    socio_premium = Socio("Sofía Paredes", "18.732.419-2", "Premium")
    socio_basico = Socio("Pedro Lagos", "21.045.882-7", "Basico")

    # Orden 1
    orden_1 = OrdenArriendo(501, socio_premium)
    orden_1.agregar_linea(bici_urbana, 2)        # 2 * 5100 = 10200
    orden_1.agregar_linea(taladro_industrial, 1)  # 1 * 3125 = 3125
    # Bruto = 13325 | Desc 25% = 3331.25 | Neto = 9993.75

    try:
        orden_1.agregar_linea(lija_manual, 0)
    except ValueError as e:
        print(f"[OK] Horas inválidas bloqueadas: {e}\n")

    # Orden 2
    orden_2 = OrdenArriendo(502, socio_basico)
    orden_2.agregar_linea(lija_manual, 3)  # 3 * 1320 = 3960
    # Bruto = 3960 | Desc 0% = 0.0 | Neto = 3960.0

    # Turno de caja
    caja = CajaTurno("TURNO-AM", "Valentina Díaz")
    caja.registrar_orden(orden_1)
    caja.registrar_orden(orden_2)

    print(orden_1.generar_comprobante())
    print()
    print(orden_2.generar_comprobante())

    print("\n--- RESUMEN DEL TURNO ---")
    for clave, valor in caja.resumen_turno().items():
        print(f"{clave}: {valor}")