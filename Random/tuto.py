from abc import ABC, abstractmethod


class Entrada(ABC):
    def __init__(self, pelicula: str, precio_base: float):
        self._pelicula = pelicula
        self.precio_base = precio_base

    @property
    def precio_base(self) -> float:
        return self._precio_base

    @precio_base.setter
    def precio_base(self, valor: float):
        if valor <= 0:
            raise ValueError("El precio base debe ser mayor que 0.")
        self._precio_base = float(valor)

    @abstractmethod
    def calcular_precio_final(self) -> float:
        pass

    @abstractmethod
    def obtener_detalle(self) -> str:
        pass

    def __str__(self) -> str:
        return f"{self._pelicula} Base: ${self._precio_base:,.0f}".replace(",", ".")


class EntradaNormal(Entrada):
    def __init__(self, pelicula: str, precio_base: float, es_3d: bool):
        super().__init__(pelicula, precio_base)
        self.es_3d = es_3d

    def calcular_precio_final(self) -> float:
        if self.es_3d:
            return self._precio_base + 1500
        return self._precio_base

    def obtener_detalle(self) -> str:
        formato = "Normal 3D" if self.es_3d else "Normal 2D"
        precio = self.calcular_precio_final()
        precio_fmt = f"${precio:,.0f}".replace(",", ".")
        return f"{self._pelicula} ({formato}) {precio_fmt}"


class EntradaVIP(Entrada):
    def __init__(self, pelicula: str, precio_base: float, incluye_combo: bool):
        super().__init__(pelicula, precio_base)
        self.incluye_combo = incluye_combo

    def calcular_precio_final(self) -> float:
        total = self._precio_base + 3000
        if self.incluye_combo:
            total += 4000
        return total

    def obtener_detalle(self) -> str:
        combo = "VIP con Combo" if self.incluye_combo else "VIP sin Combo"
        precio = self.calcular_precio_final()
        precio_fmt = f"${precio:,.0f}".replace(",", ".")
        return f"{self._pelicula} ({combo}) {precio_fmt}"


class Espectador:
    def __init__(self, nombre: str, es_estudiante: bool):
        self.nombre = nombre
        self.es_estudiante = es_estudiante

    def obtener_descuento(self) -> float:
        return 0.20 if self.es_estudiante else 0.0


class ItemCompra:
    def __init__(self, entrada: Entrada, cantidad: int):
        self.entrada = entrada
        self.cantidad = cantidad

    @property
    def cantidad(self) -> int:
        return self._cantidad

    @cantidad.setter
    def cantidad(self, valor: int):
        if not isinstance(valor, int) or isinstance(valor, bool) or valor < 1:
            raise ValueError("La cantidad debe ser un entero mayor o igual a 1.")
        self._cantidad = valor

    def calcular_subtotal(self) -> float:
        return self._cantidad * self.entrada.calcular_precio_final()


class BoletaCine:
    def __init__(self, num_boleta: int, espectador: Espectador):
        self.num_boleta = num_boleta
        self.espectador = espectador
        self._items: list[ItemCompra] = []

    def agregar_item(self, entrada: Entrada, cantidad: int):
        self._items.append(ItemCompra(entrada, cantidad))

    def calcular_subtotal(self) -> float:
        return sum(item.calcular_subtotal() for item in self._items)

    def calcular_descuento(self) -> float:
        return self.calcular_subtotal() * self.espectador.obtener_descuento()

    def calcular_total(self) -> float:
        return self.calcular_subtotal() - self.calcular_descuento()

    @staticmethod
    def _fmt(monto: float) -> str:
        return f"${monto:,.0f}".replace(",", ".")

    def emitir_boleta(self) -> str:
        est_txt = "Sí" if self.espectador.es_estudiante else "No"
        pct = int(round(self.espectador.obtener_descuento() * 100))
        lineas = [
            "========",
            f"BOLETA CINE N° {self.num_boleta}",
            "========",
            f"Cliente: {self.espectador.nombre} (Estudiante: {est_txt})",
        ]
        for item in self._items:
            lineas.append(f"{item.cantidad} x {item.entrada.obtener_detalle()}")
            lineas.append(f"Subtotal: {self._fmt(item.calcular_subtotal())}")

        subtotal = self.calcular_subtotal()
        descuento = self.calcular_descuento()
        total = self.calcular_total()

        lineas.append(f"Subtotal: {self._fmt(subtotal)}")
        if descuento > 0:
            lineas.append(f"Descuento ({pct}%): -{self._fmt(descuento)}")
        lineas.append(f"TOTAL A PAGAR: {self._fmt(total)}")
        return "\n".join(lineas)


class Boleteria:
    def __init__(self, nombre_cine: str):
        self.nombre_cine = nombre_cine
        self._boletas: list[BoletaCine] = []

    def registrar_boleta(self, boleta: BoletaCine):
        self._boletas.append(boleta)

    def generar_resumen(self) -> dict:
        recaudacion = sum(b.calcular_total() for b in self._boletas)
        mayor = max(self._boletas, key=lambda b: b.calcular_total(), default=None)
        return {
            "cantidad_boletas": len(self._boletas),
            "recaudacion_total": recaudacion,
            "mayor_boleta": mayor,
        }