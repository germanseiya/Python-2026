from datetime import datetime
import re
import wx

EQUIPO_FIJO = (
    ("Martín Aguirre", "Primer año"),
    ("Diego De La Barra", "Segundo año"),
    ("Dayana Levicoy", "Segundo año"),
    ("Angel Punoñanco", "Primer año"),
)


def formatear_rut_texto(val: str) -> str:
    cuerpo_limpio = "".join(c for c in val if c.isalnum()).upper()
    if not cuerpo_limpio:
        return ""

    if len(cuerpo_limpio) > 1:
        cuerpo = cuerpo_limpio[:-1]
        dv = cuerpo_limpio[-1]
    else:
        cuerpo = cuerpo_limpio
        dv = ""

    cuerpo_fmt = ""
    while len(cuerpo) > 3:
        cuerpo_fmt = "." + cuerpo[-3:] + cuerpo_fmt
        cuerpo = cuerpo[:-3]
    cuerpo_fmt = cuerpo + cuerpo_fmt

    return f"{cuerpo_fmt}-{dv}" if dv else cuerpo_fmt


def validar_rut_chileno(rut_str: str) -> bool:
    patron = r"^\d{1,2}\.\d{3}\.\d{3}-[0-9kK]$"
    if not re.match(patron, rut_str):
        return False

    rut_limpio = rut_str.replace(".", "").upper()
    cuerpo, dv = rut_limpio.split("-")

    suma = 0
    multiplo = 2
    for r in reversed(cuerpo):
        suma += int(r) * multiplo
        multiplo += 1
        if multiplo == 8:
            multiplo = 2

    esperado = 11 - (suma % 11)
    if esperado == 11:
        dv_esperado = "0"
    elif esperado == 10:
        dv_esperado = "K"
    else:
        dv_esperado = str(esperado)

    return dv == dv_esperado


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


def color_estado_pabellon(disponibilidad: str) -> wx.Colour | None:
    if disponibilidad == "Disponible":
        return wx.Colour(24, 145, 72)
    if disponibilidad in ("En Cirugía", "En Mantención"):
        return wx.Colour(210, 110, 15)
    return None


# =========================================================
# DIÁLOGO PACIENTE (SECCIÓN MÉDICO)
# =========================================================
class DialogoPaciente(wx.Dialog):
    def __init__(self, parent, modo="crear"):
        titulos = {
            "crear": "Crear Paciente",
            "modificar": "Modificar Paciente",
            "eliminar": "Eliminar Paciente",
        }
        super(DialogoPaciente, self).__init__(
            parent, title=titulos.get(modo, "Gestión de Paciente"), size=(480, 380)
        )
        self.modo = modo

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        grid = wx.FlexGridSizer(rows=4, cols=2, hgap=12, vgap=12)
        grid.AddGrowableCol(1, proportion=1)

        grid.Add(wx.StaticText(panel, label="RUT Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_rut = wx.TextCtrl(panel, size=(-1, 30))
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_formatear_rut)
        grid.Add(self.txt_rut, flag=wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Nombre Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_nombre = wx.TextCtrl(panel, size=(-1, 30))
        grid.Add(self.txt_nombre, flag=wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Prioridad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_prioridad = wx.Choice(
            panel, choices=["Rutina", "Prioritario", "Urgencia"], size=(-1, 30)
        )
        self.choice_prioridad.SetSelection(0)
        grid.Add(self.choice_prioridad, flag=wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Estado / Motivo:"), flag=wx.ALIGN_TOP)
        self.txt_motivo = wx.TextCtrl(panel, style=wx.TE_MULTILINE, size=(-1, 70))
        grid.Add(self.txt_motivo, flag=wx.EXPAND)

        if modo == "eliminar":
            self.txt_nombre.Disable()
            self.choice_prioridad.Disable()
            self.txt_motivo.Disable()

        main_sizer.Add(grid, proportion=1, flag=wx.ALL | wx.EXPAND, border=16)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        etiqueta_btn = {
            "crear": "Confirmar Creación",
            "modificar": "Confirmar Modificación",
            "eliminar": "Confirmar Eliminación",
        }.get(modo, "Aceptar")

        btn_confirmar = wx.Button(panel, label=etiqueta_btn, size=(-1, 32))
        btn_confirmar.Bind(wx.EVT_BUTTON, self.on_confirmar)
        btn_sizer.Add(btn_confirmar, flag=wx.RIGHT, border=10)

        btn_cancelar = wx.Button(panel, label="Cancelar", size=(-1, 32))
        btn_cancelar.Bind(wx.EVT_BUTTON, lambda e: self.EndModal(wx.ID_CANCEL))
        btn_sizer.Add(btn_cancelar)

        main_sizer.Add(btn_sizer, flag=wx.ALIGN_CENTER | wx.BOTTOM, border=16)
        panel.SetSizer(main_sizer)
        self.Centre()

    def on_formatear_rut(self, event):
        val = self.txt_rut.GetValue()
        rut_fmt = formatear_rut_texto(val)
        if val != rut_fmt:
            self.txt_rut.SetValue(rut_fmt)
            self.txt_rut.SetInsertionPoint(len(rut_fmt))
        event.Skip()

    def on_confirmar(self, event):
        rut = self.txt_rut.GetValue().strip()
        nombre = self.txt_nombre.GetValue().strip()

        if not validar_rut_chileno(rut):
            wx.MessageBox(
                "El RUT del paciente no es válido o no cumple con el formato XX.XXX.XXX-X.",
                "Error de Validación",
                wx.OK | wx.ICON_ERROR,
            )
            return

        if self.modo != "eliminar" and not nombre:
            wx.MessageBox(
                "Ingresa el nombre del paciente.",
                "Advertencia",
                wx.OK | wx.ICON_WARNING,
            )
            return

        if self.modo == "crear":
            wx.MessageBox(
                f"Confirmación: Paciente '{nombre}' (RUT: {rut}) creado correctamente.",
                "Paciente Creado",
                wx.OK | wx.ICON_INFORMATION,
            )
        elif self.modo == "modificar":
            wx.MessageBox(
                f"Confirmación: Datos del paciente '{nombre}' (RUT: {rut}) modificados correctamente.",
                "Paciente Modificado",
                wx.OK | wx.ICON_INFORMATION,
            )
        elif self.modo == "eliminar":
            confirm = wx.MessageBox(
                f"¿Seguro que deseas eliminar al paciente con RUT {rut}?",
                "Confirmar Eliminación",
                wx.YES_NO | wx.ICON_QUESTION,
            )
            if confirm != wx.YES:
                return
            wx.MessageBox(
                f"Confirmación: Paciente con RUT {rut} eliminado correctamente.",
                "Paciente Eliminado",
                wx.OK | wx.ICON_INFORMATION,
            )

        self.EndModal(wx.ID_OK)


# =========================================================
# PANEL MÉDICO
# =========================================================
class PanelSeccionMedico(wx.Panel):
    """Panel correspondiente a la sección Médico."""

    def __init__(self, parent):
        super(PanelSeccionMedico, self).__init__(parent)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        titulo = wx.StaticText(self, label="Registro del Médico")
        font_titulo = titulo.GetFont()
        font_titulo.SetPointSize(16)
        font_titulo.SetWeight(wx.FONTWEIGHT_BOLD)
        titulo.SetFont(font_titulo)
        main_sizer.Add(titulo, flag=wx.TOP | wx.BOTTOM | wx.ALIGN_CENTER, border=12)

        columnas_sizer = wx.BoxSizer(wx.HORIZONTAL)

        grid_izq = wx.FlexGridSizer(rows=7, cols=2, hgap=14, vgap=10)
        grid_izq.AddGrowableCol(1, proportion=1)

        columna_der_sizer = wx.BoxSizer(wx.VERTICAL)
        grid_der = wx.FlexGridSizer(rows=6, cols=2, hgap=14, vgap=10)
        grid_der.AddGrowableCol(1, proportion=1)

        alto_campo = 28
        font_lbl = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)

        def add_label(grid, texto):
            lbl = wx.StaticText(self, label=texto)
            lbl.SetFont(font_lbl)
            grid.Add(lbl, flag=wx.ALIGN_CENTER_VERTICAL)

        add_label(grid_izq, "Nombre Completo:")
        self.txt_nombre = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_izq.Add(self.txt_nombre, flag=wx.EXPAND)

        add_label(grid_izq, "RUT:")
        self.txt_rut = wx.TextCtrl(self, size=(-1, alto_campo))
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_formatear_rut)
        grid_izq.Add(self.txt_rut, flag=wx.EXPAND)

        add_label(grid_izq, "Edad:")
        self.txt_edad = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_izq.Add(self.txt_edad, flag=wx.EXPAND)

        add_label(grid_izq, "Género:")
        self.choice_genero = wx.Choice(
            self,
            choices=["Masculino", "Femenino", "Otro", "Prefiero no decirlo"],
            size=(-1, alto_campo),
        )
        self.choice_genero.SetSelection(0)
        grid_izq.Add(self.choice_genero, flag=wx.EXPAND)

        add_label(grid_izq, "Especialidad:")
        self.lista_especialidades = [
            "Medicina General",
            "Cardiología",
            "Pediatría",
            "Traumatología",
            "Neurología",
            "Dermatología",
            "Psiquiatría",
            "Oftalmología",
            "Otorrinolaringología",
            "Ginecología y Obstetricia",
            "Urología",
            "Cirugía General",
            "Endocrinología",
            "Gastroenterología",
            "Nefrología",
            "Oncología",
            "Reumatología",
            "Geriatría",
            "Infectología",
            "Medicina Intensiva",
            "Anestesiología",
        ]
        self.combo_especialidad = wx.ComboBox(
            self, choices=self.lista_especialidades, style=wx.CB_DROPDOWN, size=(-1, alto_campo)
        )
        self.combo_especialidad.Bind(wx.EVT_TEXT, self.on_texto_especialidad)
        grid_izq.Add(self.combo_especialidad, flag=wx.EXPAND)

        add_label(grid_izq, "Sub Especialidad:")
        self.txt_sub_especialidad = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_izq.Add(self.txt_sub_especialidad, flag=wx.EXPAND)

        add_label(grid_izq, "Hora Turno:")
        self.combo_turno = wx.ComboBox(
            self,
            choices=[
                "Mañana (08:00 - 14:00)",
                "Tarde (14:00 - 20:00)",
                "Noche (20:00 - 08:00)",
                "24 Horas",
            ],
            size=(-1, alto_campo),
        )
        grid_izq.Add(self.combo_turno, flag=wx.EXPAND)

        add_label(grid_der, "Tipo Contrato:")
        self.choice_contrato = wx.Choice(
            self,
            choices=["Planta", "Contrata", "Honorarios", "Residente"],
            size=(-1, alto_campo),
        )
        self.choice_contrato.SetSelection(0)
        grid_der.Add(self.choice_contrato, flag=wx.EXPAND)

        add_label(grid_der, "Disponibilidad:")
        self.choice_disponibilidad = wx.Choice(
            self,
            choices=[
                "Disponible",
                "En Turno",
                "Vacaciones",
                "Licencia Médica",
                "Modificar Disponibilidad",
            ],
            size=(-1, alto_campo),
        )
        self.choice_disponibilidad.SetSelection(0)
        grid_der.Add(self.choice_disponibilidad, flag=wx.EXPAND)

        add_label(grid_der, "Correo:")
        self.txt_correo = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_der.Add(self.txt_correo, flag=wx.EXPAND)

        add_label(grid_der, "Departamento de Servicio:")
        self.combo_depto = wx.ComboBox(
            self,
            choices=[
                "Urgencias",
                "Consulta Externa",
                "Unidad de Paciente Crítico",
                "Pabellón Quirúrgico",
                "Laboratorio",
            ],
            size=(-1, alto_campo),
        )
        grid_der.Add(self.combo_depto, flag=wx.EXPAND)

        add_label(grid_der, "Gestionar Paciente:")
        self.choice_gestionar_paciente = wx.Choice(
            self,
            choices=[
                "Atendido - Sin cambio de prioridad",
                "Atendido - Prioridad cambiada",
                "No Atendido - En espera",
                "No Atendido - Prioridad cambiada",
            ],
            size=(-1, alto_campo),
        )
        self.choice_gestionar_paciente.SetSelection(0)
        grid_der.Add(self.choice_gestionar_paciente, flag=wx.EXPAND)

        add_label(grid_der, "Acciones Paciente:")
        acciones_sizer = wx.BoxSizer(wx.HORIZONTAL)

        self.btn_crear_paciente = wx.Button(self, label="Crear Paciente", size=(-1, alto_campo))
        self.btn_crear_paciente.SetMinSize((95, alto_campo))
        self.btn_crear_paciente.Bind(
            wx.EVT_BUTTON, lambda e: self.on_accion_paciente("crear")
        )
        acciones_sizer.Add(self.btn_crear_paciente, proportion=1, flag=wx.RIGHT, border=5)

        self.btn_modificar_paciente = wx.Button(self, label="Modificar Paciente", size=(-1, alto_campo))
        self.btn_modificar_paciente.SetMinSize((105, alto_campo))
        self.btn_modificar_paciente.Bind(
            wx.EVT_BUTTON, lambda e: self.on_accion_paciente("modificar")
        )
        acciones_sizer.Add(self.btn_modificar_paciente, proportion=1, flag=wx.RIGHT, border=5)

        self.btn_eliminar_paciente = wx.Button(self, label="Eliminar Paciente", size=(-1, alto_campo))
        self.btn_eliminar_paciente.SetMinSize((100, alto_campo))
        self.btn_eliminar_paciente.Bind(
            wx.EVT_BUTTON, lambda e: self.on_accion_paciente("eliminar")
        )
        acciones_sizer.Add(self.btn_eliminar_paciente, proportion=1)

        grid_der.Add(acciones_sizer, flag=wx.EXPAND)

        columna_der_sizer.Add(grid_der, flag=wx.EXPAND)

        self.btn_guardar = wx.Button(self, label="Guardar Registro", size=(140, alto_campo))
        self.btn_guardar.Bind(wx.EVT_BUTTON, self.on_guardar)
        columna_der_sizer.Add(self.btn_guardar, flag=wx.ALIGN_CENTER | wx.TOP, border=12)

        columnas_sizer.Add(grid_izq, proportion=1, flag=wx.EXPAND | wx.RIGHT, border=24)
        columnas_sizer.Add(columna_der_sizer, proportion=1, flag=wx.EXPAND | wx.LEFT, border=24)

        main_sizer.Add(columnas_sizer, proportion=0, flag=wx.ALL | wx.EXPAND, border=16)

        self.SetSizer(main_sizer)

    def on_accion_paciente(self, modo):
        dialogo = DialogoPaciente(self, modo=modo)
        dialogo.ShowModal()
        dialogo.Destroy()

    def on_formatear_rut(self, event):
        val = self.txt_rut.GetValue()
        rut_fmt = formatear_rut_texto(val)
        if val != rut_fmt:
            self.txt_rut.SetValue(rut_fmt)
            self.txt_rut.SetInsertionPoint(len(rut_fmt))
        event.Skip()

    def on_texto_especialidad(self, event):
        texto_ingresado = self.combo_especialidad.GetValue()
        if not texto_ingresado or len(texto_ingresado) < 2 or texto_ingresado in self.lista_especialidades:
            event.Skip()
            return

        for opcion in self.lista_especialidades:
            if opcion.lower().startswith(texto_ingresado.lower()):
                current_len = len(texto_ingresado)
                self.combo_especialidad.SetValue(opcion)
                self.combo_especialidad.SetInsertionPoint(current_len)
                self.combo_especialidad.SetSelection(current_len, len(opcion))
                break
        event.Skip()

    def on_guardar(self, event):
        nombre = self.txt_nombre.GetValue().strip()
        rut = self.txt_rut.GetValue().strip()
        edad_str = self.txt_edad.GetValue().strip()

        if not nombre or not all(c.isalpha() or c.isspace() for c in nombre):
            wx.MessageBox(
                "El nombre completo debe contener únicamente letras y espacios válidos.",
                "Error de Validación",
                wx.OK | wx.ICON_ERROR,
            )
            return

        if not validar_rut_chileno(rut):
            wx.MessageBox(
                "El RUT ingresado no es válido o está incompleto (Formato requerido: XX.XXX.XXX-X).",
                "Error de Validación",
                wx.OK | wx.ICON_ERROR,
            )
            return

        try:
            edad = int(edad_str)
            if edad < 18:
                wx.MessageBox(
                    "La edad del médico debe ser de al menos 18 años.",
                    "Error de Validación",
                    wx.OK | wx.ICON_ERROR,
                )
                return
        except ValueError:
            wx.MessageBox(
                "Por favor, ingrese un número entero válido para la edad.",
                "Error de Validación",
                wx.OK | wx.ICON_ERROR,
            )
            return

        wx.MessageBox(
            f"Confirmación: Registro del médico {nombre} (RUT: {rut}) guardado exitosamente.",
            "Éxito",
            wx.OK | wx.ICON_INFORMATION,
        )


# =========================================================
# PANEL DIAGNÓSTICO
# =========================================================
class FilaFarmacoPanel(wx.Panel):
    """Fila reutilizable: Fármaco | Dosis | Frecuencia | Duración | Eliminar."""

    def __init__(self, parent, on_delete_callback=None):
        super(FilaFarmacoPanel, self).__init__(parent)
        self._on_delete_callback = on_delete_callback
        self.SetBackgroundColour(wx.Colour(245, 248, 252))

        sizer = wx.BoxSizer(wx.HORIZONTAL)

        def crear_campo(etiqueta, hint):
            box = wx.BoxSizer(wx.VERTICAL)
            lbl = wx.StaticText(self, label=etiqueta)
            font_lbl = lbl.GetFont()
            font_lbl.SetPointSize(9)
            font_lbl.SetWeight(wx.FONTWEIGHT_BOLD)
            lbl.SetFont(font_lbl)
            txt = wx.TextCtrl(self, size=(-1, 28))
            txt.SetHint(hint)
            box.Add(lbl, flag=wx.BOTTOM, border=2)
            box.Add(txt, flag=wx.EXPAND)
            return box, txt

        box_far, self.txt_farmaco = crear_campo("Fármaco", "Ej. Paracetamol 500mg")
        box_dos, self.txt_dosis = crear_campo("Dosis", "Ej. 1 comprimido")
        box_fre, self.txt_frecuencia = crear_campo("Frecuencia", "Ej. Cada 8 horas")
        box_dur, self.txt_duracion = crear_campo("Duración", "Ej. 5 días")

        sizer.Add(box_far, proportion=2, flag=wx.EXPAND | wx.RIGHT, border=8)
        sizer.Add(box_dos, proportion=1, flag=wx.EXPAND | wx.RIGHT, border=8)
        sizer.Add(box_fre, proportion=1, flag=wx.EXPAND | wx.RIGHT, border=8)
        sizer.Add(box_dur, proportion=1, flag=wx.EXPAND | wx.RIGHT, border=8)

        btn_eliminar = wx.Button(self, label="X", size=(34, 28))
        btn_eliminar.SetBackgroundColour(wx.Colour(215, 65, 70))
        btn_eliminar.SetForegroundColour(wx.Colour(255, 255, 255))
        btn_eliminar.Bind(wx.EVT_BUTTON, self._on_eliminar)

        btn_box = wx.BoxSizer(wx.VERTICAL)
        btn_box.AddStretchSpacer(1)
        btn_box.Add(btn_eliminar)
        sizer.Add(btn_box, flag=wx.EXPAND)

        outer = wx.BoxSizer(wx.VERTICAL)
        outer.Add(sizer, flag=wx.ALL | wx.EXPAND, border=8)
        self.SetSizer(outer)

    def _on_eliminar(self, event):
        if self._on_delete_callback:
            self._on_delete_callback(self)

    def limpiar(self) -> None:
        self.txt_farmaco.SetValue("")
        self.txt_dosis.SetValue("")
        self.txt_frecuencia.SetValue("")
        self.txt_duracion.SetValue("")

    def obtener_datos(self) -> dict[str, str]:
        return {
            "farmaco": self.txt_farmaco.GetValue().strip(),
            "dosis": self.txt_dosis.GetValue().strip(),
            "frecuencia": self.txt_frecuencia.GetValue().strip(),
            "duracion": self.txt_duracion.GetValue().strip(),
        }


class DialogoResumenDiagnostico(wx.Dialog):
    def __init__(self, parent, documento: str):
        super(DialogoResumenDiagnostico, self).__init__(
            parent, title="Ficha de Diagnóstico Generada", size=(660, 520)
        )
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        txt_doc = wx.TextCtrl(
            panel,
            value=documento,
            style=wx.TE_MULTILINE | wx.TE_READONLY,
        )
        font_mono = wx.Font(10, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        txt_doc.SetFont(font_mono)
        sizer.Add(txt_doc, proportion=1, flag=wx.ALL | wx.EXPAND, border=14)

        btn_cerrar = wx.Button(panel, label="Cerrar", size=(120, 32))
        btn_cerrar.Bind(wx.EVT_BUTTON, lambda e: self.EndModal(wx.ID_OK))
        sizer.Add(btn_cerrar, flag=wx.ALIGN_CENTER | wx.BOTTOM, border=14)

        panel.SetSizer(sizer)
        self.Centre()


class PanelSeccionDiagnostico(wx.ScrolledWindow):
    """Panel correspondiente a la sección Diagnóstico."""

    def __init__(self, parent):
        super(PanelSeccionDiagnostico, self).__init__(parent)
        self.SetScrollRate(0, 16)
        self.filas_farmacos: list[FilaFarmacoPanel] = []

        main_sizer = wx.BoxSizer(wx.VERTICAL)

        titulo = wx.StaticText(self, label="Registro de Diagnóstico")
        font_titulo = titulo.GetFont()
        font_titulo.SetPointSize(16)
        font_titulo.SetWeight(wx.FONTWEIGHT_BOLD)
        titulo.SetFont(font_titulo)
        main_sizer.Add(titulo, flag=wx.TOP | wx.BOTTOM | wx.ALIGN_CENTER, border=10)

        # Cabecera: Médico, Paciente, Fecha, Box
        grid_cab = wx.FlexGridSizer(rows=2, cols=6, hgap=10, vgap=8)
        grid_cab.AddGrowableCol(1, proportion=1)
        grid_cab.AddGrowableCol(3, proportion=1)
        grid_cab.AddGrowableCol(5, proportion=0)

        self.txt_rut_medico = wx.TextCtrl(self, size=(130, 28))
        self.txt_rut_medico.SetHint("Ej. 15.234.567-8")
        self.txt_rut_medico.Bind(wx.EVT_TEXT, lambda e: self._formatear_rut(self.txt_rut_medico, e))

        self.txt_nombre_medico = wx.TextCtrl(self, size=(-1, 28))
        self.txt_nombre_medico.SetHint("Ej. Dr. Juan Pérez")

        self.txt_fecha = wx.TextCtrl(
            self, value=datetime.now().strftime("%d/%m/%Y"), size=(110, 28), style=wx.TE_READONLY
        )

        self.txt_rut_paciente = wx.TextCtrl(self, size=(130, 28))
        self.txt_rut_paciente.SetHint("Ej. 19.876.543-2")
        self.txt_rut_paciente.Bind(wx.EVT_TEXT, lambda e: self._formatear_rut(self.txt_rut_paciente, e))

        self.txt_nombre_paciente = wx.TextCtrl(self, size=(-1, 28))
        self.txt_nombre_paciente.SetHint("Ej. María González")

        self.txt_box = wx.TextCtrl(self, size=(110, 28))
        self.txt_box.SetHint("Ej. Box 4")

        grid_cab.Add(wx.StaticText(self, label="RUT Médico *:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_cab.Add(self.txt_rut_medico, flag=wx.EXPAND)
        grid_cab.Add(wx.StaticText(self, label="Nombre Médico *:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_cab.Add(self.txt_nombre_medico, flag=wx.EXPAND)
        grid_cab.Add(wx.StaticText(self, label="Fecha:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_cab.Add(self.txt_fecha, flag=wx.EXPAND)

        grid_cab.Add(wx.StaticText(self, label="RUT Paciente *:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_cab.Add(self.txt_rut_paciente, flag=wx.EXPAND)
        grid_cab.Add(wx.StaticText(self, label="Nombre Paciente *:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_cab.Add(self.txt_nombre_paciente, flag=wx.EXPAND)
        grid_cab.Add(wx.StaticText(self, label="Box Atención:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_cab.Add(self.txt_box, flag=wx.EXPAND)

        main_sizer.Add(grid_cab, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14)

        # Datos clínicos: Diagnóstico, CIE-10, Triaje, Reposo
        grid_clin = wx.FlexGridSizer(rows=2, cols=4, hgap=12, vgap=8)
        grid_clin.AddGrowableCol(1, proportion=2)
        grid_clin.AddGrowableCol(3, proportion=1)

        self.txt_diagnostico = wx.TextCtrl(self, size=(-1, 28))
        self.txt_diagnostico.SetHint("Ej. Infección respiratoria aguda")

        self.txt_cie10 = wx.TextCtrl(self, size=(-1, 28))
        self.txt_cie10.SetHint("Ej. J06.9")

        self.choice_triaje = wx.Choice(
            self,
            choices=[
                "Nivel 1 - Resucitación",
                "Nivel 2 - Emergencia",
                "Nivel 3 - Urgencia",
                "Nivel 4 - Menos Urgente",
                "Nivel 5 - No Urgente",
            ],
            size=(-1, 28),
        )
        self.choice_triaje.SetSelection(2)

        self.txt_reposo = wx.TextCtrl(self, value="0", size=(-1, 28))
        self.txt_reposo.SetHint("Cantidad de días")

        grid_clin.Add(wx.StaticText(self, label="Diagnóstico Principal *:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_clin.Add(self.txt_diagnostico, flag=wx.EXPAND)
        grid_clin.Add(wx.StaticText(self, label="Código CIE-10:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_clin.Add(self.txt_cie10, flag=wx.EXPAND)

        grid_clin.Add(wx.StaticText(self, label="Triaje:"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_clin.Add(self.choice_triaje, flag=wx.EXPAND)
        grid_clin.Add(wx.StaticText(self, label="Reposo (Días):"), flag=wx.ALIGN_CENTER_VERTICAL)
        grid_clin.Add(self.txt_reposo, flag=wx.EXPAND)

        main_sizer.Add(grid_clin, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14)

        # Síntomas, Observaciones, Indicaciones
        grid_notas = wx.FlexGridSizer(rows=3, cols=2, hgap=12, vgap=8)
        grid_notas.AddGrowableCol(1, proportion=1)

        self.txt_sintomas = wx.TextCtrl(self, style=wx.TE_MULTILINE, size=(-1, 48))
        self.txt_sintomas.SetHint("Describe los síntomas presentados por el paciente...")

        self.txt_observaciones = wx.TextCtrl(self, style=wx.TE_MULTILINE, size=(-1, 48))
        self.txt_observaciones.SetHint("Notas clínicas adicionales, antecedentes o hallazgos...")

        self.txt_indicaciones = wx.TextCtrl(self, style=wx.TE_MULTILINE, size=(-1, 48))
        self.txt_indicaciones.SetHint("Cuidados generales, dieta, señales de alarma...")

        grid_notas.Add(wx.StaticText(self, label="Síntomas:"), flag=wx.ALIGN_TOP)
        grid_notas.Add(self.txt_sintomas, flag=wx.EXPAND)
        grid_notas.Add(wx.StaticText(self, label="Observaciones:"), flag=wx.ALIGN_TOP)
        grid_notas.Add(self.txt_observaciones, flag=wx.EXPAND)
        grid_notas.Add(wx.StaticText(self, label="Indicaciones:"), flag=wx.ALIGN_TOP)
        grid_notas.Add(self.txt_indicaciones, flag=wx.EXPAND)

        main_sizer.Add(grid_notas, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14)

        # Prescripción de fármacos
        cab_med = wx.BoxSizer(wx.HORIZONTAL)
        lbl_med = wx.StaticText(self, label="Prescripción de Fármacos")
        font_sub = lbl_med.GetFont()
        font_sub.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_med.SetFont(font_sub)

        btn_add_far = wx.Button(self, label="+ Añadir fármaco", size=(125, 28))
        btn_add_far.Bind(wx.EVT_BUTTON, lambda e: self.agregar_farmaco())

        btn_del_ult = wx.Button(self, label="- Borrar último", size=(115, 28))
        btn_del_ult.Bind(wx.EVT_BUTTON, lambda e: self.borrar_ultimo_farmaco())

        cab_med.Add(lbl_med, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL)
        cab_med.Add(btn_add_far, flag=wx.RIGHT, border=8)
        cab_med.Add(btn_del_ult)
        main_sizer.Add(cab_med, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14)

        self.contenedor_farmacos_sizer = wx.BoxSizer(wx.VERTICAL)
        main_sizer.Add(
            self.contenedor_farmacos_sizer, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14
        )

        # Estado + botones Limpiar / Guardar Diagnóstico
        acciones_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.lbl_estado = wx.StaticText(self, label="")
        font_est = self.lbl_estado.GetFont()
        font_est.SetWeight(wx.FONTWEIGHT_BOLD)
        self.lbl_estado.SetFont(font_est)

        btn_limpiar = wx.Button(self, label="Limpiar", size=(100, 32))
        btn_limpiar.Bind(wx.EVT_BUTTON, lambda e: self.limpiar_formulario())

        btn_guardar_diag = wx.Button(self, label="Guardar Diagnóstico", size=(150, 32))
        btn_guardar_diag.Bind(wx.EVT_BUTTON, lambda e: self.guardar_diagnostico())

        acciones_sizer.Add(self.lbl_estado, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=10)
        acciones_sizer.Add(btn_limpiar, flag=wx.RIGHT, border=8)
        acciones_sizer.Add(btn_guardar_diag)
        main_sizer.Add(acciones_sizer, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14)

        # Integrantes fijos del módulo de Diagnóstico
        equipo_texto = "   •   ".join(f"{n} ({a})" for n, a in EQUIPO_FIJO)
        lbl_equipo = wx.StaticText(self, label=f"Equipo Diagnóstico: {equipo_texto}")
        lbl_equipo.SetForegroundColour(wx.Colour(70, 85, 105))
        main_sizer.Add(lbl_equipo, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM, border=14)

        self.SetSizer(main_sizer)
        self.agregar_farmaco(silencioso=True)

    def _formatear_rut(self, ctrl: wx.TextCtrl, event) -> None:
        val = ctrl.GetValue()
        fmt = formatear_rut_texto(val)
        if val != fmt:
            ctrl.SetValue(fmt)
            ctrl.SetInsertionPoint(len(fmt))
        event.Skip()

    def mostrar_estado(self, texto: str, error: bool = False) -> None:
        self.lbl_estado.SetLabel(texto)
        self.lbl_estado.SetForegroundColour(
            wx.Colour(190, 40, 45) if error else wx.Colour(24, 130, 68)
        )
        self.Layout()

    def agregar_farmaco(self, silencioso: bool = False) -> None:
        fila = FilaFarmacoPanel(self, on_delete_callback=self.eliminar_farmaco)
        self.filas_farmacos.append(fila)
        self.contenedor_farmacos_sizer.Add(fila, flag=wx.BOTTOM | wx.EXPAND, border=6)
        self.FitInside()
        if not silencioso:
            self.mostrar_estado(f"Fármacos en formulario: {len(self.filas_farmacos)}", error=False)

    def eliminar_farmaco(self, fila: FilaFarmacoPanel) -> None:
        if len(self.filas_farmacos) > 1:
            self.filas_farmacos.remove(fila)
            self.contenedor_farmacos_sizer.Detach(fila)
            fila.Destroy()
            self.FitInside()
            self.mostrar_estado("Fila de fármaco eliminada.", error=False)
        else:
            fila.limpiar()
            self.mostrar_estado("Se limpió la única fila de fármaco.", error=False)

    def borrar_ultimo_farmaco(self) -> None:
        if len(self.filas_farmacos) > 1:
            ultima = self.filas_farmacos.pop()
            self.contenedor_farmacos_sizer.Detach(ultima)
            ultima.Destroy()
            self.FitInside()
            self.mostrar_estado("Último fármaco eliminado.", error=False)
        elif len(self.filas_farmacos) == 1:
            self.filas_farmacos[0].limpiar()
            self.mostrar_estado("Se limpió la única fila de fármaco.", error=False)

    def limpiar_formulario(self) -> None:
        self.txt_rut_medico.SetValue("")
        self.txt_nombre_medico.SetValue("")
        self.txt_rut_paciente.SetValue("")
        self.txt_nombre_paciente.SetValue("")
        self.txt_fecha.SetValue(datetime.now().strftime("%d/%m/%Y"))
        self.txt_box.SetValue("")
        self.txt_diagnostico.SetValue("")
        self.txt_cie10.SetValue("")
        self.choice_triaje.SetSelection(2)
        self.txt_reposo.SetValue("0")
        self.txt_sintomas.SetValue("")
        self.txt_observaciones.SetValue("")
        self.txt_indicaciones.SetValue("")

        for fila in self.filas_farmacos:
            self.contenedor_farmacos_sizer.Detach(fila)
            fila.Destroy()
        self.filas_farmacos.clear()
        self.agregar_farmaco(silencioso=True)
        self.mostrar_estado("Formulario reiniciado.", error=False)

    def guardar_diagnostico(self) -> None:
        rut_medico = self.txt_rut_medico.GetValue().strip()
        nombre_medico = self.txt_nombre_medico.GetValue().strip()
        rut_paciente = self.txt_rut_paciente.GetValue().strip()
        nombre_paciente = self.txt_nombre_paciente.GetValue().strip()
        diagnostico_principal = self.txt_diagnostico.GetValue().strip()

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

        texto_reposo = self.txt_reposo.GetValue().strip()
        reposo_dias = int(texto_reposo) if texto_reposo.isdigit() else 0

        registro = Diagnostico(
            rut_medico=rut_medico,
            nombre_medico=nombre_medico,
            rut_paciente=rut_paciente,
            nombre_paciente=nombre_paciente,
            fecha_actual=self.txt_fecha.GetValue().strip(),
            box_atencion=self.txt_box.GetValue().strip(),
            diagnostico_principal=diagnostico_principal,
            codigo_cie10=self.txt_cie10.GetValue().strip(),
            triaje=self.choice_triaje.GetStringSelection(),
            reposo_dias=reposo_dias,
            sintomas=self.txt_sintomas.GetValue().strip(),
            observaciones=self.txt_observaciones.GetValue().strip(),
            indicaciones=self.txt_indicaciones.GetValue().strip(),
        )

        for idx, fila in enumerate(self.filas_farmacos, start=1):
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
        dlg = DialogoResumenDiagnostico(self, registro.generar_documento())
        dlg.ShowModal()
        dlg.Destroy()


# =========================================================
# PANEL INSTITUCIÓN
# =========================================================
class TarjetaDatoPanel(wx.Panel):
    def __init__(self, parent, titulo: str, valor: str, color_custom: wx.Colour | None = None):
        super(TarjetaDatoPanel, self).__init__(parent)
        self.SetBackgroundColour(wx.Colour(245, 248, 252))

        sizer = wx.BoxSizer(wx.VERTICAL)
        lbl_tit = wx.StaticText(self, label=titulo)
        font_tit = lbl_tit.GetFont()
        font_tit.SetPointSize(9)
        font_tit.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_tit.SetFont(font_tit)
        lbl_tit.SetForegroundColour(wx.Colour(25, 105, 185))

        lbl_val = wx.StaticText(self, label=valor)
        font_val = lbl_val.GetFont()
        font_val.SetPointSize(10)
        if color_custom is not None:
            font_val.SetWeight(wx.FONTWEIGHT_BOLD)
            lbl_val.SetForegroundColour(color_custom)
        lbl_val.SetFont(font_val)
        lbl_val.Wrap(240)

        sizer.Add(lbl_tit, flag=wx.BOTTOM, border=4)
        sizer.Add(lbl_val, flag=wx.EXPAND)

        outer = wx.BoxSizer(wx.VERTICAL)
        outer.Add(sizer, flag=wx.ALL | wx.EXPAND, border=10)
        self.SetSizer(outer)


class PanelSeccionInstitucion(wx.ScrolledWindow):
    """Panel correspondiente a la sección Institución."""

    def __init__(self, parent):
        super(PanelSeccionInstitucion, self).__init__(parent)
        self.SetScrollRate(0, 16)
        self.hospitales = crear_hospitales_predeterminados()
        self._hospitales_por_nombre = {h.nombre: h for h in self.hospitales}

        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Barra superior del selector de hospital
        top_bar = wx.BoxSizer(wx.HORIZONTAL)
        lbl_red = wx.StaticText(self, label="Red Hospitalaria de Chiloé")
        font_red = lbl_red.GetFont()
        font_red.SetPointSize(14)
        font_red.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_red.SetFont(font_red)
        lbl_red.SetForegroundColour(wx.Colour(20, 70, 140))

        self.choice_hospital = wx.Choice(
            self, choices=[h.nombre for h in self.hospitales], size=(340, 30)
        )
        self.choice_hospital.SetSelection(0)
        self.choice_hospital.Bind(wx.EVT_CHOICE, self.on_seleccionar_hospital)

        top_bar.Add(lbl_red, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL)
        top_bar.Add(self.choice_hospital, flag=wx.ALIGN_CENTER_VERTICAL)
        main_sizer.Add(top_bar, flag=wx.ALL | wx.EXPAND, border=14)

        # Encabezado del hospital seleccionado
        self.header_panel = wx.Panel(self)
        self.header_panel.SetBackgroundColour(wx.Colour(18, 72, 148))
        header_sizer = wx.BoxSizer(wx.VERTICAL)

        fila_tit = wx.BoxSizer(wx.HORIZONTAL)
        self.lbl_nombre_hosp = wx.StaticText(self.header_panel, label="")
        font_hosp = self.lbl_nombre_hosp.GetFont()
        font_hosp.SetPointSize(15)
        font_hosp.SetWeight(wx.FONTWEIGHT_BOLD)
        self.lbl_nombre_hosp.SetFont(font_hosp)
        self.lbl_nombre_hosp.SetForegroundColour(wx.Colour(255, 255, 255))

        self.lbl_badge_pab = wx.StaticText(self.header_panel, label="")
        font_badge = self.lbl_badge_pab.GetFont()
        font_badge.SetPointSize(9)
        font_badge.SetWeight(wx.FONTWEIGHT_BOLD)
        self.lbl_badge_pab.SetFont(font_badge)

        fila_tit.Add(self.lbl_nombre_hosp, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=10)
        fila_tit.Add(self.lbl_badge_pab, flag=wx.ALIGN_CENTER_VERTICAL)

        self.lbl_subtitulo_hosp = wx.StaticText(self.header_panel, label="")
        self.lbl_subtitulo_hosp.SetForegroundColour(wx.Colour(200, 225, 255))

        self.lbl_direccion_hosp = wx.StaticText(self.header_panel, label="")
        self.lbl_direccion_hosp.SetForegroundColour(wx.Colour(255, 255, 255))

        header_sizer.Add(fila_tit, flag=wx.EXPAND | wx.BOTTOM, border=4)
        header_sizer.Add(self.lbl_subtitulo_hosp, flag=wx.BOTTOM, border=2)
        header_sizer.Add(self.lbl_direccion_hosp)

        outer_header = wx.BoxSizer(wx.VERTICAL)
        outer_header.Add(header_sizer, flag=wx.ALL | wx.EXPAND, border=14)
        self.header_panel.SetSizer(outer_header)

        main_sizer.Add(self.header_panel, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14)

        # Contenedor dinámico de las 4 secciones de tarjetas
        self.contenedor_secciones_sizer = wx.BoxSizer(wx.VERTICAL)
        main_sizer.Add(
            self.contenedor_secciones_sizer, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=14
        )

        self.SetSizer(main_sizer)
        if self.hospitales:
            self.mostrar_hospital(self.hospitales[0])

    def on_seleccionar_hospital(self, event):
        nombre = self.choice_hospital.GetStringSelection()
        hospital = self._hospitales_por_nombre.get(nombre)
        if hospital:
            self.mostrar_hospital(hospital)

    def mostrar_hospital(self, hospital: Institucion) -> None:
        pab = hospital.info_pabellon
        hor = pab.detalle_horarios
        per = hospital.personal
        prac = hospital.info_practicas
        fin = hospital.info_finanzas

        self.lbl_nombre_hosp.SetLabel(hospital.nombre)
        self.lbl_subtitulo_hosp.SetLabel(f"{hospital.tipo_institucion}  •  RUT: {hospital.rut}")
        self.lbl_direccion_hosp.SetLabel(f"Ubicación: {hospital.ubicacion.direccion_completa()}")

        if hospital.pabellon:
            self.lbl_badge_pab.SetLabel("Pabellón Operativo")
            self.lbl_badge_pab.SetForegroundColour(wx.Colour(160, 255, 190))
        else:
            self.lbl_badge_pab.SetLabel("Sin Pabellón Quirúrgico")
            self.lbl_badge_pab.SetForegroundColour(wx.Colour(220, 225, 235))

        self.contenedor_secciones_sizer.Clear(delete_windows=True)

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
            lbl_sec = wx.StaticText(self, label=titulo_sec)
            font_sec = lbl_sec.GetFont()
            font_sec.SetPointSize(12)
            font_sec.SetWeight(wx.FONTWEIGHT_BOLD)
            lbl_sec.SetFont(font_sec)
            lbl_sec.SetForegroundColour(wx.Colour(20, 70, 140))

            grid = wx.FlexGridSizer(cols=3, hgap=10, vgap=10)
            grid.AddGrowableCol(0, proportion=1)
            grid.AddGrowableCol(1, proportion=1)
            grid.AddGrowableCol(2, proportion=1)

            for titulo_t, valor_t, color_t in lista_tarjetas:
                grid.Add(TarjetaDatoPanel(self, titulo_t, valor_t, color_t), flag=wx.EXPAND)

            self.contenedor_secciones_sizer.Add(lbl_sec, flag=wx.TOP | wx.BOTTOM, border=6)
            self.contenedor_secciones_sizer.Add(grid, flag=wx.BOTTOM | wx.EXPAND, border=12)

        self.FitInside()
        self.Layout()


# =========================================================
# VENTANA PRINCIPAL
# =========================================================
class FormularioMedicoFrame(wx.Frame):
    def __init__(self, parent, title):
        super(FormularioMedicoFrame, self).__init__(parent, title=title, size=(1080, 520))
        self.SetMinSize((900, 420))

        self.panel = wx.Panel(self)
        self.main_sizer = wx.BoxSizer(wx.VERTICAL)

        """Barra superior completa estilo ULagos"""
        nav_panel = wx.Panel(self.panel, size=(-1, 38))
        nav_panel.SetBackgroundColour(wx.Colour(0, 86, 179))
        nav_sizer = wx.BoxSizer(wx.HORIZONTAL)

        self.botones_nav = {}
        secciones = ["Paciente", "Médico", "Atención", "Diagnóstico", "Institución"]
        for sec in secciones:
            btn_nav = wx.Button(nav_panel, label=sec, style=wx.BORDER_NONE)
            font_nav = btn_nav.GetFont()
            font_nav.SetPointSize(10)
            font_nav.SetWeight(wx.FONTWEIGHT_BOLD)
            btn_nav.SetFont(font_nav)
            btn_nav.Bind(wx.EVT_BUTTON, lambda evt, s=sec: self.mostrar_seccion(s))
            nav_sizer.Add(btn_nav, proportion=1, flag=wx.EXPAND)
            self.botones_nav[sec] = btn_nav

        nav_panel.SetSizer(nav_sizer)
        self.main_sizer.Add(nav_panel, flag=wx.EXPAND)

        """Contenedor dinámico para las secciones"""
        self.contenedor_sizer = wx.BoxSizer(wx.VERTICAL)
        self.main_sizer.Add(self.contenedor_sizer, proportion=1, flag=wx.EXPAND)

        self.paneles_secciones = {
            "Médico": PanelSeccionMedico(self.panel),
            "Diagnóstico": PanelSeccionDiagnostico(self.panel),
            "Institución": PanelSeccionInstitucion(self.panel),
            # Pendientes si los consigues después:
            # "Paciente": PanelSeccionPaciente(self.panel),
            # "Atención": PanelSeccionAtencion(self.panel),
        }

        for nombre, p in self.paneles_secciones.items():
            self.contenedor_sizer.Add(p, proportion=1, flag=wx.EXPAND)
            p.Hide()

        """Franja inferior estilo ULagos con los integrantes"""
        footer_panel = wx.Panel(self.panel)
        footer_panel.SetBackgroundColour(wx.Colour(0, 58, 125))
        footer_sizer = wx.BoxSizer(wx.VERTICAL)

        lbl_titulo_int = wx.StaticText(footer_panel, label="INTEGRANTES")
        lbl_titulo_int.SetForegroundColour(wx.Colour(190, 215, 255))
        font_tit_int = lbl_titulo_int.GetFont()
        font_tit_int.SetPointSize(9)
        font_tit_int.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_titulo_int.SetFont(font_tit_int)

        lbl_integrantes = wx.StaticText(
            footer_panel,
            label="Felipe Levicán   |   Luis Bravo   |   Matias Villacura   |   Germán Cortés",
        )
        lbl_integrantes.SetForegroundColour(wx.Colour(255, 255, 255))
        font_int = lbl_integrantes.GetFont()
        font_int.SetPointSize(11)
        font_int.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_integrantes.SetFont(font_int)

        footer_sizer.Add(lbl_titulo_int, flag=wx.ALIGN_CENTER | wx.TOP, border=6)
        footer_sizer.Add(lbl_integrantes, flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM, border=6)
        footer_panel.SetSizer(footer_sizer)

        self.main_sizer.Add(footer_panel, proportion=0, flag=wx.EXPAND)

        self.panel.SetSizer(self.main_sizer)
        self.mostrar_seccion("Médico")
        self.Centre()

    def _actualizar_estilo_nav(self, seccion_activa):
        for sec, btn in self.botones_nav.items():
            if sec == seccion_activa:
                btn.SetBackgroundColour(wx.Colour(0, 58, 125))
                btn.SetForegroundColour(wx.Colour(255, 255, 255))
            else:
                btn.SetBackgroundColour(wx.Colour(0, 86, 179))
                btn.SetForegroundColour(wx.Colour(235, 242, 255))
            btn.Refresh()

    def mostrar_seccion(self, seccion):
        self._actualizar_estilo_nav(seccion)
        for nombre, p in self.paneles_secciones.items():
            p.Show(nombre == seccion)

        if seccion not in self.paneles_secciones:
            wx.MessageBox(
                f"La sección '{seccion}' aún no ha sido integrada.",
                "Sección pendiente",
                wx.OK | wx.ICON_INFORMATION,
            )

        self.panel.Layout()


if __name__ == "__main__":
    app = wx.App()
    frame = FormularioMedicoFrame(None, title="Sistema de Gestión Hospitalaria")
    frame.Show()
    app.MainLoop()