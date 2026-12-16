from kivy.lang import Builder
from kivy.properties import BooleanProperty, ListProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen


# =========================================================
# MODELO DE DOMINIO DE INSTITUCIONES (Red Hospitalaria Chiloé)
# =========================================================
class Ubicacion:
    def __init__(self, region: str, ciudad: str, comuna: str, calle: str):
        self.region = region
        self.ciudad = ciudad
        self.comuna = comuna
        self.calle = calle

    def direccion_completa(self) -> str:
        return f"{self.calle}, {self.ciudad} ({self.comuna}), Región de {self.region}"


class Horarios:
    def __init__(self, fechas: str, horas_especificas: str):
        self.fechas = fechas
        self.horas_especificas = horas_especificas


class Pabellon:
    def __init__(
        self,
        horarios: float,
        disponibilidad: str,
        piso: str,
        detalle_horarios: Horarios,
    ):
        self.horarios = horarios
        self.disponibilidad = disponibilidad
        self.piso = piso
        self.detalle_horarios = detalle_horarios

    def horas_formateadas(self) -> str:
        if self.horarios <= 0:
            return "No aplica"
        return f"{self.horarios:g} hrs/día"


class Practicas:
    def __init__(self, practicante: str, horas_practica: float):
        self.practicante = practicante
        self.horas_practica = horas_practica

    def horas_formateadas(self) -> str:
        return f"{self.horas_practica:g} horas"


class Finanzas:
    def __init__(self, presupuesto_anual: float):
        self.presupuesto_anual = presupuesto_anual

    def presupuesto_formateado(self) -> str:
        return f"${self.presupuesto_anual:,.0f} CLP".replace(",", ".")


class Personal:
    def __init__(self, limpieza: str, personal_medico: str, administrativo: str):
        self.limpieza = limpieza
        self.personal_medico = personal_medico
        self.administrativo = administrativo


class Institucion:
    def __init__(
        self,
        nombre: str,
        tipo_institucion: str,
        prevision: str,
        rut: str,
        pabellon: bool,
        finanzas: str,
        bono: str,
        servicio_ambulatorio: str,
        servicio_farmaceutico: str,
        sala_espera: str,
        practica: str,
        bano: str,
        ubicacion: Ubicacion,
        info_pabellon: Pabellon,
        info_practicas: Practicas,
        info_finanzas: Finanzas,
        personal: Personal,
    ):
        self.nombre = nombre
        self.tipo_institucion = tipo_institucion
        self.prevision = prevision
        self.rut = rut
        self.pabellon = pabellon
        self.finanzas = finanzas
        self.bono = bono
        self.servicio_ambulatorio = servicio_ambulatorio
        self.servicio_farmaceutico = servicio_farmaceutico
        self.sala_espera = sala_espera
        self.practica = practica
        self.bano = bano
        self.ubicacion = ubicacion
        self.info_pabellon = info_pabellon
        self.info_practicas = info_practicas
        self.info_finanzas = info_finanzas
        self.personal = personal


def crear_hospitales_predeterminados() -> list[Institucion]:
    hospital_castro = Institucion(
        nombre="Hospital Dr. Augusto Riffart de Castro",
        tipo_institucion="Hospital Público de Alta Complejidad",
        prevision="FONASA / ISAPRE / Particular",
        rut="61.608.203-K",
        pabellon=True,
        finanzas="Presupuesto Servicio de Salud Chiloé",
        bono="Bono Electrónico I-Med / Copago Cero",
        servicio_ambulatorio="Consultorio Adosado de Especialidades (CAE)",
        servicio_farmaceutico="Farmacia Ambulatoria y Hospitalaria",
        sala_espera="Sala de Espera Urgencias y Policlínico",
        practica="Centro Formador Asistencial Docente",
        bano="Baños públicos accesibles en todos los pisos",
        ubicacion=Ubicacion("Los Lagos", "Castro", "Castro", "Freire 852"),
        info_pabellon=Pabellon(
            horarios=12.0,
            disponibilidad="Disponible",
            piso="Piso 3 - Área Quirúrgica",
            detalle_horarios=Horarios(
                "Lunes a Domingo", "08:00 - 20:00 (Urgencias 24/7)"
            ),
        ),
        info_practicas=Practicas(
            "Estudiantes de Enfermería y Medicina (Convenio Regional)", 360.0
        ),
        info_finanzas=Finanzas(45800000000.0),
        personal=Personal(
            limpieza="Equipo de Aseo Clínico (Turnos A, B y C)",
            personal_medico="Médicos Generales, Especialistas, Enfermeros y TENS",
            administrativo="SOME, Recaudación, Dirección y TI",
        ),
    )

    hospital_ancud = Institucion(
        nombre="Hospital San Carlos de Ancud",
        tipo_institucion="Hospital Público de Mediana Complejidad",
        prevision="FONASA / ISAPRE / Particular",
        rut="61.608.204-8",
        pabellon=True,
        finanzas="Presupuesto Servicio de Salud Chiloé",
        bono="Copago Cero FONASA / Bono Papel y Electrónico",
        servicio_ambulatorio="Policlínico de Especialidades y Rehabilitación",
        servicio_farmaceutico="Farmacia Central y Despacho Crónicos",
        sala_espera="Sala de Espera General y Pediatría",
        practica="Convenio TENS y Enfermería",
        bano="Baños públicos en primer y segundo nivel",
        ubicacion=Ubicacion("Los Lagos", "Ancud", "Ancud", "Almirante Latorre 451"),
        info_pabellon=Pabellon(
            horarios=10.0,
            disponibilidad="En Cirugía",
            piso="Piso 2 - Pabellones Centrales",
            detalle_horarios=Horarios(
                "Lunes a Sábado", "08:30 - 18:30 (Turno Llamado)"
            ),
        ),
        info_practicas=Practicas("Practicantes de TENS y Kinesiología", 240.0),
        info_finanzas=Finanzas(28500000000.0),
        personal=Personal(
            limpieza="Equipo de Sanitización Hospitalaria (2 Turnos)",
            personal_medico="Médicos Generales, Cirujanos, Matronas y Enfermeros",
            administrativo="Admisión, OIRS y Gestión Clínica",
        ),
    )

    hospital_quellon = Institucion(
        nombre="Hospital de Quellón",
        tipo_institucion="Hospital Público de Mediana Complejidad",
        prevision="FONASA / Particular",
        rut="61.608.205-6",
        pabellon=True,
        finanzas="Presupuesto Servicio de Salud Chiloé",
        bono="Copago Cero FONASA / Convenio Urgencia",
        servicio_ambulatorio="Atención Primaria Adosada y Especialidades Básicas",
        servicio_farmaceutico="Farmacia de Atención Abierta y Cerrada",
        sala_espera="Sala de Espera Urgencias 24h",
        practica="Prácticas Técnicas en Salud",
        bano="Baños accesibles en hall central",
        ubicacion=Ubicacion("Los Lagos", "Quellón", "Quellón", "Dr. Ahues 305"),
        info_pabellon=Pabellon(
            horarios=8.0,
            disponibilidad="En Mantención",
            piso="Piso 1 - Ala Quirúrgica",
            detalle_horarios=Horarios("Lunes a Viernes", "09:00 - 17:00"),
        ),
        info_practicas=Practicas("Estudiantes Técnicos en Enfermería", 180.0),
        info_finanzas=Finanzas(19400000000.0),
        personal=Personal(
            limpieza="Personal de Aseo y Residuos Clínicos",
            personal_medico="Médicos EDF, Enfermeros, Matronas y TENS",
            administrativo="SOME, Estadística y Finanzas",
        ),
    )

    hospital_achao = Institucion(
        nombre="Hospital Comunitario de Achao",
        tipo_institucion="Hospital Público de Baja Complejidad",
        prevision="FONASA / Particular",
        rut="61.608.206-4",
        pabellon=False,
        finanzas="Presupuesto Servicio de Salud Chiloé",
        bono="Copago Cero FONASA",
        servicio_ambulatorio="Atención Primaria, Urgencia 24h y Hospitalización Básica",
        servicio_farmaceutico="Farmacia de Atención Abierta y Cerrada",
        sala_espera="Sala de Espera Urgencias y Policlínico",
        practica="Internados Rurales y Prácticas TENS",
        bano="Baños públicos accesibles en primer nivel",
        ubicacion=Ubicacion("Los Lagos", "Achao", "Quinchao", "Amunátegui 098"),
        info_pabellon=Pabellon(
            horarios=0.0,
            disponibilidad="No aplica (Derivación a Castro)",
            piso="Sin área quirúrgica",
            detalle_horarios=Horarios("No aplica", "Solo procedimientos menores"),
        ),
        info_practicas=Practicas("Estudiantes de Medicina EDF y TENS", 160.0),
        info_finanzas=Finanzas(9800000000.0),
        personal=Personal(
            limpieza="Equipo de Aseo Clínico y General",
            personal_medico="Médicos EDF, Enfermeros, Matronas, Odontólogos y TENS",
            administrativo="SOME, OIRS y Administración",
        ),
    )

    return [hospital_castro, hospital_ancud, hospital_quellon, hospital_achao]


def color_estado_pabellon(disponibilidad: str) -> list[float] | None:
    if disponibilidad == "Disponible":
        return [0.16, 0.68, 0.36, 1]
    if disponibilidad in ("En Cirugía", "En Mantención"):
        return [0.90, 0.50, 0.12, 1]
    return None


# =========================================================
# INTERFAZ KV DE INSTITUCIÓN
# =========================================================
KV_INSTITUCION = """
<TarjetaDatoInstitucion>:
    orientation: 'vertical'
    size_hint_y: None
    height: self.minimum_height
    padding: 14
    spacing: 6
    canvas.before:
        Color:
            rgba: app.color_tarjeta_alt
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [10]
        Color:
            rgba: app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 10)
            width: 1.0

    Label:
        text: root.titulo
        size_hint_y: None
        height: self.texture_size[1]
        font_size: '12sp'
        bold: True
        color: (0.45, 0.74, 1, 1) if app.modo_oscuro else (0.10, 0.42, 0.74, 1)
        halign: 'left'
        valign: 'top'
        text_size: (self.width, None)

    Label:
        text: root.valor
        size_hint_y: None
        height: self.texture_size[1] + 2
        font_size: '14sp'
        bold: root.usar_color_personalizado
        color: root.color_valor_custom if root.usar_color_personalizado else app.color_texto
        halign: 'left'
        valign: 'top'
        text_size: (self.width, None)

<SeccionInstitucion>:
    orientation: 'vertical'
    size_hint_y: None
    height: self.minimum_height
    padding: 16 if app.es_movil else 20
    spacing: 12
    canvas.before:
        Color:
            rgba: app.color_tarjeta
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [14]
        Color:
            rgba: app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 14)
            width: 1.1

    Label:
        text: root.titulo_seccion
        size_hint_y: None
        height: 28
        font_size: '17sp'
        bold: True
        color: (0.55, 0.80, 1, 1) if app.modo_oscuro else (0.08, 0.28, 0.56, 1)
        halign: 'left'
        valign: 'middle'
        text_size: self.size

    Widget:
        size_hint_y: None
        height: 1
        canvas.before:
            Color:
                rgba: app.color_borde
            Rectangle:
                pos: self.pos
                size: self.size

    GridLayout:
        id: grid_tarjetas
        cols: 1 if app.es_movil else 3
        size_hint_y: None
        height: self.minimum_height
        spacing: 12

<InstitucionScreen>:
    BoxLayout:
        orientation: 'vertical'

        # BARRA SUPERIOR DE RED HOSPITALARIA Y SELECTOR
        BoxLayout:
            orientation: 'vertical' if app.es_movil else 'horizontal'
            size_hint_y: None
            height: self.minimum_height if app.es_movil else 68
            padding: [14, 10] if app.es_movil else [20, 12]
            spacing: 10
            canvas.before:
                Color:
                    rgba: app.color_tarjeta
                Rectangle:
                    pos: self.pos
                    size: self.size
                Color:
                    rgba: app.color_borde
                Line:
                    points: [self.x, self.y, self.right, self.y]
                    width: 1.0

            Label:
                text: "Red Hospitalaria de Chiloé"
                size_hint_y: None
                height: 30 if app.es_movil else 44
                font_size: '18sp'
                bold: True
                color: (0.55, 0.80, 1, 1) if app.modo_oscuro else (0.08, 0.28, 0.56, 1)
                halign: 'left'
                valign: 'middle'
                text_size: self.size

            Spinner:
                id: spn_hospital
                text: "Seleccionar Institución"
                size_hint_x: 1 if app.es_movil else None
                width: 390
                size_hint_y: None
                height: 42
                font_size: '14sp'
                background_normal: ''
                background_color: app.color_input
                color: app.color_texto
                on_text: root.seleccionar_hospital_por_nombre(self.text)
                canvas.after:
                    Color:
                        rgba: app.color_borde
                    Line:
                        rectangle: (self.x, self.y, self.width, self.height)
                        width: 1.1

        # CONTENIDO DESPLAZABLE DE LA FICHA DEL HOSPITAL
        ScrollView:
            do_scroll_x: False
            bar_width: 9
            scroll_type: ['bars', 'content']

            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: [12, 12, 12, 24] if app.es_movil else [20, 16, 20, 28]
                spacing: 16

                # ENCABEZADO AZUL DEL HOSPITAL
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    padding: 18 if app.es_movil else 24
                    spacing: 10
                    canvas.before:
                        Color:
                            rgba: (0.08, 0.24, 0.48, 1) if app.modo_oscuro else (0.07, 0.28, 0.58, 1)
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [14]

                    BoxLayout:
                        orientation: 'vertical' if app.es_movil else 'horizontal'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 10

                        Label:
                            text: root.nombre_hospital
                            size_hint_y: None
                            height: self.texture_size[1] + 4
                            font_size: '20sp' if app.es_movil else '23sp'
                            bold: True
                            color: 1, 1, 1, 1
                            halign: 'left'
                            valign: 'middle'
                            text_size: (self.width, None)

                        Label:
                            text: root.texto_badge_pabellon
                            size_hint: (None, None)
                            size: (195, 30)
                            font_size: '12sp'
                            bold: True
                            color: root.color_badge_pab_texto
                            halign: 'center'
                            valign: 'middle'
                            text_size: self.size
                            canvas.before:
                                Color:
                                    rgba: root.color_badge_pab_fondo
                                RoundedRectangle:
                                    pos: self.pos
                                    size: self.size
                                    radius: [15]

                    Label:
                        text: root.subtitulo_hospital
                        size_hint_y: None
                        height: self.texture_size[1] + 2
                        font_size: '14sp'
                        color: 0.78, 0.89, 1, 1
                        halign: 'left'
                        valign: 'top'
                        text_size: (self.width, None)

                    Label:
                        text: root.direccion_hospital
                        size_hint_y: None
                        height: self.texture_size[1] + 2
                        font_size: '13sp'
                        color: 1, 1, 1, 0.95
                        halign: 'left'
                        valign: 'top'
                        text_size: (self.width, None)

                # CONTENEDOR DONDE SE INSERTAN LAS 4 SECCIONES
                BoxLayout:
                    id: contenedor_secciones
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 16
"""

Builder.load_string(KV_INSTITUCION)


class TarjetaDatoInstitucion(BoxLayout):
    titulo = StringProperty("")
    valor = StringProperty("")
    usar_color_personalizado = BooleanProperty(False)
    color_valor_custom = ListProperty([0.14, 0.20, 0.28, 1])


class SeccionInstitucion(BoxLayout):
    titulo_seccion = StringProperty("")

    def agregar_tarjetas(self, tarjetas: list[tuple[str, str, list[float] | None]]) -> None:
        grid = self.ids.grid_tarjetas
        grid.clear_widgets()
        for titulo, valor, color_custom in tarjetas:
            tarjeta = TarjetaDatoInstitucion(
                titulo=titulo,
                valor=valor,
                usar_color_personalizado=color_custom is not None,
                color_valor_custom=color_custom or [0.14, 0.20, 0.28, 1],
            )
            grid.add_widget(tarjeta)


class InstitucionScreen(Screen):
    nombre_hospital = StringProperty("")
    subtitulo_hospital = StringProperty("")
    direccion_hospital = StringProperty("")
    texto_badge_pabellon = StringProperty("")
    color_badge_pab_fondo = ListProperty([0.88, 0.96, 0.90, 1])
    color_badge_pab_texto = ListProperty([0.10, 0.45, 0.20, 1])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.hospitales: list[Institucion] = crear_hospitales_predeterminados()
        self._hospitales_por_nombre: dict[str, Institucion] = {
            h.nombre: h for h in self.hospitales
        }

    def inicializar(self) -> None:
        spinner = self.ids.spn_hospital
        spinner.values = [h.nombre for h in self.hospitales]
        if self.hospitales:
            spinner.text = self.hospitales[0].nombre
            self.mostrar_hospital(self.hospitales[0])

    def seleccionar_hospital_por_nombre(self, nombre: str) -> None:
        hospital = self._hospitales_por_nombre.get(nombre)
        if hospital:
            self.mostrar_hospital(hospital)

    def mostrar_hospital(self, hospital: Institucion) -> None:
        pab = hospital.info_pabellon
        hor = pab.detalle_horarios
        per = hospital.personal
        prac = hospital.info_practicas
        fin = hospital.info_finanzas

        self.nombre_hospital = hospital.nombre
        self.subtitulo_hospital = f"{hospital.tipo_institucion}  •  RUT: {hospital.rut}"
        self.direccion_hospital = f"Ubicación: {hospital.ubicacion.direccion_completa()}"

        if hospital.pabellon:
            self.texto_badge_pabellon = "Pabellón Operativo"
            self.color_badge_pab_fondo = [0.88, 0.96, 0.90, 1]
            self.color_badge_pab_texto = [0.10, 0.46, 0.20, 1]
        else:
            self.texto_badge_pabellon = "Sin Pabellón Quirúrgico"
            self.color_badge_pab_fondo = [0.88, 0.90, 0.93, 1]
            self.color_badge_pab_texto = [0.25, 0.28, 0.34, 1]

        contenedor = self.ids.contenedor_secciones
        contenedor.clear_widgets()

        secciones_datos = [
            (
                "Servicios e Infraestructura",
                [
                    ("Previsión", hospital.prevision, None),
                    ("Bono", hospital.bono, None),
                    ("Servicio Ambulatorio", hospital.servicio_ambulatorio, None),
                    ("Servicio Farmacéutico", hospital.servicio_farmaceutico, None),
                    ("Sala de Espera", hospital.sala_espera, None),
                    ("Práctica Clínica", hospital.practica, None),
                    ("Baños", hospital.bano, None),
                    ("Financiamiento", hospital.finanzas, None),
                ],
            ),
            (
                "Ubicación",
                [
                    ("Región", hospital.ubicacion.region, None),
                    ("Ciudad", hospital.ubicacion.ciudad, None),
                    ("Comuna", hospital.ubicacion.comuna, None),
                    ("Calle", hospital.ubicacion.calle, None),
                ],
            ),
            (
                "Pabellón y Horarios",
                [
                    (
                        "Disponibilidad",
                        pab.disponibilidad,
                        color_estado_pabellon(pab.disponibilidad),
                    ),
                    ("Piso / Área", pab.piso, None),
                    ("Horas Operativas", pab.horas_formateadas(), None),
                    ("Días de Atención", hor.fechas, None),
                    ("Horario Específico", hor.horas_especificas, None),
                ],
            ),
            (
                "Personal, Prácticas y Finanzas",
                [
                    ("Personal Médico", per.personal_medico, None),
                    ("Administrativo", per.administrativo, None),
                    ("Limpieza", per.limpieza, None),
                    ("Practicantes", prac.practicante, None),
                    ("Horas de Práctica", prac.horas_formateadas(), None),
                    ("Presupuesto Anual", fin.presupuesto_formateado(), None),
                ],
            ),
        ]

        for titulo_sec, lista_tarjetas in secciones_datos:
            sec = SeccionInstitucion(titulo_seccion=titulo_sec)
            sec.agregar_tarjetas(lista_tarjetas)
            contenedor.add_widget(sec)