import wx


class HolaMundoFrame(wx.Frame):
    def __init__(self):
        super().__init__(parent=None, title="Hola Mundo - wxPython", size=(360, 180))
        self.Center()

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        texto = wx.StaticText(panel, label="¡Hola, Mundo!")
        fuente = texto.GetFont()
        fuente.PointSize += 6
        fuente = fuente.Bold()
        texto.SetFont(fuente)

        sizer.AddStretchSpacer()
        sizer.Add(texto, flag=wx.ALIGN_CENTER)
        sizer.AddStretchSpacer()

        panel.SetSizer(sizer)
        self.Show()


if __name__ == "__main__":
    app = wx.App(False)
    frame = HolaMundoFrame()
    app.MainLoop()