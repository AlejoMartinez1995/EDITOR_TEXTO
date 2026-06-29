'''Crea una interfaz gráfica de usuario (GUI) para simular nuestro propio editor de texto. Este
ejemplo también utiliza componentes estándar de GUI, incluyendo etiquetas, botones y
campos de entrada.
Puedes añadir la capacidad de abrir y guardar archivos, al igual que un editor de texto real.'''

import tkinter as tk
from tkinter import filedialog

class TextEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Texto")
        
        # Crea area de texto
        self.text_area = tk.Text(self.root, wrap='word')
        self.text_area.pack(expand=True, fill='both')

        # Crea barra de menu
        self.menu = tk.Menu(self.root)
        self.root.config(menu=self.menu)

        # Opciones de menu
        file_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Abrir", command=self.open_file)
        file_menu.add_command(label="Guardar", command=self.save_file)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.root.quit)

    def open_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Archivos de texto", "*.txt")])
        if file_path:
            with open(file_path, 'r', encoding= 'utf-8') as file:
                content =file.read()
                self.text_area.delete(1.0, tk.END) # limpia area de texto
                self.text_area.insert(tk.END, content) # inserta contenido del archivo

    def save_file(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Archivos de texto", "*.txt")])
        if file_path:
            with open(file_path, 'w', encoding= 'utf-8') as file:
                content = self.text_area.get(1.0, tk.END) # obtiene contenido del area de texto
                file.write(content) # guarda contenido en el archivo

if __name__ == "__main__":
    root = tk.Tk()
    editor = TextEditor(root)
    root.mainloop()