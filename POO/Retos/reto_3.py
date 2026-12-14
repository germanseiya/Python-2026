TARIFA_POR_HORA = 1200
UMBRAL_ESTADIA_MEDIA = 2
UMBRAL_ESTADIA_LARGA = 5
DESCUENTO_LARGA = 0.15
PALABRA_SALIDA = "FIN"

EST_CORTA = "Estadía Corta"
EST_MEDIA = "Estadía Media"
EST_LARGA = "Estadía Larga"


class Estadia:

    def __init__(self, patente: str, horas: float):
        self.patente = patente.upper().strip()
        self.horas = horas
        self.categoria = self.clasificar()
        self.monto = self.calcular_monto()

    def clasificar(self) -> str:
        if self.horas <= UMBRAL_ESTADIA_MEDIA:
            return EST_CORTA
        elif self.horas <= UMBRAL_ESTADIA_LARGA:
            return EST_MEDIA
        else:
            return EST_LARGA

    def calcular_monto(self) -> float:
        subtotal = self.horas * TARIFA_POR_HORA
        if self.categoria == EST_LARGA:
            descuento = subtotal * DESCUENTO_LARGA
            return subtotal - descuento
        return subtotal


def solicitar_horas() -> float:
    while True:
        entrada = input("Ingrese la cantidad de horas de estadía: ").strip()
        try:
            horas = float(entrada)
            if horas <= 0:
                print("Error: Las horas deben ser un número mayor a 0. Intente nuevamente.")
            else:
                return horas
        except ValueError:
            print("Error: Debe ingresar un valor numérico válido (ej. 2 o 3.5).")


def registrar_estadias() -> list[Estadia]:
    lista_estadias = []
    print("=== SISTEMA DE CONTROL DE ESTACIONAMIENTO ===")
    print(f"(Escriba '{PALABRA_SALIDA}' en la patente para finalizar y ver el reporte)\n")

    while True:
        patente = input("Ingrese la patente del vehículo: ").strip()

        if patente.upper() == PALABRA_SALIDA:
            break

        if not patente:
            print("Error: La patente no puede estar vacía.\n")
            continue

        horas = solicitar_horas()
        nueva_estadia = Estadia(patente, horas)
        lista_estadias.append(nueva_estadia)

        print(
            f"Registrado: {nueva_estadia.patente} | {nueva_estadia.categoria} | "
            f"Monto: ${nueva_estadia.monto:,.0f}\n"
        )

    return lista_estadias


def generar_reporte(estadias: list[Estadia]) -> None:

    print("\n" + "=" * 55)
    print("             REPORTE FINAL DE ESTADÍAS")
    print("=" * 55)

    if not estadias:
        print("No se registraron vehículos durante la jornada.")
        print("=" * 55)
        return

    conteos = {EST_CORTA: 0, EST_MEDIA: 0, EST_LARGA: 0}
    montos_cat = {EST_CORTA: 0.0, EST_MEDIA: 0.0, EST_LARGA: 0.0}

    total_recaudado = 0.0
    monto_max = estadias[0].monto
    monto_min = estadias[0].monto

    for item in estadias:
        conteos[item.categoria] += 1
        montos_cat[item.categoria] += item.monto

        total_recaudado += item.monto

        if item.monto > monto_max:
            monto_max = item.monto
        if item.monto < monto_min:
            monto_min = item.monto

    cantidad_total = len(estadias)
    promedio = total_recaudado / cantidad_total

    print("\n--- RESUMEN POR CATEGORÍA ---")
    for categoria in [EST_CORTA, EST_MEDIA, EST_LARGA]:
        print(
            f"{categoria:<16}: {conteos[categoria]:>3} vehículo(s) | "
            f"Subtotal: ${montos_cat[categoria]:>10,.0f}"
        )

    print("\n--- ESTADÍSTICAS GENERALES ---")
    print(f"Vehículos atendidos : {cantidad_total}")
    print(f"Recaudación Total   : ${total_recaudado:,.0f}")
    print(f"Promedio de cobro   : ${promedio:,.0f}")
    print(f"Cobro máximo        : ${monto_max:,.0f}")
    print(f"Cobro mínimo        : ${monto_min:,.0f}")
    print("=" * 55)

if __name__ == "__main__":
    registro_vehiculos = registrar_estadias()
    generar_reporte(registro_vehiculos)