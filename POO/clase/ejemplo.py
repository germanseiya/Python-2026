import wx

def on_key_down(self, event):
    if event.GetKeyCode() == wx.WXK_ESCAPE:
        self.Close()
    event.Skip() # Propaga el evento si es necesario

# Vincular evento globalmente en la ventana y panel
self.Bind(wx.EVT_CHAR_HOOK, self.on_key_down)


if __name__ == '__main__':
    app = wx.App()
    MiAplicacion()
    app.MainLoop()
