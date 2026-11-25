import wx
import re

class DialogoCrearPaciente(wx.Dialog):
    def __init__(self, parent):
        super(DialogoCrearPaciente, self).__init__(parent, title="Registrar Nuevo Paciente", size=(450, 400))
        
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        grid = wx.FlexGridSizer(rows=5, cols=2, hgap=10, vgap=10)
        grid.AddGrowableCol(1, proportion=1)
        
        grid.Add(wx.StaticText(panel, label="Nombre Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_nombre_p = wx.TextCtrl(panel)
        grid.Add(self.txt_nombre_p, flag=wx.EXPAND)
        
        grid.Add(wx.StaticText(panel, label="RUT Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_rut_p = wx.TextCtrl(panel)
        grid.Add(self.txt_rut_p, flag=wx.EXPAND)
        
        grid.Add(wx.StaticText(panel, label="Edad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_edad_p = wx.TextCtrl(panel)
        grid.Add(self.txt_edad_p, flag=wx.EXPAND)
        
        grid.Add(wx.StaticText(panel, label="Prioridad Inicial:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_prioridad_p = wx.Choice(panel, choices=["Rutina", "Prioritario", "Urgencia"])
        self.choice_prioridad_p.SetSelection(0)
        grid.Add(self.choice_prioridad_p, flag=wx.EXPAND)
        
        grid.Add(wx.StaticText(panel, label="Motivo de Consulta:"), flag=wx.ALIGN_TOP)
        self.txt_motivo_p = wx.TextCtrl(panel, style=wx.TE_MULTILINE, size=(-1, 60))
        grid.Add(self.txt_motivo_p, flag=wx.EXPAND)
        
        sizer.Add(grid, proportion=1, flag=wx.ALL | wx.EXPAND, border=15)
        
        btn_box = wx.BoxSizer(wx.HORIZONTAL)
        btn_guardar = wx.Button(panel, label="Guardar Paciente")
        btn_guardar.Bind(wx.EVT_BUTTON, self.on_guardar_paciente)
        btn_box.Add(btn_guardar, flag=wx.RIGHT, border=10)
        
        btn_cancelar = wx.Button(panel, label="Cancelar")
        btn_cancelar.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        btn_box.Add(btn_cancelar)
        
        sizer.Add(btn_box, flag=wx.ALIGN_CENTER | wx.BOTTOM, border=15)
        panel.SetSizer(sizer)
        self.Centre()

    def on_guardar_paciente(self, event):
        nombre = self.txt_nombre_p.GetValue().strip()
        rut = self.txt_rut_p.GetValue().strip()
        if not nombre or not rut:
            wx.MessageBox("Debe completar al menos el Nombre y el RUT del paciente.", "Advertencia", wx.OK | wx.ICON_WARNING)
            return
        wx.MessageBox(f"Paciente {nombre} registrado correctamente.", "Éxito", wx.OK | wx.ICON_INFORMATION)
        self.Close()


class FormularioMedicoFrame(wx.Frame):
    def __init__(self, parent, title):
        super(FormularioMedicoFrame, self).__init__(parent, title=title, size=(750, 620))
        
        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        titulo = wx.StaticText(panel, label="Registro del Médico")
        font_titulo = titulo.GetFont()
        font_titulo.SetPointSize(14)
        font_titulo.SetWeight(wx.FONTWEIGHT_BOLD)
        titulo.SetFont(font_titulo)
        main_sizer.Add(titulo, flag=wx.ALL | wx.ALIGN_CENTER, border=15)
        
        grid_sizer = wx.FlexGridSizer(rows=13, cols=2, hgap=10, vgap=10)
        grid_sizer.AddGrowableCol(1, proportion=1)
        
        """1. Nombre"""
        grid_sizer.Add(wx.StaticText(panel, label="Nombre Completo:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_nombre = wx.TextCtrl(panel)
        grid_sizer.Add(self.txt_nombre, flag=wx.EXPAND)
        
        """2. RUT"""
        grid_sizer.Add(wx.StaticText(panel, label="RUT:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_rut = wx.TextCtrl(panel)
        self.txt_rut.Bind(wx.EVT_TEXT, self.on_formatear_rut)
        grid_sizer.Add(self.txt_rut, flag=wx.EXPAND)
        
        """3. Edad"""
        grid_sizer.Add(wx.StaticText(panel, label="Edad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_edad = wx.TextCtrl(panel)
        grid_sizer.Add(self.txt_edad, flag=wx.EXPAND)
        
        """4. Género"""
        grid_sizer.Add(wx.StaticText(panel, label="Género:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_genero = wx.Choice(panel, choices=["Masculino", "Femenino"])
        self.choice_genero.SetSelection(0)
        grid_sizer.Add(self.choice_genero, flag=wx.EXPAND)
        
        """5. Especialidad"""
        grid_sizer.Add(wx.StaticText(panel, label="Especialidad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.lista_especialidades = [
            "Medicina General", "Cardiología", "Pediatría", "Traumatología", 
            "Neurología", "Dermatología", "Psiquiatría", "Oftalmología", 
            "Otorrinolaringología", "Ginecología y Obstetricia", "Urología", 
            "Cirugía General", "Endocrinología", "Gastroenterología", 
            "Nefrología", "Oncología", "Reumatología", "Geriatría", 
            "Infectología", "Medicina Intensiva", "Anestesiología"
        ]
        self.combo_especialidad = wx.ComboBox(panel, choices=self.lista_especialidades, style=wx.CB_DROPDOWN)
        self.combo_especialidad.Bind(wx.EVT_TEXT, self.on_texto_especialidad)
        grid_sizer.Add(self.combo_especialidad, flag=wx.EXPAND)

        """6. Sub Especialidad"""
        grid_sizer.Add(wx.StaticText(panel, label="Sub Especialidad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_sub_especialidad = wx.TextCtrl(panel)
        grid_sizer.Add(self.txt_sub_especialidad, flag=wx.EXPAND)

        """7. Hora Turno"""
        grid_sizer.Add(wx.StaticText(panel, label="Hora Turno:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.combo_turno = wx.ComboBox(panel, choices=["Mañana (08:00 - 14:00)", "Tarde (14:00 - 20:00)", "Noche (20:00 - 08:00)", "24 Horas"])
        grid_sizer.Add(self.combo_turno, flag=wx.EXPAND)

        """8. Tipo Contrato"""
        grid_sizer.Add(wx.StaticText(panel, label="Tipo Contrato:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_contrato = wx.Choice(panel, choices=["Planta", "Contrata", "Honorarios", "Residente"])
        self.choice_contrato.SetSelection(0)
        grid_sizer.Add(self.choice_contrato, flag=wx.EXPAND)

        """9. Disponibilidad (Modificado con Modificar Disponibilidad)"""
        grid_sizer.Add(wx.StaticText(panel, label="Disponibilidad:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_disponibilidad = wx.Choice(panel, choices=["Disponible", "En Turno", "Vacaciones", "Licencia Médica", "Modificar Disponibilidad"])
        self.choice_disponibilidad.SetSelection(0)
        grid_sizer.Add(self.choice_disponibilidad, flag=wx.EXPAND)

        """10. Correo"""
        grid_sizer.Add(wx.StaticText(panel, label="Correo Electrónico:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.txt_correo = wx.TextCtrl(panel)
        grid_sizer.Add(self.txt_correo, flag=wx.EXPAND)

        """11. Departamento de Servicio"""
        grid_sizer.Add(wx.StaticText(panel, label="Departamento de Servicio:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.combo_depto = wx.ComboBox(panel, choices=["Urgencias", "Consulta Externa", "Unidad de Paciente Crítico", "Pabellón Quirúrgico", "Laboratorio"])
        grid_sizer.Add(self.combo_depto, flag=wx.EXPAND)

        """12. Gestionar Paciente (Atendido/No atendido y cambio de prioridad)"""
        grid_sizer.Add(wx.StaticText(panel, label="Gestionar Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.choice_gestionar_paciente = wx.Choice(panel, choices=[
            "Atendido - Sin cambio de prioridad", 
            "Atendido - Prioridad cambiada", 
            "No Atendido - En espera", 
            "No Atendido - Derivado"
        ])
        self.choice_gestionar_paciente.SetSelection(0)
        grid_sizer.Add(self.choice_gestionar_paciente, flag=wx.EXPAND)

        """13. Crear Paciente (Botón interactivo para agregar datos)"""
        grid_sizer.Add(wx.StaticText(panel, label="Crear Paciente:"), flag=wx.ALIGN_CENTER_VERTICAL)
        self.btn_crear_paciente = wx.Button(panel, label="Abrir Formulario de Paciente")
        self.btn_crear_paciente.Bind(wx.EVT_BUTTON, self.on_abrir_crear_paciente)
        grid_sizer.Add(self.btn_crear_paciente, flag=wx.EXPAND)
        
        main_sizer.Add(grid_sizer, proportion=0, flag=wx.ALL | wx.EXPAND, border=20)
        
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        self.btn_guardar = wx.Button(panel, label="Guardar Registro")
        self.btn_guardar.Bind(wx.EVT_BUTTON, self.on_guardar)
        btn_sizer.Add(self.btn_guardar, flag=wx.RIGHT, border=10)
        
        self.btn_limpiar = wx.Button(panel, label="Limpiar Campos")
        self.btn_limpiar.Bind(wx.EVT_BUTTON, self.on_limpiar)
        btn_sizer.Add(self.btn_limpiar)
        
        main_sizer.Add(btn_sizer, flag=wx.ALIGN_CENTER | wx.BOTTOM, border=15)
        
        panel.SetSizer(main_sizer)
        main_sizer.Fit(self)
        self.Centre()

    def on_abrir_crear_paciente(self, event):
        dialogo = DialogoCrearPaciente(self)
        dialogo.ShowModal()
        dialogo.Destroy()

    def on_formatear_rut(self, event):
        txt_ctrl = self.txt_rut
        val = txt_ctrl.GetValue()
        
        cuerpo_limpio = "".join(c for c in val if c.isalnum()).upper()
        if not cuerpo_limpio:
            event.Skip()
            return
            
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
        
        rut_formateado = f"{cuerpo_fmt}-{dv}" if dv else cuerpo_fmt
        
        if txt_ctrl.GetValue() != rut_formateado:
            txt_ctrl.SetValue(rut_formateado)
            txt_ctrl.SetInsertionPoint(len(rut_formateado))
            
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

    def validar_rut_chileno(self, rut_str):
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

    def on_guardar(self, event):
        nombre = self.txt_nombre.GetValue().strip()
        rut = self.txt_rut.GetValue().strip()
        edad_str = self.txt_edad.GetValue().strip()
        
        if not nombre or not all(c.isalpha() or c.isspace() for c in nombre):
            wx.MessageBox("El nombre completo debe contener únicamente letras y espacios válidos.", "Error de Validación", wx.OK | wx.ICON_ERROR)
            return
            
        if not self.validar_rut_chileno(rut):
            wx.MessageBox("El RUT ingresado no es válido o está incompleto (Formato requerido: XX.XXX.XXX-X).", "Error de Validación", wx.OK | wx.ICON_ERROR)
            return
            
        try:
            edad = int(edad_str)
            if edad < 18:
                wx.MessageBox("La edad del médico debe ser de al menos 18 años.", "Error de Validación", wx.OK | wx.ICON_ERROR)
                return
        except ValueError:
            wx.MessageBox("Por favor, ingrese un número entero válido para la edad.", "Error de Validación", wx.OK | wx.ICON_ERROR)
            return
            
        wx.MessageBox(f"Registro del médico {nombre} (RUT: {rut}) guardado exitosamente.", "Éxito", wx.OK | wx.ICON_INFORMATION)

    def on_limpiar(self, event):
        self.txt_nombre.Clear()
        self.txt_rut.Clear()
        self.txt_edad.Clear()
        self.choice_genero.SetSelection(0)
        self.combo_especialidad.SetValue("")
        self.txt_sub_especialidad.Clear()
        self.combo_turno.SetValue("")
        self.choice_contrato.SetSelection(0)
        self.choice_disponibilidad.SetSelection(0)
        self.txt_correo.Clear()
        self.combo_depto.SetValue("")
        self.choice_gestionar_paciente.SetSelection(0)

if __name__ == '__main__':
    app = wx.App()
    frame = FormularioMedicoFrame(None, title="Sistema de Gestión Hospitalaria - Registro del Médico")
    frame.Show()
    app.MainLoop()