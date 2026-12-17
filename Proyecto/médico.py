import wx
import re
import unicodedata


def msg(texto, titulo="Error de Validación", icono=wx.ICON_ERROR):
    wx.MessageBox(texto, titulo, wx.OK | icono)


def formatear_rut_texto(val: str) -> str:
    limpio = "".join(c for c in val if c.isalnum() or c == "-").upper()
    if not limpio:
        return ""
    if "-" in limpio:
        cuerpo, dv = limpio.rsplit("-", 1)
        cuerpo = "".join(c for c in cuerpo if c.isalnum())
        dv = "".join(c for c in dv if c.isalnum())
    else:
        cuerpo, dv = "".join(c for c in limpio if c.isalnum()), ""
    if not cuerpo:
        return ""
    r = len(cuerpo) % 3 or 3
    cuerpo_fmt = cuerpo[:r] + "".join("." + cuerpo[i:i + 3] for i in range(r, len(cuerpo), 3))
    return f"{cuerpo_fmt}-{dv}" if (dv or "-" in limpio) else cuerpo_fmt


def validar_rut_chileno(rut_str: str) -> bool:
    if not re.match(r"^\d{1,3}(?:\.\d{3})*-[0-9kK]$", rut_str):
        return False
    cuerpo, dv = rut_str.replace(".", "").upper().split("-")
    if not cuerpo.isdigit() or not (1 <= int(cuerpo) <= 99999999):
        return False
    if len(cuerpo) > 1 and cuerpo.startswith("0"):
        return False
    suma = sum(int(d) * (2 + i % 6) for i, d in enumerate(reversed(cuerpo)))
    esp = 11 - (suma % 11)
    return dv == ("0" if esp == 11 else "K" if esp == 10 else str(esp))


def formatear_y_validar_rut(rut_str: str):
    rut_fmt = formatear_rut_texto(rut_str)
    return rut_fmt, validar_rut_chileno(rut_fmt)


def normalizar_texto(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c)).strip().lower()


def filtrar_texto_preservando_cursor(ctrl, permitidos, max_len=None):
    val, pos = ctrl.GetValue(), ctrl.GetInsertionPoint()
    filtrado = "".join(c for c in val if permitidos(c))
    if max_len:
        filtrado = filtrado[:max_len]
    if val != filtrado:
        nueva_pos = sum(1 for c in val[:pos] if permitidos(c))
        if max_len:
            nueva_pos = min(nueva_pos, len(filtrado))
        ctrl.ChangeValue(filtrado)
        ctrl.SetInsertionPoint(min(nueva_pos, len(filtrado)))


def validar_nombre_persona(nombre: str) -> bool:
    validos = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZáéíóúÁÉÍÓÚñÑüÜ '-.")
    return bool(nombre) and any(c.isalpha() for c in nombre) and all(c in validos for c in nombre)


def validar_correo(correo: str):
    correo = correo.strip().lower()
    if not correo:
        return False, "Ingresa un correo que termine en @gmail.com o @hotmail.com.", ""
    if "@" not in correo:
        return False, "El correo debe incluir @gmail.com o @hotmail.com.", correo
    usuario, dominio = correo.rsplit("@", 1)
    if dominio not in ("gmail.com", "hotmail.com"):
        return False, "Solo se aceptan dominios @gmail.com o @hotmail.com.", correo
    base, _, alias = usuario.partition("+")
    if alias and not re.match(r"^[a-z0-9]+$", alias):
        return False, "Después de '+' solo puedes usar letras y números.", correo
    patron = r"^[a-z0-9.]+$" if dominio == "gmail.com" else r"^[a-z0-9._-]+$"
    if not re.match(patron, base):
        return False, f"Caracteres inválidos antes de @{dominio}.", correo
    if not (3 <= len(base) <= 30):
        return False, "El correo debe tener entre 3 y 30 caracteres antes del @.", correo
    if base[0] in "._-" or base[-1] in "._-" or ".." in base:
        return False, "El correo no puede empezar/terminar con signo ni tener '..'.", correo
    return True, "", correo


class DialogoPaciente(wx.Dialog):
    def __init__(self, parent, modo="crear", registro_pacientes=None):
        titulos = {"crear": "Crear Paciente", "modificar": "Modificar Paciente", "eliminar": "Eliminar Paciente"}
        super().__init__(parent, title=titulos.get(modo, "Gestión de Paciente"), size=(480, 400))
        self.modo = modo
        self.registro_pacientes = registro_pacientes if registro_pacientes is not None else []

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        grid = wx.FlexGridSizer(rows=5 if modo != "crear" else 4, cols=2, hgap=12, vgap=12)
        grid.AddGrowableCol(1, proportion=1)

        def fila(texto, ctrl, flag=wx.ALIGN_CENTER_VERTICAL):
            grid.Add(wx.StaticText(panel, label=texto), flag=flag)
            grid.Add(ctrl, flag=wx.EXPAND)

        if modo != "crear":
            self.choice_paciente = wx.Choice(panel, choices=[f"{p[0]} - {p[1]}" for p in self.registro_pacientes], size=(-1, 30))
            if self.registro_pacientes:
                self.choice_paciente.SetSelection(0)
            self.choice_paciente.Bind(wx.EVT_CHOICE, self.on_seleccionar_paciente)
            fila("Seleccionar Paciente:", self.choice_paciente)

        self.txt_rut = wx.TextCtrl(panel, size=(-1, 30))
        self.txt_rut.SetHint("12.345.678-5")
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_rut_texto)
        self.txt_rut.Bind(wx.EVT_KILL_FOCUS, self.on_rut_blur)
        fila("RUT Paciente:", self.txt_rut)

        self.txt_nombre = wx.TextCtrl(panel, size=(-1, 30))
        fila("Nombre Paciente:", self.txt_nombre)

        self.choice_prioridad = wx.Choice(panel, choices=["Rutina", "Prioritario", "Urgencia"], size=(-1, 30))
        self.choice_prioridad.SetSelection(0)
        fila("Prioridad:", self.choice_prioridad)

        self.txt_motivo = wx.TextCtrl(panel, style=wx.TE_MULTILINE, size=(-1, 70))
        fila("Estado / Motivo:", self.txt_motivo, flag=wx.ALIGN_TOP)

        if modo != "crear":
            self.txt_rut.Disable()
        if modo == "eliminar":
            for w in (self.txt_nombre, self.choice_prioridad, self.txt_motivo):
                w.Disable()
        if modo != "crear" and self.registro_pacientes:
            self._cargar_paciente_seleccionado()

        main_sizer.Add(grid, proportion=1, flag=wx.ALL | wx.EXPAND, border=16)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        etiqueta = {"crear": "Confirmar Creación", "modificar": "Confirmar Modificación", "eliminar": "Eliminar"}.get(modo, "Aceptar")
        btn_ok = wx.Button(panel, label=etiqueta, size=(-1, 32))
        btn_ok.Bind(wx.EVT_BUTTON, self.on_confirmar)
        btn_ok.SetDefault()
        btn_sizer.Add(btn_ok, flag=wx.RIGHT, border=10)
        btn_cancel = wx.Button(panel, label="Cancelar", size=(-1, 32))
        btn_cancel.Bind(wx.EVT_BUTTON, lambda e: self.EndModal(wx.ID_CANCEL))
        btn_sizer.Add(btn_cancel)
        main_sizer.Add(btn_sizer, flag=wx.ALIGN_CENTER | wx.BOTTOM, border=16)
        panel.SetSizer(main_sizer)
        self.Centre()

    def _cargar_paciente_seleccionado(self):
        idx = self.choice_paciente.GetSelection()
        if idx == wx.NOT_FOUND:
            return
        rut, nombre, prioridad, motivo = self.registro_pacientes[idx]
        self.txt_rut.ChangeValue(rut)
        self.txt_nombre.ChangeValue(nombre)
        self.choice_prioridad.SetStringSelection(prioridad)
        self.txt_motivo.ChangeValue(motivo)

    def on_seleccionar_paciente(self, event):
        self._cargar_paciente_seleccionado()
        event.Skip()

    def _buscar_indice_paciente(self, rut):
        return next((i for i, p in enumerate(self.registro_pacientes) if p[0] == rut), -1)

    def on_rut_texto(self, event):
        filtrar_texto_preservando_cursor(self.txt_rut, lambda c: c in "0123456789kK.-")
        event.Skip()

    def on_rut_blur(self, event):
        val = self.txt_rut.GetValue()
        rut_fmt = formatear_rut_texto(val)
        if val != rut_fmt:
            self.txt_rut.ChangeValue(rut_fmt)
            self.txt_rut.SetInsertionPoint(len(rut_fmt))
        event.Skip()

    def on_confirmar(self, event):
        rut, es_valido = formatear_y_validar_rut(self.txt_rut.GetValue().strip())
        self.txt_rut.ChangeValue(rut)
        if not es_valido:
            return msg("El RUT del paciente no es válido o está incompleto.\nEjemplo: 12.345.678-5")

        idx = self._buscar_indice_paciente(rut)
        if self.modo == "crear":
            if idx != -1:
                return msg(f"Ya existe un paciente con el RUT {rut}.", "RUT Duplicado", wx.ICON_WARNING)
        elif idx == -1:
            return msg(f"No existe un paciente con el RUT {rut} para {self.modo}.")

        if self.modo != "eliminar":
            nombre = self.txt_nombre.GetValue().strip()
            if not validar_nombre_persona(nombre):
                return msg("El nombre del paciente debe contener al menos una letra y solo puede usar letras, espacios, guiones o apóstrofos.")
        else:
            nombre = ""

        if self.modo == "crear":
            self.registro_pacientes.append((rut, nombre, self.choice_prioridad.GetStringSelection(), self.txt_motivo.GetValue().strip()))
            msg(f"Confirmación: Paciente '{nombre}' (RUT: {rut}) creado correctamente.", "Paciente Creado", wx.ICON_INFORMATION)
        elif self.modo == "modificar":
            self.registro_pacientes[idx] = (rut, nombre, self.choice_prioridad.GetStringSelection(), self.txt_motivo.GetValue().strip())
            msg(f"Confirmación: Datos del paciente '{nombre}' (RUT: {rut}) modificados correctamente.", "Paciente Modificado", wx.ICON_INFORMATION)
        else:
            if wx.MessageBox(f"¿Seguro que deseas eliminar al paciente con RUT {rut}?", "Confirmar Eliminación", wx.YES_NO | wx.ICON_QUESTION) != wx.YES:
                return
            self.registro_pacientes.pop(idx)
            msg(f"Confirmación: Paciente con RUT {rut} eliminado correctamente.", "Paciente Eliminado", wx.ICON_INFORMATION)
        self.EndModal(wx.ID_OK)


class PanelSeccionMedico(wx.Panel):
    def __init__(self, parent, registro_medicos=None, registro_pacientes=None):
        super().__init__(parent)
        self.registro_medicos = registro_medicos if registro_medicos is not None else []
        self.registro_pacientes = registro_pacientes if registro_pacientes is not None else []
        self._borrando_especialidad = False

        main_sizer = wx.BoxSizer(wx.VERTICAL)
        titulo = wx.StaticText(self, label="Registro del Médico")
        font_titulo = titulo.GetFont()
        font_titulo.SetPointSize(16)
        font_titulo.SetWeight(wx.FONTWEIGHT_BOLD)
        titulo.SetFont(font_titulo)
        main_sizer.Add(titulo, flag=wx.TOP | wx.BOTTOM | wx.ALIGN_CENTER, border=10)

        columnas_sizer = wx.BoxSizer(wx.HORIZONTAL)
        grid_izq = wx.FlexGridSizer(rows=7, cols=2, hgap=14, vgap=10)
        grid_izq.AddGrowableCol(1, proportion=1)
        columna_der_sizer = wx.BoxSizer(wx.VERTICAL)
        grid_der = wx.FlexGridSizer(rows=6, cols=2, hgap=14, vgap=10)
        grid_der.AddGrowableCol(1, proportion=1)

        alto = self.FromDIP(28)
        font_lbl = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)

        def entry():
            return wx.TextCtrl(self, size=(-1, alto))

        def choice(opts):
            c = wx.Choice(self, choices=opts, size=(-1, alto))
            c.SetSelection(0)
            return c

        def combo(opts, readonly=False):
            c = wx.ComboBox(self, choices=opts, style=wx.CB_READONLY if readonly else wx.CB_DROPDOWN, size=(-1, alto))
            if readonly:
                c.SetSelection(0)
            return c

        def fila(grid, texto, ctrl):
            lbl = wx.StaticText(self, label=texto)
            lbl.SetFont(font_lbl)
            grid.Add(lbl, flag=wx.ALIGN_CENTER_VERTICAL)
            grid.Add(ctrl, flag=wx.EXPAND)

        self.txt_nombre = entry()
        fila(grid_izq, "Nombre Completo:", self.txt_nombre)

        self.txt_rut = entry()
        self.txt_rut.SetHint("12.345.678-5")
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_rut_texto)
        self.txt_rut.Bind(wx.EVT_KILL_FOCUS, self.on_rut_blur)
        fila(grid_izq, "RUT:", self.txt_rut)

        self.txt_edad = entry()
        self.txt_edad.SetMaxLength(3)
        self.txt_edad.Bind(wx.EVT_TEXT, self.on_edad_texto)
        fila(grid_izq, "Edad:", self.txt_edad)

        self.choice_genero = choice(["Masculino", "Femenino", "Otro", "Prefiero no decirlo"])
        fila(grid_izq, "Género:", self.choice_genero)

        self.lista_especialidades = [
            "Medicina General", "Cardiología", "Pediatría", "Traumatología", "Neurología",
            "Dermatología", "Psiquiatría", "Oftalmología", "Otorrinolaringología",
            "Ginecología y Obstetricia", "Urología", "Cirugía General", "Endocrinología",
            "Gastroenterología", "Nefrología", "Oncología", "Reumatología", "Geriatría",
            "Infectología", "Medicina Intensiva", "Anestesiología",
        ]
        self.combo_especialidad = combo(self.lista_especialidades)
        self.combo_especialidad.Bind(wx.EVT_KEY_DOWN, self.on_key_down_especialidad)
        self.combo_especialidad.Bind(wx.EVT_LEFT_DOWN, self.on_mouse_down_especialidad)
        self.combo_especialidad.Bind(wx.EVT_RIGHT_DOWN, self.on_mouse_down_especialidad)
        self.combo_especialidad.Bind(wx.EVT_TEXT, self.on_texto_especialidad)
        fila(grid_izq, "Especialidad:", self.combo_especialidad)

        self.txt_sub_especialidad = entry()
        fila(grid_izq, "Sub Especialidad:", self.txt_sub_especialidad)

        self.combo_turno = combo(["Mañana (08:00 - 14:00)", "Tarde (14:00 - 20:00)", "Noche (20:00 - 08:00)", "24 Horas"], readonly=True)
        fila(grid_izq, "Hora Turno:", self.combo_turno)

        self.choice_contrato = choice(["Planta", "Contrata", "Honorarios", "Residente"])
        fila(grid_der, "Tipo Contrato:", self.choice_contrato)

        self.choice_disponibilidad = choice(["Disponible", "En Turno", "Vacaciones", "Licencia Médica"])
        fila(grid_der, "Disponibilidad:", self.choice_disponibilidad)

        lbl_correo = wx.StaticText(self, label="Correo:")
        lbl_correo.SetFont(font_lbl)
        grid_der.Add(lbl_correo, flag=wx.ALIGN_CENTER_VERTICAL)
        correo_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.txt_correo = entry()
        self.txt_correo.SetHint("ejemplo@gmail.com o @hotmail.com")
        self.txt_correo.Bind(wx.EVT_TEXT, self.on_correo_texto)
        self.txt_correo.Bind(wx.EVT_KILL_FOCUS, self.on_correo_blur)
        correo_sizer.Add(self.txt_correo, proportion=1, flag=wx.EXPAND)
        self.lbl_estado_correo = wx.StaticText(self, label="")
        font_estado = self.lbl_estado_correo.GetFont()
        font_estado.SetPointSize(9)
        font_estado.SetWeight(wx.FONTWEIGHT_BOLD)
        self.lbl_estado_correo.SetFont(font_estado)
        self.lbl_estado_correo.SetMinSize(self.FromDIP(wx.Size(72, -1)))
        correo_sizer.Add(self.lbl_estado_correo, proportion=0, flag=wx.ALIGN_CENTER_VERTICAL | wx.LEFT, border=6)
        grid_der.Add(correo_sizer, flag=wx.EXPAND)

        self.combo_depto = combo(["Urgencias", "Consulta Externa", "Unidad de Paciente Crítico", "Pabellón Quirúrgico", "Laboratorio"], readonly=True)
        fila(grid_der, "Departamento de Servicio:", self.combo_depto)

        self.choice_gestionar_paciente = choice([
            "Atendido - Sin cambio de prioridad", "Atendido - Prioridad cambiada",
            "No Atendido - En espera", "No Atendido - Prioridad cambiada",
        ])
        fila(grid_der, "Gestionar Paciente:", self.choice_gestionar_paciente)

        lbl_acc = wx.StaticText(self, label="Acciones Paciente:")
        lbl_acc.SetFont(font_lbl)
        grid_der.Add(lbl_acc, flag=wx.ALIGN_CENTER_VERTICAL)
        acciones_sizer = wx.BoxSizer(wx.HORIZONTAL)
        for texto, modo_btn in (("Crear Paciente", "crear"), ("Modificar Paciente", "modificar"), ("Eliminar Paciente", "eliminar")):
            btn = wx.Button(self, label=texto, size=(-1, alto))
            btn.Bind(wx.EVT_BUTTON, lambda e, m=modo_btn: self.on_accion_paciente(m))
            acciones_sizer.Add(btn, proportion=1, flag=wx.RIGHT, border=5 if modo_btn != "eliminar" else 0)
        grid_der.Add(acciones_sizer, flag=wx.EXPAND)

        columna_der_sizer.Add(grid_der, flag=wx.EXPAND)
        self.btn_guardar = wx.Button(self, label="Guardar Registro (Ctrl+S)", size=(200, alto))
        self.btn_guardar.Bind(wx.EVT_BUTTON, self.on_guardar)
        columna_der_sizer.Add(self.btn_guardar, flag=wx.ALIGN_CENTER | wx.TOP, border=12)

        columnas_sizer.Add(grid_izq, proportion=1, flag=wx.EXPAND | wx.RIGHT, border=24)
        columnas_sizer.Add(columna_der_sizer, proportion=1, flag=wx.EXPAND | wx.LEFT, border=24)
        main_sizer.Add(columnas_sizer, proportion=0, flag=wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, border=16)
        self.SetSizer(main_sizer)

    def on_key_down_especialidad(self, event):
        self._borrando_especialidad = event.GetKeyCode() in (wx.WXK_BACK, wx.WXK_DELETE)
        event.Skip()

    def on_mouse_down_especialidad(self, event):
        self._borrando_especialidad = True
        event.Skip()

    def on_accion_paciente(self, modo):
        if modo != "crear" and not self.registro_pacientes:
            return msg("No hay pacientes registrados para esta acción.", "Sin pacientes", wx.ICON_INFORMATION)
        DialogoPaciente(wx.GetTopLevelParent(self), modo=modo, registro_pacientes=self.registro_pacientes).ShowModal()

    def on_rut_texto(self, event):
        filtrar_texto_preservando_cursor(self.txt_rut, lambda c: c in "0123456789kK.-")
        event.Skip()

    def on_rut_blur(self, event):
        val = self.txt_rut.GetValue()
        rut_fmt = formatear_rut_texto(val)
        if val != rut_fmt:
            self.txt_rut.ChangeValue(rut_fmt)
            self.txt_rut.SetInsertionPoint(len(rut_fmt))
        event.Skip()

    def on_edad_texto(self, event):
        filtrar_texto_preservando_cursor(self.txt_edad, lambda c: c.isdigit(), max_len=3)
        event.Skip()

    def on_texto_especialidad(self, event):
        texto = self.combo_especialidad.GetValue()
        if not self._borrando_especialidad and len(texto) >= 2 and texto not in self.lista_especialidades:
            pref = normalizar_texto(texto)
            for op in self.lista_especialidades:
                if normalizar_texto(op).startswith(pref):
                    self.combo_especialidad.ChangeValue(op)
                    self.combo_especialidad.SetInsertionPoint(len(texto))
                    self.combo_especialidad.SetSelection(len(texto), len(op))
                    break
        self._borrando_especialidad = False
        event.Skip()

    def _actualizar_indicador_correo(self):
        correo = self.txt_correo.GetValue().strip()
        if not correo:
            self.lbl_estado_correo.SetLabel("")
            self.txt_correo.SetBackgroundColour(wx.NullColour)
        else:
            ok, _, _ = validar_correo(correo)
            self.lbl_estado_correo.SetLabel("✔ Válido" if ok else "✘ Inválido")
            self.lbl_estado_correo.SetForegroundColour(wx.Colour(0, 130, 0) if ok else wx.Colour(190, 0, 0))
            self.txt_correo.SetBackgroundColour(wx.Colour(235, 250, 235) if ok else wx.Colour(255, 235, 235))
        self.txt_correo.Refresh()
        self.lbl_estado_correo.Refresh()

    def on_correo_texto(self, event):
        self._actualizar_indicador_correo()
        event.Skip()

    def on_correo_blur(self, event):
        correo = self.txt_correo.GetValue().strip()
        if correo:
            _, _, correo_norm = validar_correo(correo)
            if correo_norm and correo != correo_norm:
                self.txt_correo.ChangeValue(correo_norm)
                self._actualizar_indicador_correo()
        event.Skip()

    def _limpiar_formulario(self):
        for w in (self.txt_nombre, self.txt_rut, self.txt_edad, self.combo_especialidad, self.txt_sub_especialidad, self.txt_correo):
            w.ChangeValue("")
        for c in (self.choice_genero, self.combo_turno, self.choice_contrato, self.choice_disponibilidad, self.combo_depto, self.choice_gestionar_paciente):
            c.SetSelection(0)
        self._borrando_especialidad = False
        self._actualizar_indicador_correo()
        self.txt_nombre.SetFocus()

    def _buscar_indice_medico(self, rut):
        return next((i for i, m in enumerate(self.registro_medicos) if m[0] == rut), -1)

    def on_guardar(self, event=None):
        rut, es_valido = formatear_y_validar_rut(self.txt_rut.GetValue().strip())
        self.txt_rut.ChangeValue(rut)
        if not es_valido:
            return msg("El RUT ingresado no parece ser válido.\nEjemplo: 12.345.678-5 o 22.446.415-0.")
        if self._buscar_indice_medico(rut) != -1:
            return msg(f"Ya existe un médico registrado con el RUT {rut}.", "RUT Duplicado", wx.ICON_WARNING)

        nombre = self.txt_nombre.GetValue().strip()
        if not validar_nombre_persona(nombre):
            return msg("El nombre debe contener al menos una letra y solo puede usar letras, espacios, guiones o apóstrofos.")

        try:
            edad = int(self.txt_edad.GetValue().strip())
        except ValueError:
            return msg("Ingresa la edad como un número entero (por ejemplo, 35).")
        if not (18 <= edad <= 65):
            return msg("La edad del médico debe estar entre 18 y 65 años.")

        esp_raw = self.combo_especialidad.GetValue().strip()
        norm = normalizar_texto(esp_raw)
        especialidad = next((op for op in self.lista_especialidades if normalizar_texto(op) == norm), None)
        if not especialidad:
            return msg("Selecciona una especialidad válida de la lista.")
        self.combo_especialidad.ChangeValue(especialidad)

        turno = self.combo_turno.GetValue().strip()
        if not turno:
            return msg("Selecciona una Hora de Turno.")
        depto = self.combo_depto.GetValue().strip()
        if not depto:
            return msg("Selecciona un Departamento de Servicio.")

        ok_correo, err_correo, correo_norm = validar_correo(self.txt_correo.GetValue().strip())
        if not ok_correo:
            self.txt_correo.SetFocus()
            return msg(err_correo, "Correo inválido")
        self.txt_correo.ChangeValue(correo_norm)
        self._actualizar_indicador_correo()

        self.registro_medicos.append((
            rut, nombre, edad,
            self.choice_genero.GetStringSelection(),
            especialidad,
            self.txt_sub_especialidad.GetValue().strip(),
            turno,
            self.choice_contrato.GetStringSelection(),
            self.choice_disponibilidad.GetStringSelection(),
            correo_norm,
            depto,
            self.choice_gestionar_paciente.GetStringSelection(),
        ))
        msg(f"Confirmación: Registro del médico {nombre} (RUT: {rut}) guardado exitosamente.\nCorreo verificado: {correo_norm}", "Éxito", wx.ICON_INFORMATION)
        self._limpiar_formulario()


class FormularioMedicoFrame(wx.Frame):
    def __init__(self, parent, title):
        super().__init__(parent, title=title)
        self.SetMinSize(self.FromDIP(wx.Size(900, 480)))
        self.SetSize(self.FromDIP(wx.Size(1120, 560)))

        self.registro_medicos = []
        self.registro_pacientes = []

        self.panel = wx.Panel(self)
        self.main_sizer = wx.BoxSizer(wx.VERTICAL)

        nav_panel = wx.Panel(self.panel, size=(-1, self.FromDIP(38)))
        nav_panel.SetBackgroundColour(wx.Colour(0, 86, 179))
        nav_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.botones_nav = {}
        for sec in ["Paciente", "Médico", "Atención", "Diagnóstico", "Institución"]:
            btn_nav = wx.Button(nav_panel, label=sec, style=wx.BORDER_NONE)
            font_nav = btn_nav.GetFont()
            font_nav.SetPointSize(10)
            font_nav.SetWeight(wx.FONTWEIGHT_BOLD)
            btn_nav.SetFont(font_nav)
            btn_nav.Bind(wx.EVT_BUTTON, lambda evt, s=sec: self.mostrar_seccion(s))
            nav_sizer.Add(btn_nav, proportion=1, flag=wx.EXPAND)
            self.botones_nav[sec] = btn_nav
        nav_panel.SetSizer(nav_sizer)
        self.main_sizer.Add(nav_panel, proportion=0, flag=wx.EXPAND)

        self.contenedor_sizer = wx.BoxSizer(wx.VERTICAL)
        self.main_sizer.Add(self.contenedor_sizer, proportion=1, flag=wx.EXPAND)

        self.paneles_secciones = {
            "Médico": PanelSeccionMedico(self.panel, self.registro_medicos, self.registro_pacientes),
        }
        for p in self.paneles_secciones.values():
            self.contenedor_sizer.Add(p, proportion=1, flag=wx.EXPAND)
            p.Hide()

        self.placeholder = wx.Panel(self.panel)
        ph_sizer = wx.BoxSizer(wx.VERTICAL)
        ph_sizer.AddStretchSpacer(1)
        self.lbl_placeholder = wx.StaticText(self.placeholder, label="")
        self.lbl_placeholder.SetForegroundColour(wx.Colour(120, 120, 120))
        font_ph = self.lbl_placeholder.GetFont()
        font_ph.SetPointSize(14)
        self.lbl_placeholder.SetFont(font_ph)
        ph_sizer.Add(self.lbl_placeholder, flag=wx.ALIGN_CENTER | wx.ALL, border=40)
        ph_sizer.AddStretchSpacer(1)
        self.placeholder.SetSizer(ph_sizer)
        self.placeholder.Hide()
        self.contenedor_sizer.Add(self.placeholder, proportion=1, flag=wx.EXPAND)

        footer_panel = wx.Panel(self.panel)
        footer_panel.SetBackgroundColour(wx.Colour(0, 58, 125))
        footer_sizer = wx.BoxSizer(wx.VERTICAL)
        lbl_tit = wx.StaticText(footer_panel, label="INTEGRANTES")
        lbl_tit.SetForegroundColour(wx.Colour(190, 215, 255))
        ft = lbl_tit.GetFont()
        ft.SetPointSize(9)
        ft.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_tit.SetFont(ft)
        lbl_int = wx.StaticText(footer_panel, label="Felipe Levicán   |   Luis Bravo   |   Matias Villacura   |   Germán Cortés")
        lbl_int.SetForegroundColour(wx.Colour(255, 255, 255))
        fi = lbl_int.GetFont()
        fi.SetPointSize(11)
        fi.SetWeight(wx.FONTWEIGHT_BOLD)
        lbl_int.SetFont(fi)
        footer_sizer.Add(lbl_tit, flag=wx.ALIGN_CENTER | wx.TOP, border=6)
        footer_sizer.Add(lbl_int, flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM, border=6)
        footer_panel.SetSizer(footer_sizer)
        self.main_sizer.Add(footer_panel, proportion=0, flag=wx.EXPAND)

        self.panel.SetSizer(self.main_sizer)
        self.mostrar_seccion("Médico")
        self.Centre()
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)

    def on_char_hook(self, event):
        if event.ControlDown() and event.GetKeyCode() == ord("S"):
            p = self.paneles_secciones.get("Médico")
            if p and p.IsShown():
                p.on_guardar(event)
            return
        event.Skip()

    def _actualizar_estilo_nav(self, seccion_activa):
        for sec, btn in self.botones_nav.items():
            activo = sec == seccion_activa
            btn.SetBackgroundColour(wx.Colour(0, 58, 125) if activo else wx.Colour(0, 86, 179))
            btn.SetForegroundColour(wx.Colour(255, 255, 255) if activo else wx.Colour(235, 242, 255))
            btn.Refresh()

    def mostrar_seccion(self, seccion):
        self._actualizar_estilo_nav(seccion)
        for nombre, p in self.paneles_secciones.items():
            p.Show(nombre == seccion)
        if seccion in self.paneles_secciones:
            self.placeholder.Hide()
        else:
            self.lbl_placeholder.SetLabel(f"La sección '{seccion}' estará disponible próximamente.")
            self.placeholder.Show()
        self.panel.Layout()


if __name__ == "__main__":
    app = wx.App()
    FormularioMedicoFrame(None, title="Sistema de Gestión Hospitalaria").Show()
    app.MainLoop()