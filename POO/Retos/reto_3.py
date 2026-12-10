TARIFA_POR_HORA = 1500
UMBRAL_ESTADIA_CORTA = 2
UMBRAL_ESTADIA_MEDIA = 5        
PORCENTAJE_DESCUENTO_LARGA = 0.15
PALABRA_SALIDA = "FIN"

CAT_CORTA = "Estadía Corta"
CAT_MEDIA = "Estadía Media"
CAT_LARGA = "Estadía Larga"


class Estadia:
    """Representa la estadía de un vehículo en el estacionamiento."""

    def __init__(self, patente: str, horas: float):
        self.patente = patente.upper().strip()
        self.horas = horas
        self.categoria = self.clasificar()
        self.monto = self.calcular_monto()

    def clasificar(self) -> str:
        """Clasifica la estadía en 3 categorías sin solapamientos."""
        if self.horas <= UMBRAL_ESTADIA_CORTA:
            return CAT_CORTA
        elif self.horas <= UMBRAL_ESTADIA_MEDIA:
            return CAT_MEDIA
        else:
            return CAT_LARGA

    def calcular_monto(self) -> float:
        """Calcula el monto total aplicando el 15% de descuento si es estadía larga."""
        subtotal = self.horas * TARIFA_POR_HORA
        if self.categoria == CAT_LARGA:
            descuento = subtotal * PORCENTAJE_DESCUENTO_LARGA
            return subtotal - descuento
        return subtotal


def solicitar_horas() -> float:
    """Solicita y valida las horas de estadía manejando errores y valores <= 0."""
    while True:
        entrada = input("Ingrese la cantidad de horas de estadía: ").strip()
        try:
            horas = float(entrada)
            if horas <= 0:
                print("⚠️ Error: Las horas deben ser un número mayor a 0. Intente nuevamente.")
            else:
                return horas
        except ValueError:
            print("⚠️ Error: Debe ingresar un valor numérico válido (ej. 2 o 3.5).")


def registrar_estadias() -> list[Estadia]:
    """Controla el ciclo while de ingreso continuo hasta escribir 'FIN'."""
    lista_estadias = []
    print("=== SISTEMA DE CONTROL DE ESTACIONAMIENTO ===")
    print(f"(Escriba '{PALABRA_SALIDA}' en la patente para finalizar y ver el reporte)\n")

    while True:
        patente = input("Ingrese la patente del vehículo: ").strip()

        if patente.upper() == PALABRA_SALIDA:
            break

        if not patente:
            print("⚠️ Error: La patente no puede estar vacía.\n")
            continue

        horas = solicitar_horas()
        nueva_estadia = Estadia(patente, horas)
        lista_estadias.append(nueva_estadia)

        print(
            f"✅ Registrado: {nueva_estadia.patente} | {nueva_estadia.categoria} | "
            f"Monto: ${nueva_estadia.monto:,.0f}\n"
        )

    return lista_estadias


def generar_reporte(estadias: list[Estadia]) -> None:
    """Recorre los objetos con 'for' y calcula métricas por categoría y generales."""
    print("\n" + "=" * 55)
    print("             REPORTE FINAL DE ESTADÍAS")
    print("=" * 55)

    if not estadias:
        print("No se registraron vehículos durante la jornada.")
        print("=" * 55)
        return

    conteos = {CAT_CORTA: 0, CAT_MEDIA: 0, CAT_LARGA: 0}
    montos_cat = {CAT_CORTA: 0.0, CAT_MEDIA: 0.0, CAT_LARGA: 0.0}

    total_recaudado = 0.0
    monto_max = estadias[0].monto
    monto_min = estadias[0].monto
    patente_max = estadias[0].patente
    patente_min = estadias[0].patente

    for item in estadias:
        conteos[item.categoria] += 1
        montos_cat[item.categoria] += item.monto

        total_recaudado += item.monto

        if item.monto > monto_max:
            monto_max = item.monto
            patente_max = item.patente
        if item.monto < monto_min:
            monto_min = item.monto
            patente_min = item.patente

    cantidad_total = len(estadias)
    promedio = total_recaudado / cantidad_total

    print("\n--- RESUMEN POR CATEGORÍA ---")
    for categoria in [CAT_CORTA, CAT_MEDIA, CAT_LARGA]:
        print(
            f"{categoria:<16}: {conteos[categoria]:>3} vehículo(s) | "
            f"Subtotal: ${montos_cat[categoria]:>10,.0f}"
        )

    print("\n--- ESTADÍSTICA GENERAL ---")
    print(f"Total vehículos : {cantidad_total}")
    print(f"Total recaudado : ${total_recaudado:,.0f}")
    print(f"Promedio cobro  : ${promedio:,.0f}")
    print(f"Cobro máximo    : ${monto_max:,.0f} (Patente: {patente_max})")
    print(f"Cobro mínimo    : ${monto_min:,.0f} (Patente: {patente_min})")
    print("=" * 55)


if __name__ == "__main__":
    registro_vehiculos = registrar_estadias()
    generar_reporte(registro_vehiculos)