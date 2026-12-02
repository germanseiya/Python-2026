from abc import ABC, abstractmethod


# =====================================================================
# Módulo A: Abstracción y Encapsulamiento (Producto)
# =====================================================================
class Producto(ABC):
    def __init__(self, nombre: str, precio_base: float):
        self._nombre = nombre
        self.precio_base = precio_base  # Invoca al setter para validar

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def precio_base(self) -> float:
        return self._precio_base

    @precio_base.setter
    def precio_base(self, valor: float):
        if not isinstance(valor, (int, float)) or valor <= 0:
            raise ValueError("El precio base debe ser un número mayor a cero.")
        self._precio_base = float(valor)

    @abstractmethod
    def calcular_precio_final(self) -> float:
        pass

    @abstractmethod
    def obtener_detalle(self) -> str:
        pass

    def __str__(self) -> str:
        return f"{self._nombre} (Base: ${self._precio_base:,.0f})"


# =====================================================================
# Módulo B: Especialización y Herencia (Bebida y Alimento)
# =====================================================================
class Bebida(Producto):
    TAMANOS_VALIDOS = ("Pequeño", "Mediano", "Grande")
    LECHES_VALIDAS = ("Entera", "Descremada", "Vegetal")

    def __init__(self, nombre: str, precio_base: float, tamano: str, tipo_leche: str):
        super().__init__(nombre, precio_base)
        if tamano not in self.TAMANOS_VALIDOS:
            raise ValueError(f"Tamaño inválido. Opciones: {self.TAMANOS_VALIDOS}")
        if tipo_leche not in self.LECHES_VALIDAS:
            raise ValueError(f"Tipo de leche inválido. Opciones: {self.LECHES_VALIDAS}")
        self.tamano = tamano
        self.tipo_leche = tipo_leche

    def calcular_precio_final(self) -> float:
        precio = self.precio_base
        if self.tamano == "Mediano":
            precio *= 1.15
        elif self.tamano == "Grande":
            precio *= 1.30

        if self.tipo_leche == "Vegetal":
            precio += 500.0

        return round(precio, 2)

    def obtener_detalle(self) -> str:
        precio_final = self.calcular_precio_final()
        return (
            f"{self.nombre} | Tamaño: {self.tamano} | "
            f"Leche: {self.tipo_leche} | Unitario: ${precio_final:,.0f}"
        )


class Alimento(Producto):
    def __init__(self, nombre: str, precio_base: float, calentar: bool, es_vegano: bool):
        super().__init__(nombre, precio_base)
        if not isinstance(calentar, bool) or not isinstance(es_vegano, bool):
            raise ValueError("Los atributos 'calentar' y 'es_vegano' deben ser booleanos.")
        self.calentar = calentar
        self.es_vegano = es_vegano

    def calcular_precio_final(self) -> float:
        # Impuesto de elaboración local (+5% sobre precio base)
        precio = self.precio_base * 1.05
        # Recargo por servicio de calentado en horno
        if self.calentar:
            precio += 200.0
        return round(precio, 2)

    def obtener_detalle(self) -> str:
        estado_temp = "Caliente" if self.calentar else "Frío"
        estado_vegano = "Apto para veganos" if self.es_vegano else "No vegano"
        precio_final = self.calcular_precio_final()
        return (
            f"{self.nombre} | {estado_temp} | {estado_vegano} | "
            f"Unitario: ${precio_final:,.0f}"
        )


# =====================================================================
# Módulo C: Composición y Delegación (Cliente, ItemPedido y Pedido)
# =====================================================================
class Cliente:
    DESCUENTOS = {
        "Regular": 0.0,
        "Frecuente": 0.10,
        "VIP": 0.20,
    }

    def __init__(self, nombre: str, rut: str, tipo_cliente: str):
        if tipo_cliente not in self.DESCUENTOS:
            raise ValueError(f"Tipo de cliente inválido. Opciones: {list(self.DESCUENTOS.keys())}")
        self.nombre = nombre
        self.rut = rut
        self.tipo_cliente = tipo_cliente

    def obtener_porcentaje_descuento(self) -> float:
        return self.DESCUENTOS[self.tipo_cliente]


class ItemPedido:
    def __init__(self, producto: Producto, cantidad: int):
        if not isinstance(producto, Producto):
            raise ValueError("El elemento debe ser una instancia válida de Producto.")
        self.producto = producto
        self.cantidad = cantidad  # Invoca al setter

    @property
    def cantidad(self) -> int:
        return self._cantidad

    @cantidad.setter
    def cantidad(self, valor: int):
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
            raise ValueError("La cantidad debe ser un número entero mayor o igual a 1.")
        self._cantidad = valor

    def calcular_subtotal(self) -> float:
        return self.cantidad * self.producto.calcular_precio_final()


class Pedido:
    def __init__(self, id_pedido: int, cliente: Cliente):
        if not isinstance(cliente, Cliente):
            raise ValueError("Se requiere una instancia válida de Cliente.")
        self.id_pedido = id_pedido
        self.cliente = cliente
        self._items: list[ItemPedido] = []

    def agregar_item(self, producto: Producto, cantidad: int):
        nuevo_item = ItemPedido(producto, cantidad)
        self._items.append(nuevo_item)

    def calcular_subtotal(self) -> float:
        return sum(item.calcular_subtotal() for item in self._items)

    def calcular_descuento(self) -> float:
        subtotal = self.calcular_subtotal()
        porcentaje = self.cliente.obtener_porcentaje_descuento()
        return round(subtotal * porcentaje, 2)

    def calcular_total(self) -> float:
        return round(self.calcular_subtotal() - self.calcular_descuento(), 2)

    def emitir_boleta(self) -> str:
        lineas = [
            "=" * 62,
            f"CAFETERÍA CENTRAL - BOLETA N° {self.id_pedido}",
            f"Cliente : {self.cliente.nombre} ({self.cliente.rut})",
            f"Categoría: {self.cliente.tipo_cliente} "
            f"({int(self.cliente.obtener_porcentaje_descuento() * 100)}% dcto.)",
            "-" * 62,
            "DETALLE DE COMPRA:",
        ]
        for item in self._items:
            lineas.append(
                f"  - {item.cantidad}x {item.producto.obtener_detalle()} "
                f"=> Subtotal: ${item.calcular_subtotal():,.0f}"
            )
        lineas.extend([
            "-" * 62,
            f"Subtotal  : ${self.calcular_subtotal():,.0f}",
            f"Descuento : -${self.calcular_descuento():,.0f}",
            f"TOTAL     : ${self.calcular_total():,.0f}",
            "=" * 62,
        ])
        return "\n".join(lineas)


# =====================================================================
# Módulo D: Gestión Global de Turno (CajaRegistradora)
# =====================================================================
class CajaRegistradora:
    def __init__(self, id_caja: str, nombre_cajero: str):
        self.id_caja = id_caja
        self.nombre_cajero = nombre_cajero
        self._pedidos_procesados: list[Pedido] = []

    def registrar_pedido(self, pedido: Pedido):
        if not isinstance(pedido, Pedido):
            raise ValueError("Solo se pueden registrar instancias de Pedido.")
        self._pedidos_procesados.append(pedido)

    def generar_cierre_caja(self) -> dict:
        cantidad = len(self._pedidos_procesados)
        if cantidad == 0:
            return {
                "id_caja": self.id_caja,
                "cajero": self.nombre_cajero,
                "pedidos_atendidos": 0,
                "recaudacion_bruta_total": 0.0,
                "total_descuentos_otorgados": 0.0,
                "recaudacion_neta_total": 0.0,
                "ticket_promedio_venta": 0.0,
                "pedido_mayor_monto": None,
            }

        recaudacion_bruta = sum(p.calcular_subtotal() for p in self._pedidos_procesados)
        total_descuentos = sum(p.calcular_descuento() for p in self._pedidos_procesados)
        recaudacion_neta = sum(p.calcular_total() for p in self._pedidos_procesados)
        ticket_promedio = round(recaudacion_neta / cantidad, 2)
        pedido_max = max(self._pedidos_procesados, key=lambda p: p.calcular_total())

        return {
            "id_caja": self.id_caja,
            "cajero": self.nombre_cajero,
            "pedidos_atendidos": cantidad,
            "recaudacion_bruta_total": recaudacion_bruta,
            "total_descuentos_otorgados": total_descuentos,
            "recaudacion_neta_total": recaudacion_neta,
            "ticket_promedio_venta": ticket_promedio,
            "pedido_mayor_monto": {
                "id_pedido": pedido_max.id_pedido,
                "cliente": pedido_max.cliente.nombre,
                "monto_total": pedido_max.calcular_total(),
            },
        }


# =====================================================================
# Script Principal de Prueba y Validación de Excepciones
# =====================================================================
if __name__ == "__main__":
    print("--- 1. PRUEBA DE ABSTRACCIÓN Y VALIDACIONES ---")
    try:
        p_invalido = Producto("Genérico", 1000)
    except TypeError as e:
        print(f"[OK] Abstracción impedida: {e}")

    try:
        bebida_error = Bebida("Latte", -500, "Mediano", "Entera")
    except ValueError as e:
        print(f"[OK] Validación de precio capturada: {e}")

    # Catálogo de productos
    latte_vainilla = Bebida("Latte Vainilla", 2500, "Grande", "Vegetal")
    espresso = Bebida("Espresso Doble", 2000, "Pequeño", "Entera")
    medialuna = Alimento("Medialuna Mantequilla", 1800, calentar=True, es_vegano=False)
    brownie_vegano = Alimento("Brownie Cacao", 2400, calentar=False, es_vegano=True)

    # Clientes
    cliente_1 = Cliente("Camila Soto", "19.452.110-3", "VIP")
    cliente_2 = Cliente("Matías Vera", "20.118.904-K", "Regular")

    # Pedido 1 (Cliente VIP)
    pedido_1 = Pedido(101, cliente_1)
    pedido_1.agregar_item(latte_vainilla, 2)
    pedido_1.agregar_item(medialuna, 1)

    try:
        pedido_1.agregar_item(espresso, 0)
    except ValueError as e:
        print(f"[OK] Validación de cantidad capturada: {e}\n")

    # Pedido 2 (Cliente Regular)
    pedido_2 = Pedido(102, cliente_2)
    pedido_2.agregar_item(espresso, 1)
    pedido_2.agregar_item(brownie_vegano, 2)

    # Gestión de Caja Registradora
    caja = CajaRegistradora("CAJA-01", "Diego Muñoz")
    caja.registrar_pedido(pedido_1)
    caja.registrar_pedido(pedido_2)

    # Emisión de boletas
    print(pedido_1.emitir_boleta())
    print()
    print(pedido_2.emitir_boleta())

    # Cierre de caja
    print("\n--- CIERRE DE CAJA ---")
    cierre = caja.generar_cierre_caja()
    for clave, valor in cierre.items():
        print(f"{clave}: {valor}")