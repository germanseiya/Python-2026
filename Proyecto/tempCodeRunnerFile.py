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
            parent, title=titulos.get(modo, "Gestión de Paciente"), size=(470, 370)
        )
        self.modo = modo

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        grid = wx.FlexGridSizer(rows=4, cols=2, hgap=10, vgap=10)
        grid.AddGrowableCol(1, proportion=1)

        grid.Add(wx.StaticText(panel, label="RUT Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_rut = wx.TextCtrl(panel)
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_formatear_rut)
        grid.Add(self.txt_rut, flag=wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Nombre Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_nombre = wx.TextCtrl(panel)
        grid.Add(self.txt_nombre, flag=wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Prioridad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_prioridad = wx.Choice(panel, choices=["Rutina", "Prioritario", "Urgencia"])
        self.choice_prioridad.SetSelection(0)
        grid.Add(self.choice_prioridad, flag=wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Estado / Motivo:"), flag=wx.ALIGN_TOP)
        self.txt_motivo = wx.TextCtrl(panel, style=wx.TE_MULTILINE, size=(-1, 60))
        grid.Add(self.txt_motivo, flag=wx.EXPAND)

        if modo == "eliminar":
            self.txt_nombre.Disable()
            self.choice_prioridad.Disable()
            self.txt_motivo.Disable()

        main_sizer.Add(grid, proportion=1, flag=wx.ALL | wx.EXPAND, border=15)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        etiqueta_btn = {
            "crear": "Confirmar Creación",
            "modificar": "Confirmar Modificación",
            "eliminar": "Confirmar Eliminación",
        }.get(modo, "Aceptar")

        btn_confirmar = wx.Button(panel, label=etiqueta_btn)
        btn_confirmar.Bind(wx.EVT_BUTTON, self.on_confirmar)
        btn_sizer.Add(btn_confirmar, flag=wx.RIGHT, border=10)

        btn_cancelar = wx.Button(panel, label="Cancelar")
        btn_cancelar.Bind(wx.EVT_BUTTON, lambda e: self.EndModal(wx.ID_CANCEL))
        btn_sizer.Add(btn_cancelar)

        main_sizer.Add(btn_sizer, flag=wx.ALIGN_CENTER | wx.BOTTOM, border=15)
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
        main_sizer.Add(titulo, flag=wx.ALL | wx.ALIGN_CENTER, border=14)

        """Dos columnas de campos a rellenar"""
        columnas_sizer = wx.BoxSizer(wx.HORIZONTAL)

        grid_izq = wx.FlexGridSizer(rows=7, cols=2, hgap=10, vgap=10)
        grid_izq.AddGrowableCol(1, proportion=1)

        grid_der = wx.FlexGridSizer(rows=6, cols=2, hgap=10, vgap=10)
        grid_der.AddGrowableCol(1, proportion=1)

        """1. Nombre Completo"""
        grid_izq.Add(wx.StaticText(self, label="Nombre Completo:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_nombre = wx.TextCtrl(self)
        grid_izq.Add(self.txt_nombre, flag=wx.EXPAND)

        """2. RUT"""
        grid_izq.Add(wx.StaticText(self, label="RUT:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_rut = wx.TextCtrl(self)
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_formatear_rut)
        grid_izq.Add(self.txt_rut, flag=wx.EXPAND)

        """3. Edad"""
        grid_izq.Add(wx.StaticText(self, label="Edad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_edad = wx.TextCtrl(self)
        grid_izq.Add(self.txt_edad, flag=wx.EXPAND)

        """4. Género"""
        grid_izq.Add(wx.StaticText(self, label="Género:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_genero = wx.Choice(
            self, choices=["Masculino", "Femenino", "Otro", "Prefiero no decirlo"]
        )
        self.choice_genero.SetSelection(0)
        grid_izq.Add(self.choice_genero, flag=wx.EXPAND)

        """5. Especialidad"""
        grid_izq.Add(wx.StaticText(self, label="Especialidad:"), flag=wx.ALIGN_CENTER_VERTICAL)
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
            self, choices=self.lista_especialidades, style=wx.CB_DROPDOWN
        )
        self.combo_especialidad.Bind(wx.EVT_TEXT, self.on_texto_especialidad)
        grid_izq.Add(self.combo_especialidad, flag=wx.EXPAND)

        """6. Sub Especialidad"""
        grid_izq.Add(wx.StaticText(self, label="Sub Especialidad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_sub_especialidad = wx.TextCtrl(self)
        grid_izq.Add(self.txt_sub_especialidad, flag=wx.EXPAND)

        """7. Hora Turno"""
        grid_izq.Add(wx.StaticText(self, label="Hora Turno:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.combo_turno = wx.ComboBox(
            self,
            choices=[
                "Mañana (08:00 - 14:00)",
                "Tarde (14:00 - 20:00)",
                "Noche (20:00 - 08:00)",
                "24 Horas",
            ],
        )
        grid_izq.Add(self.combo_turno, flag=wx.EXPAND)

        """8. Tipo Contrato"""
        grid_der.Add(wx.StaticText(self, label="Tipo Contrato:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_contrato = wx.Choice(
            self, choices=["Planta", "Contrata", "Honorarios", "Residente"]
        )
        self.choice_contrato.SetSelection(0)
        grid_der.Add(self.choice_contrato, flag=wx.EXPAND)

        """9. Disponibilidad"""
        grid_der.Add(wx.StaticText(self, label="Disponibilidad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_disponibilidad = wx.Choice(
            self,
            choices=[
                "Disponible",
                "En Turno",
                "Vacaciones",
                "Licencia Médica",
                "Modificar Disponibilidad",
            ],
        )
        self.choice_disponibilidad.SetSelection(0)
        grid_der.Add(self.choice_disponibilidad, flag=wx.EXPAND)

        """10. Correo"""
        grid_der.Add(wx.StaticText(self, label="Correo:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_correo = wx.TextCtrl(self)
        grid_der.Add(self.txt_correo, flag=wx.EXPAND)

        """11. Departamento de Servicio"""
        grid_der.Add(
            wx.StaticText(self, label="Departamento de Servicio:"), flag=wx.ALIGN_CENTER_VERTICAL
        )
        self.combo_depto = wx.ComboBox(
            self,
            choices=[
                "Urgencias",
                "Consulta Externa",
                "Unidad de Paciente Crítico",
                "Pabellón Quirúrgico",
                "Laboratorio",
            ],
        )
        grid_der.Add(self.combo_depto, flag=wx.EXPAND)

        """12. Gestionar Paciente"""
        grid_der.Add(wx.StaticText(self, label="Gestionar Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_gestionar_paciente = wx.Choice(
            self,
            choices=[
                "Atendido - Sin cambio de prioridad",
                "Atendido - Prioridad cambiada",
                "No Atendido - En espera",
                "No Atendido - Prioridad cambiada",
            ],
        )
        self.choice_gestionar_paciente.SetSelection(0)
        grid_der.Add(self.choice_gestionar_paciente, flag=wx.EXPAND)

        """13. Acciones de Paciente: Crear, Modificar y Eliminar (con WrapSizer para no aplastarse)"""
        grid_der.Add(wx.StaticText(self, label="Acciones Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        acciones_sizer = wx.WrapSizer(wx.HORIZONTAL)

        self.btn_crear_paciente = wx.Button(self, label="Crear Paciente", size=(115, -1))
        self.btn_crear_paciente.Bind(
            wx.EVT_BUTTON, lambda e: self.on_accion_paciente("crear")
        )
        acciones_sizer.Add(self.btn_crear_paciente, flag=wx.RIGHT | wx.BOTTOM, border=6)

        self.btn_modificar_paciente = wx.Button(self, label="Modificar Paciente", size=(125, -1))
        self.btn_modificar_paciente.Bind(
            wx.EVT_BUTTON, lambda e: self.on_accion_paciente("modificar")
        )
        acciones_sizer.Add(self.btn_modificar_paciente, flag=wx.RIGHT | wx.BOTTOM, border=6)

        self.btn_eliminar_paciente = wx.Button(self, label="Eliminar Paciente", size=(120, -1))
        self.btn_eliminar_paciente.Bind(
            wx.EVT_BUTTON, lambda e: self.on_accion_paciente("eliminar")
        )
        acciones_sizer.Add(self.btn_eliminar_paciente, flag=wx.BOTTOM, border=6)

        grid_der.Add(acciones_sizer, flag=wx.EXPAND)

        columnas_sizer.Add(grid_izq, proportion=1, flag=wx.EXPAND | wx.RIGHT, border=20)
        columnas_sizer.Add(grid_der, proportion=1, flag=wx.EXPAND | wx.LEFT, border=20)

        main_sizer.Add(columnas_sizer, proportion=0, flag=wx.ALL | wx.EXPAND, border=20)

        """Botón Guardar Registro"""
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.btn_guardar = wx.Button(self, label="Guardar Registro", size=(160, 34))
        self.btn_guardar.Bind(wx.EVT_BUTTON, self.on_guardar)
        btn_sizer.Add(self.btn_guardar)

        main_sizer.Add(btn_sizer, flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM, border=10)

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
        super(FormularioMedicoFrame, self).__init__(parent, title=title, size=(1060, 650))
        self.SetMinSize((760, 580))

        self.panel = wx.Panel(self)
        self.main_sizer = wx.BoxSizer(wx.VERTICAL)

        """Barra superior completa estilo ULagos"""
        nav_panel = wx.Panel(self.panel)
        nav_panel.SetBackgroundColour(wx.Colour(0, 86, 179))
        nav_sizer = wx.BoxSizer(wx.HORIZONTAL)

        self.botones_nav = {}
        secciones = ["Paciente", "Médico", "Atención", "Diagnóstico", "Institución"]
        for sec in secciones:
            btn_nav = wx.Button(nav_panel, label=sec, style=wx.BORDER_NONE)
            font_nav = btn_nav.GetFont()
            font_nav.SetWeight(wx.FONTWEIGHT_BOLD)
            btn_nav.SetFont(font_nav)
            btn_nav.Bind(wx.EVT_BUTTON, lambda evt, s=sec: self.mostrar_seccion(s))
            nav_sizer.Add(btn_nav, proportion=1, flag=wx.EXPAND)
            self.botones_nav[sec] = btn_nav

        nav_panel.SetSizer(nav_sizer)
        self.main_sizer.Add(nav_panel, flag=wx.EXPAND)

        """Contenedor dinámico para las 5 secciones"""
        self.contenedor_sizer = wx.BoxSizer(wx.VERTICAL)
        self.main_sizer.Add(self.contenedor_sizer, proportion=1, flag=wx.EXPAND)

        self.paneles_secciones = {
            "Médico": PanelSeccionMedico(self.panel),
            # Aquí se irán agregando los paneles reales cuando me pases sus códigos:
            # "Paciente": PanelSeccionPaciente(self.panel),
            # "Atención": PanelSeccionAtencion(self.panel),
            # "Diagnóstico": PanelSeccionDiagnostico(self.panel),
            # "Institución": PanelSeccionInstitucion(self.panel),
        }

        for nombre, p in self.paneles_secciones.items():
            self.contenedor_sizer.Add(p, proportion=1, flag=wx.EXPAND)
            p.Hide()

        """Pie con los integrantes bien distribuido"""
        footer_box = wx.BoxSizer(wx.VERTICAL)

        lbl_titulo_int = wx.StaticText(self.panel, label="Integrantes")
        font_tit_int = lbl_titulo_int.GetFont()
        font_tit_int.SetPointSize(11)
        font_tit_int.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_titulo_int.SetFont(font_tit_int)
        footer_box.Add(lbl_titulo_int, flag=wx.ALIGN_CENTER | wx.BOTTOM, border=4)

        lbl_integrantes = wx.StaticText(
            self.panel,
            label="Felipe Levicán  •  Luis Bravo  •  Matias Villacura  •  Germán Cortés",
        )
        font_int = lbl_integrantes.GetFont()
        font_int.SetPointSize(10)
        lbl_integrantes.SetFont(font_int)
        footer_box.Add(lbl_integrantes, flag=wx.ALIGN_CENTER)

        self.main_sizer.Add(footer_box, flag=wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, border=16)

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