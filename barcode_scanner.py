import cv2
import numpy as np
from pyzbar.pyzbar import decode
import threading
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

class BarcodeScanner:
    def __init__(self, callback):
        self.callback = callback
        self.scanning = False
        self.camera = None
        self.janela = None
        self.video_label = None
    
    def iniciar(self):
        self.scanning = True
        self.camera = cv2.VideoCapture(0)
        
        self.janela = tk.Toplevel()
        self.janela.title("Scanner de Codigo de Barras")
        self.janela.geometry("640x520")
        
        self.video_label = ttk.Label(self.janela)
        self.video_label.pack()
        
        btn_fechar = ttk.Button(self.janela, text="Fechar", command=self.fechar)
        btn_fechar.pack(pady=10)
        
        self.atualizar_video()
    
    def atualizar_video(self):
        if not self.scanning:
            return
        
        ret, frame = self.camera.read()
        if ret:
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            codigos = decode(rgb_frame)
            for codigo in codigos:
                codigo_str = codigo.data.decode('utf-8')
                self.callback(codigo_str)
                self.fechar()
                return
            
            img = Image.fromarray(rgb_frame)
            imgtk = ImageTk.PhotoImage(image=img)
            
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
        
        self.janela.after(10, self.atualizar_video)
    
    def fechar(self):
        self.scanning = False
        if self.camera:
            self.camera.release()
        if self.janela:
            self.janela.destroy()