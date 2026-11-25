import wx
import os
import winsound

class MiAplicacion(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Mi Aplicación wxPython", size=(500, 600))
        
        panel = wx.Panel(self)
        
        carpeta = os.path.dirname(os.path.abspath(__file__))
        
        img_path = os.path.join(carpeta, "Miku.jpg")
        if os.path.exists(img_path):
            image = wx.Image(img_path, wx.BITMAP_TYPE_ANY)
            image = image.Scale(500, 500, wx.IMAGE_QUALITY_HIGH)
            self.bitmap = wx.Bitmap(image)
            self.img_ctrl = wx.StaticBitmap(panel, bitmap=self.bitmap, pos=(0, 0))

        self.audio_path = os.path.join(carpeta, "Warmness On The Soul.wav")

        self.Bind(wx.EVT_CHAR_HOOK, self.on_key_down)

        self.Centre()
        self.Show()

    def on_key_down(self, event):
        if event.GetKeyCode() == wx.WXK_SPACE:
            if os.path.exists(self.audio_path):
                winsound.PlaySound(self.audio_path, winsound.SND_ASYNC | winsound.SND_FILENAME)
        
        event.Skip()

if __name__ == '__main__':
    app = wx.App()
    MiAplicacion()
    app.MainLoop()