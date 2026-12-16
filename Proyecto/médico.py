import wx
import re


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

        """Dos columnas compactas sin espacios extra"""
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

        """1. Nombre Completo"""
        add_label(grid_izq, "Nombre Completo:")
        self.txt_nombre = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_izq.Add(self.txt_nombre, flag=wx.EXPAND)

        """2. RUT"""
        add_label(grid_izq, "RUT:")
        self.txt_rut = wx.TextCtrl(self, size=(-1, alto_campo))
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_formatear_rut)
        grid_izq.Add(self.txt_rut, flag=wx.EXPAND)

        """3. Edad"""
        add_label(grid_izq, "Edad:")
        self.txt_edad = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_izq.Add(self.txt_edad, flag=wx.EXPAND)

        """4. Género"""
        add_label(grid_izq, "Género:")
        self.choice_genero = wx.Choice(
            self,
            choices=["Masculino", "Femenino", "Otro", "Prefiero no decirlo"],
            size=(-1, alto_campo),
        )
        self.choice_genero.SetSelection(0)
        grid_izq.Add(self.choice_genero, flag=wx.EXPAND)

        """5. Especialidad"""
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

        """6. Sub Especialidad"""
        add_label(grid_izq, "Sub Especialidad:")
        self.txt_sub_especialidad = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_izq.Add(self.txt_sub_especialidad, flag=wx.EXPAND)

        """7. Hora Turno"""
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

        """8. Tipo Contrato"""
        add_label(grid_der, "Tipo Contrato:")
        self.choice_contrato = wx.Choice(
            self,
            choices=["Planta", "Contrata", "Honorarios", "Residente"],
            size=(-1, alto_campo),
        )
        self.choice_contrato.SetSelection(0)
        grid_der.Add(self.choice_contrato, flag=wx.EXPAND)

        """9. Disponibilidad"""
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

        """10. Correo"""
        add_label(grid_der, "Correo:")
        self.txt_correo = wx.TextCtrl(self, size=(-1, alto_campo))
        grid_der.Add(self.txt_correo, flag=wx.EXPAND)

        """11. Departamento de Servicio"""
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

        """12. Gestionar Paciente"""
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

        """13. Acciones de Paciente: Crear, Modificar y Eliminar"""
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

        """Guardar Registro centrado debajo de Acciones Paciente en la columna derecha"""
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


class FormularioMedicoFrame(wx.Frame):
    def __init__(self, parent, title):
        super(FormularioMedicoFrame, self).__init__(parent, title=title, size=(1080, 500))
        self.SetMinSize((900, 1))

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

        """Contenedor dinámico para las 5 secciones"""
        self.contenedor_sizer = wx.BoxSizer(wx.VERTICAL)
        self.main_sizer.Add(self.contenedor_sizer, proportion=0, flag=wx.EXPAND)

        self.paneles_secciones = {
            "Médico": PanelSeccionMedico(self.panel),
            # Aquí se irán agregando los paneles reales cuando me pases sus códigos:
            # "Paciente": PanelSeccionPaciente(self.panel),
            # "Atención": PanelSeccionAtencion(self.panel),
            # "Diagnóstico": PanelSeccionDiagnostico(self.panel),
            # "Institución": PanelSeccionInstitucion(self.panel),
        }

        for nombre, p in self.paneles_secciones.items():
            self.contenedor_sizer.Add(p, proportion=0, flag=wx.EXPAND)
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
        self.main_sizer.Fit(self)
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
                f"La sección '{seccion}' aún no ha sido integrada. Pásame su código y la agregamos.",
                "Sección pendiente",
                wx.OK | wx.ICON_INFORMATION,
            )

        self.panel.Layout()


if __name__ == "__main__":
    app = wx.App()
    frame = FormularioMedicoFrame(None, title="Sistema de Gestión Hospitalaria - Registro del Médico")
    frame.Show()
    app.MainLoop()