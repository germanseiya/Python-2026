from datetime import datetime

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import ListProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

EQUIPO_FIJO = (
    ("Martín Aguirre", "Primer año"),
    ("Diego De La Barra", "Segundo año"),
    ("Dayana Levicoy", "Segundo año"),
    ("Angel Punoñanco", "Primer año"),
)


# =========================================================
# MODELO DE DOMINIO DE DIAGNÓSTICO
# =========================================================
class MedicamentoPrescrito:
    def __init__(self, farmaco: str, dosis: str, frecuencia: str, duracion: str):
        self.__farmaco = farmaco
        self.__dosis = dosis
        self.__frecuencia = frecuencia
        self.__duracion = duracion

    def obtener_detalle(self) -> str:
        return (
            f"- {self.__farmaco} | Dosis: {self.__dosis} | "
            f"Frecuencia: {self.__frecuencia} | Duración: {self.__duracion}"
        )


class IntegranteEquipo:
    def __init__(self, nombre: str, anio_cursa: str):
        self.__nombre = nombre
        self.__anio_cursa = anio_cursa

    def obtener_detalle(self) -> str:
        return f"- {self.__nombre} — {self.__anio_cursa}"


class Diagnostico:
    def __init__(
        self,
        rut_medico: str,
        nombre_medico: str,
        rut_paciente: str,
        nombre_paciente: str,
        fecha_actual: str,
        box_atencion: str,
        diagnostico_principal: str,
        codigo_cie10: str,
        triaje: str,
        reposo_dias: int,
        sintomas: str,
        observaciones: str,
        indicaciones: str,
    ):
        self.__rut_medico = rut_medico
        self.__nombre_medico = nombre_medico
        self.__rut_paciente = rut_paciente
        self.__nombre_paciente = nombre_paciente
        self.__fecha_actual = fecha_actual
        self.__box_atencion = box_atencion
        self.__diagnostico_principal = diagnostico_principal
        self.__codigo_cie10 = codigo_cie10
        self.__triaje = triaje
        self.__reposo_dias = reposo_dias
        self.__sintomas = sintomas
        self.__observaciones = observaciones
        self.__indicaciones = indicaciones
        self.__medicamentos: list[MedicamentoPrescrito] = []
        self.__integrantes_equipo: list[IntegranteEquipo] = [
            IntegranteEquipo(nombre, anio) for nombre, anio in EQUIPO_FIJO
        ]

    def prescribir_medicamento(self, medicamento: MedicamentoPrescrito) -> None:
        self.__medicamentos.append(medicamento)

    def generar_documento(self) -> str:
        if self.__medicamentos:
            texto_meds = "\n".join(m.obtener_detalle() for m in self.__medicamentos)
        else:
            texto_meds = "- Sin fármacos prescritos"

        texto_equipo = "\n".join(
            i.obtener_detalle() for i in self.__integrantes_equipo
        )

        return (
            f"Médico: {self.__nombre_medico or 'No especificado'} (RUT: {self.__rut_medico or 'No especificado'})\n"
            f"Paciente: {self.__nombre_paciente or 'No especificado'} (RUT: {self.__rut_paciente or 'No especificado'})\n"
            f"Fecha: {self.__fecha_actual}   |   Box: {self.__box_atencion or 'No especificado'}\n"
            f"{'-' * 52}\n"
            f"Diagnóstico Principal: {self.__diagnostico_principal}\n"
            f"Código CIE-10: {self.__codigo_cie10 or 'No especificado'}\n"
            f"Triaje: {self.__triaje}\n"
            f"Reposo indicado: {self.__reposo_dias} día(s)\n\n"
            f"Síntomas:\n{self.__sintomas or 'Ninguno registrado'}\n\n"
            f"Observaciones:\n{self.__observaciones or 'Sin observaciones'}\n\n"
            f"Indicaciones:\n{self.__indicaciones or 'Sin indicaciones adicionales'}\n\n"
            f"Fármacos Prescritos:\n{texto_meds}\n\n"
            f"Integrantes del Equipo:\n{texto_equipo}"
        )


# =========================================================
# INTERFAZ KV DE DIAGNÓSTICO
# =========================================================
KV_DIAGNOSTICO = """
<EtiquetaCampo@Label>:
    size_hint_y: None
    height: max(22, int(app.tamano_letra * 1.5))
    font_size: f'{max(11, int(app.tamano_letra) - 1)}sp'
    bold: True
    color: app.color_texto
    halign: 'left'
    valign: 'middle'
    text_size: self.size

<CampoTexto@TextInput>:
    multiline: False
    size_hint_y: None
    height: max(38, int(app.tamano_letra * 2.55))
    padding: [10, 8, 10, 8]
    font_size: f'{int(app.tamano_letra)}sp'
    background_normal: ''
    background_active: ''
    background_color: app.color_input
    foreground_color: app.color_texto
    hint_text_color: app.color_texto_suave
    cursor_color: 0.16, 0.56, 0.94, 1
    canvas.after:
        Color:
            rgba: (0.16, 0.56, 0.94, 1) if self.focus else app.color_borde
        Line:
            rectangle: (self.x, self.y, self.width, self.height)
            width: 1.3 if self.focus else 1.0

<CampoMultilinea@TextInput>:
    multiline: True
    size_hint_y: None
    height: max(76, int(app.tamano_letra * 5.2))
    padding: [10, 8, 10, 8]
    font_size: f'{int(app.tamano_letra)}sp'
    background_normal: ''
    background_active: ''
    background_color: app.color_input
    foreground_color: app.color_texto
    hint_text_color: app.color_texto_suave
    cursor_color: 0.16, 0.56, 0.94, 1
    canvas.after:
        Color:
            rgba: (0.16, 0.56, 0.94, 1) if self.focus else app.color_borde
        Line:
            rectangle: (self.x, self.y, self.width, self.height)
            width: 1.3 if self.focus else 1.0

<FilaFarmaco>:
    orientation: 'vertical' if app.es_movil else 'horizontal'
    size_hint_y: None
    height: self.minimum_height if app.es_movil else max(76, int(app.tamano_letra * 4.5) + 18)
    padding: [10, 8]
    spacing: 10
    canvas.before:
        Color:
            rgba: app.color_tarjeta_alt
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.0

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Fármaco"
        CampoTexto:
            id: txt_farmaco
            hint_text: "Ej. Paracetamol 500mg"

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Dosis"
        CampoTexto:
            id: txt_dosis
            hint_text: "Ej. 1 comprimido"

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Frecuencia"
        CampoTexto:
            id: txt_frecuencia
            hint_text: "Ej. Cada 8 horas"

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Duración"
        CampoTexto:
            id: txt_duracion
            hint_text: "Ej. 5 días"

    BoxLayout:
        orientation: 'vertical'
        size_hint_x: 1 if app.es_movil else None
        width: 40
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        Label:
            size_hint_y: None
            height: 0 if app.es_movil else max(22, int(app.tamano_letra * 1.5))
        Button:
            text: "Eliminar fármaco" if app.es_movil else "X"
            bold: True
            font_size: '13sp'
            size_hint_y: None
            height: max(38, int(app.tamano_letra * 2.55))
            background_normal: ''
            background_color: 0.86, 0.26, 0.28, 1
            color: 1, 1, 1, 1
            on_release: root.eliminar_esta_fila()

<FilaIntegranteFija>:
    orientation: 'horizontal'
    size_hint_y: None
    height: max(42, int(app.tamano_letra * 2.6))
    padding: [12, 6]
    spacing: 10
    canvas.before:
        Color:
            rgba: app.color_tarjeta_alt
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.0

    Label:
        text: root.nombre
        font_size: f'{max(12, int(app.tamano_letra) - 1)}sp' if app.es_movil else f'{int(app.tamano_letra)}sp'
        bold: True
        color: app.color_texto
        halign: 'left'
        valign: 'middle'
        text_size: self.size

    Label:
        text: root.anio_cursa
        size_hint_x: None
        width: 118 if app.es_movil else 150
        font_size: '12sp' if app.es_movil else '13sp'
        bold: True
        color: app.color_badge_texto
        halign: 'center'
        valign: 'middle'
        text_size: self.size
        canvas.before:
            Color:
                rgba: app.color_badge_fondo
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [6]

<DiagnosticoScreen>:
    ScrollView:
        do_scroll_x: False
        bar_width: 9
        scroll_type: ['bars', 'content']

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: self.minimum_height
            padding: [12, 12, 12, 20] if app.es_movil else [20, 14, 20, 24]
            spacing: 14

            # CABECERA: RUT + NOMBRE (MÉDICO/PACIENTE) + FECHA/BOX
            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: 14 if app.es_movil else 18
                spacing: 12
                canvas.before:
                    Color:
                        rgba: app.color_tarjeta
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [12]
                    Color:
                        rgba: app.color_borde
                    Line:
                        rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
                        width: 1.2

                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(63, int(app.tamano_letra * 4.3))
                    spacing: 10 if app.es_movil else 14

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.85
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "RUT del Médico *"
                        CampoTexto:
                            id: txt_rut_medico
                            hint_text: "Ej. 15.234.567-8"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.45
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Nombre del Médico *"
                        CampoTexto:
                            id: txt_nombre_medico
                            hint_text: "Ej. Dr. Juan Pérez"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.75
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Fecha Actual"
                        CampoTexto:
                            id: txt_fecha
                            text: app.fecha_hoy
                            readonly: True
                            background_color: app.color_tarjeta_alt

                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(63, int(app.tamano_letra * 4.3))
                    spacing: 10 if app.es_movil else 14

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.85
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "RUT del Paciente *"
                        CampoTexto:
                            id: txt_rut_paciente
                            hint_text: "Ej. 19.876.543-2"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.45
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Nombre del Paciente *"
                        CampoTexto:
                            id: txt_nombre_paciente
                            hint_text: "Ej. María González"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.75
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Box de Atención"
                        CampoTexto:
                            id: txt_box
                            hint_text: "Ej. Box 4"

            # CUERPO DEL FORMULARIO DE DIAGNÓSTICO
            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: 14 if app.es_movil else 20
                spacing: 14
                canvas.before:
                    Color:
                        rgba: app.color_tarjeta
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [12]
                    Color:
                        rgba: app.color_borde
                    Line:
                        rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
                        width: 1.2

                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(64, int(app.tamano_letra * 4.4))
                    spacing: 12 if app.es_movil else 18

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Diagnóstico Principal *"
                        CampoTexto:
                            id: txt_diagnostico
                            hint_text: "Ej. Infección respiratoria aguda"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.65
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Código CIE-10"
                        CampoTexto:
                            id: txt_cie10
                            hint_text: "Ej. J06.9"

                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(64, int(app.tamano_letra * 4.4))
                    spacing: 12 if app.es_movil else 18

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Triaje"
                        Spinner:
                            id: spn_triaje
                            text: "Nivel 3 - Urgencia"
                            values:
                                [
                                "Nivel 1 - Resucitación",
                                "Nivel 2 - Emergencia",
                                "Nivel 3 - Urgencia",
                                "Nivel 4 - Menos Urgente",
                                "Nivel 5 - No Urgente",
                                ]
                            size_hint_y: None
                            height: max(38, int(app.tamano_letra * 2.55))
                            font_size: f'{int(app.tamano_letra)}sp'
                            background_normal: ''
                            background_color: app.color_input
                            color: app.color_texto
                            canvas.after:
                                Color:
                                    rgba: app.color_borde
                                Line:
                                    rectangle: (self.x, self.y, self.width, self.height)
                                    width: 1.0

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.65
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Reposo (Días)"
                        CampoTexto:
                            id: txt_reposo
                            text: "0"
                            input_filter: 'int'
                            hint_text: "Cantidad de días"

                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 4
                    EtiquetaCampo:
                        text: "Síntomas"
                    CampoMultilinea:
                        id: txt_sintomas
                        hint_text: "Describe los síntomas presentados por el paciente..."

                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 4
                    EtiquetaCampo:
                        text: "Observaciones"
                    CampoMultilinea:
                        id: txt_observaciones
                        hint_text: "Notas clínicas adicionales, antecedentes o hallazgos..."

                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 4
                    EtiquetaCampo:
                        text: "Indicaciones"
                    CampoMultilinea:
                        id: txt_indicaciones
                        hint_text: "Cuidados generales, dieta, señales de alarma..."

                # FÁRMACOS DINÁMICOS
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    padding: [0, 8, 0, 0]
                    spacing: 10

                    BoxLayout:
                        orientation: 'vertical' if app.es_movil else 'horizontal'
                        size_hint_y: None
                        height: self.minimum_height if app.es_movil else 38
                        spacing: 8

                        Label:
                            text: "Prescripción de Fármacos"
                            size_hint_y: None
                            height: 30 if app.es_movil else 38
                            font_size: f'{int(app.tamano_letra) + 1}sp'
                            bold: True
                            color: app.color_texto
                            halign: 'left'
                            valign: 'middle'
                            text_size: self.size

                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint_x: 1 if app.es_movil else None
                            width: 305
                            size_hint_y: None
                            height: 38
                            spacing: 10

                            Button:
                                text: "+ Añadir fármaco"
                                bold: True
                                font_size: '13sp'
                                background_normal: ''
                                background_color: 0.12, 0.62, 0.42, 1
                                color: 1, 1, 1, 1
                                on_release: root.agregar_farmaco()

                            Button:
                                text: "- Borrar último"
                                bold: True
                                font_size: '13sp'
                                background_normal: ''
                                background_color: 0.84, 0.28, 0.30, 1
                                color: 1, 1, 1, 1
                                on_release: root.borrar_ultimo_farmaco()

                    BoxLayout:
                        id: contenedor_farmacos
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 10

                # ACCIONES Y ESTADO
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else 44
                    spacing: 10
                    padding: [0, 10, 0, 0]

                    Label:
                        text: root.mensaje_estado
                        color: root.color_estado
                        size_hint_y: None
                        height: 26 if (app.es_movil and root.mensaje_estado) else (0 if app.es_movil else 44)
                        font_size: '13sp'
                        bold: True
                        halign: 'left'
                        valign: 'middle'
                        text_size: self.size

                    BoxLayout:
                        orientation: 'horizontal'
                        size_hint_x: 1 if app.es_movil else None
                        width: 312
                        size_hint_y: None
                        height: 44
                        spacing: 12

                        Button:
                            text: "Limpiar"
                            size_hint_x: 0.4 if app.es_movil else None
                            width: 115
                            bold: True
                            background_normal: ''
                            background_color: 0.45, 0.52, 0.60, 1
                            color: 1, 1, 1, 1
                            on_release: root.limpiar_formulario()

                        Button:
                            text: "Guardar Diagnóstico"
                            size_hint_x: 0.6 if app.es_movil else None
                            width: 185
                            bold: True
                            background_normal: ''
                            background_color: 0.10, 0.46, 0.82, 1
                            color: 1, 1, 1, 1
                            on_release: root.guardar_diagnostico()

            # INTEGRANTES FIJOS (SOLO LECTURA)
            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: 14 if app.es_movil else 18
                spacing: 8
                canvas.before:
                    Color:
                        rgba: app.color_tarjeta
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [12]
                    Color:
                        rgba: app.color_borde
                    Line:
                        rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
                        width: 1.2

                Label:
                    text: "Integrantes del Equipo"
                    size_hint_y: None
                    height: 28
                    font_size: f'{int(app.tamano_letra) + 1}sp'
                    bold: True
                    color: app.color_texto
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size

                BoxLayout:
                    id: contenedor_integrantes_fijos
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 6
"""

Builder.load_string(KV_DIAGNOSTICO)


class FilaFarmaco(BoxLayout):
    """Fila reutilizable: Fármaco | Dosis | Frecuencia | Duración."""

    def __init__(self, on_delete_callback=None, **kwargs):
        super().__init__(**kwargs)
        self._on_delete_callback = on_delete_callback

    def eliminar_esta_fila(self) -> None:
        if self._on_delete_callback:
            self._on_delete_callback(self)

    def limpiar(self) -> None:
        self.ids.txt_farmaco.text = ""
        self.ids.txt_dosis.text = ""
        self.ids.txt_frecuencia.text = ""
        self.ids.txt_duracion.text = ""

    def obtener_datos(self) -> dict[str, str]:
        return {
            "farmaco": self.ids.txt_farmaco.text.strip(),
            "dosis": self.ids.txt_dosis.text.strip(),
            "frecuencia": self.ids.txt_frecuencia.text.strip(),
            "duracion": self.ids.txt_duracion.text.strip(),
        }


class FilaIntegranteFija(BoxLayout):
    """Fila permanente de solo lectura para mostrar nombre y año que cursa."""

    nombre = StringProperty("")
    anio_cursa = StringProperty("")


class DiagnosticoScreen(Screen):
    mensaje_estado = StringProperty("")
    color_estado = ListProperty([0.12, 0.55, 0.32, 1])

    def inicializar(self) -> None:
        if not self.ids.contenedor_farmacos.children:
            self.agregar_farmaco()
        self.cargar_integrantes_fijos()
        self.mensaje_estado = ""

    def cargar_integrantes_fijos(self) -> None:
        contenedor = self.ids.contenedor_integrantes_fijos
        contenedor.clear_widgets()
        for nombre, anio in EQUIPO_FIJO:
            contenedor.add_widget(FilaIntegranteFija(nombre=nombre, anio_cursa=anio))

    def agregar_farmaco(self) -> None:
        fila = FilaFarmaco(on_delete_callback=self.eliminar_farmaco)
        self.ids.contenedor_farmacos.add_widget(fila)
        total = len(self.ids.contenedor_farmacos.children)
        self.mostrar_estado(f"Fármacos en formulario: {total}", error=False)

    def eliminar_farmaco(self, fila: FilaFarmaco) -> None:
        contenedor = self.ids.contenedor_farmacos
        if len(contenedor.children) > 1:
            contenedor.remove_widget(fila)
            self.mostrar_estado("Fila de fármaco eliminada.", error=False)
        else:
            fila.limpiar()
            self.mostrar_estado("Se limpió la única fila de fármaco.", error=False)

    def borrar_ultimo_farmaco(self) -> None:
        contenedor = self.ids.contenedor_farmacos
        if len(contenedor.children) > 1:
            contenedor.remove_widget(contenedor.children[0])
            self.mostrar_estado("Último fármaco eliminado.", error=False)
        elif len(contenedor.children) == 1:
            contenedor.children[0].limpiar()
            self.mostrar_estado("Se limpió la única fila de fármaco.", error=False)

    def mostrar_estado(self, texto: str, error: bool = False) -> None:
        self.mensaje_estado = texto
        self.color_estado = [0.92, 0.30, 0.32, 1] if error else [0.16, 0.68, 0.42, 1]

    def limpiar_formulario(self) -> None:
        self.ids.txt_rut_medico.text = ""
        self.ids.txt_nombre_medico.text = ""
        self.ids.txt_rut_paciente.text = ""
        self.ids.txt_nombre_paciente.text = ""
        self.ids.txt_fecha.text = datetime.now().strftime("%d/%m/%Y")
        self.ids.txt_box.text = ""
        self.ids.txt_diagnostico.text = ""
        self.ids.txt_cie10.text = ""
        self.ids.spn_triaje.text = "Nivel 3 - Urgencia"
        self.ids.txt_reposo.text = "0"
        self.ids.txt_sintomas.text = ""
        self.ids.txt_observaciones.text = ""
        self.ids.txt_indicaciones.text = ""

        self.ids.contenedor_farmacos.clear_widgets()
        self.agregar_farmaco()
        self.mostrar_estado("Formulario reiniciado.", error=False)

    def guardar_diagnostico(self) -> None:
        rut_medico = self.ids.txt_rut_medico.text.strip()
        nombre_medico = self.ids.txt_nombre_medico.text.strip()
        rut_paciente = self.ids.txt_rut_paciente.text.strip()
        nombre_paciente = self.ids.txt_nombre_paciente.text.strip()
        diagnostico_principal = self.ids.txt_diagnostico.text.strip()

        if not rut_medico:
            self.mostrar_estado("Error: ingresa el RUT del Médico.", error=True)
            return
        if not nombre_medico:
            self.mostrar_estado("Error: ingresa el Nombre del Médico.", error=True)
            return
        if not rut_paciente:
            self.mostrar_estado("Error: ingresa el RUT del Paciente.", error=True)
            return
        if not nombre_paciente:
            self.mostrar_estado("Error: ingresa el Nombre del Paciente.", error=True)
            return
        if not diagnostico_principal:
            self.mostrar_estado("Error: ingresa el Diagnóstico Principal.", error=True)
            return

        texto_reposo = self.ids.txt_reposo.text.strip()
        reposo_dias = int(texto_reposo) if texto_reposo.isdigit() else 0

        registro = Diagnostico(
            rut_medico=rut_medico,
            nombre_medico=nombre_medico,
            rut_paciente=rut_paciente,
            nombre_paciente=nombre_paciente,
            fecha_actual=self.ids.txt_fecha.text.strip(),
            box_atencion=self.ids.txt_box.text.strip(),
            diagnostico_principal=diagnostico_principal,
            codigo_cie10=self.ids.txt_cie10.text.strip(),
            triaje=self.ids.spn_triaje.text,
            reposo_dias=reposo_dias,
            sintomas=self.ids.txt_sintomas.text.strip(),
            observaciones=self.ids.txt_observaciones.text.strip(),
            indicaciones=self.ids.txt_indicaciones.text.strip(),
        )

        for idx, fila in enumerate(
            reversed(self.ids.contenedor_farmacos.children), start=1
        ):
            datos = fila.obtener_datos()
            if any(datos.values()):
                if not datos["farmaco"]:
                    self.mostrar_estado(
                        f"Error: falta el nombre del fármaco en la fila #{idx}.",
                        error=True,
                    )
                    return
                registro.prescribir_medicamento(
                    MedicamentoPrescrito(
                        farmaco=datos["farmaco"],
                        dosis=datos["dosis"] or "Según indicación",
                        frecuencia=datos["frecuencia"] or "Según indicación",
                        duracion=datos["duracion"] or "Según indicación",
                    )
                )

        self.mostrar_estado("Diagnóstico registrado correctamente.", error=False)
        self.mostrar_resumen_popup(registro.generar_documento())

    def mostrar_resumen_popup(self, documento: str) -> None:
        app = App.get_running_app()
        contenido = BoxLayout(orientation="vertical", padding=16, spacing=12)
        scroll = ScrollView(do_scroll_x=False)
        lbl_doc = Label(
            text=documento,
            font_size=f"{int(app.tamano_letra)}sp",
            size_hint_y=None,
            halign="left",
            valign="top",
            color=(0.95, 0.97, 1, 1),
        )
        lbl_doc.bind(
            width=lambda inst, val: setattr(inst, "text_size", (val, None)),
            texture_size=lambda inst, val: setattr(inst, "height", val[1] + 12),
        )
        scroll.add_widget(lbl_doc)
        contenido.add_widget(scroll)

        btn_cerrar = Button(
            text="Cerrar",
            size_hint_y=None,
            height=42,
            bold=True,
            background_normal="",
            background_color=(0.10, 0.46, 0.82, 1),
        )
        contenido.add_widget(btn_cerrar)

        popup = Popup(
            title="Ficha de Diagnóstico Generada",
            content=contenido,
            size_hint=(0.90 if app.es_movil else 0.70, 0.78),
        )
        btn_cerrar.bind(on_release=popup.dismiss)
        popup.open()