import customtkinter as ctk
from tkinter import ttk
import sys
import os
from datetime import datetime

# Asegurar que el directorio raíz del proyecto esté en el path para importaciones absolutas
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from modulos.administracion.tab_perifericos import TabPerifericos
from modulos.administracion.tab_backup import TabBackup
from modulos.administracion.tab_auditoria import TabAuditoria
from modulos.usuarios.tab_registro import TabRegistro as TabRegistroUsuario
from modulos.usuarios.tab_listado import TabListado as TabListadoUsuarios
from modulos.usuarios.tab_config import TabConfig
from modulos.db.connection import DatabaseUnavailable
from modulos.db import repositories as db

class AdministracionModulo(ctk.CTkFrame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        
        # Base de datos simulada (Mock Data)
        self.historial_seguridad = [
            {"usuario": "Sistema", "accion": "Respaldo Automático (Cierre Caja)", "fecha": "2023-10-14 18:30:00"},
            {"usuario": "Admin", "accion": "Restauración de Sistema Manual", "fecha": "2023-10-15 09:15:22"},
            {"usuario": "Cajera_1", "accion": "Respaldo Automático (Cierre Caja)", "fecha": "2023-10-15 18:05:40"},
            {"usuario": "Sistema", "accion": "Respaldo Automático (Cierre Caja)", "fecha": "2023-10-16 18:10:12"}
        ]
        self.usuarios_db = [
            {"id": 1, "nombres": "Ana María", "apellidos": "López", "cedula": "0912345678", "usuario": "admin", "clave": "admin123", "rol": "Administrador", "estado": "Activo"},
            {"id": 2, "nombres": "Carlos José", "apellidos": "Pérez", "cedula": "0987654321", "usuario": "cajero1", "clave": "cajero123", "rol": "Cajero", "estado": "Activo"},
        ]
        self.usando_base_datos = self.cargar_datos_usuarios()
        
        # Títulos
        titulo_principal = ctk.CTkLabel(self, text="Sistema de Gestión - Víveres el Carrizal", font=("Roboto", 24, "bold"))
        titulo_principal.pack(pady=(15, 5))
        
        subtitulo = ctk.CTkLabel(self, text="Panel de Administración del Sistema", font=("Roboto", 16), text_color="gray")
        subtitulo.pack(pady=(0, 10))
        
        # Configurar Tabview
        self.tabview = ctk.CTkTabview(self, width=900, height=550)
        self.tabview.pack(padx=20, pady=5, fill="both", expand=True)
        
        self.tab1 = self.tabview.add("Estado y Periféricos")
        self.tab2 = self.tabview.add("Backup & Restore")
        self.tab3 = self.tabview.add("Auditoría (Seguridad)")
        self.tab4 = self.tabview.add("Usuarios")
        self.tab5 = self.tabview.add("Configuración")
        
        # Estilos Treeview
        self.style_treeview()
        
        # Instanciar pestañas
        self.vista_perifericos = TabPerifericos(self.tab1, controller=self)
        self.vista_perifericos.pack(fill="both", expand=True)
        
        self.vista_backup = TabBackup(self.tab2, controller=self)
        self.vista_backup.pack(fill="both", expand=True)
        
        self.vista_auditoria = TabAuditoria(self.tab3, controller=self)
        self.vista_auditoria.pack(fill="both", expand=True)

        self.usuarios_tabview = ctk.CTkTabview(self.tab4)
        self.usuarios_tabview.pack(fill="both", expand=True)
        usuarios_registro_tab = self.usuarios_tabview.add("Registrar Empleado")
        usuarios_listado_tab = self.usuarios_tabview.add("Listado de Empleados")
        self.vista_usuarios_registro = TabRegistroUsuario(usuarios_registro_tab, controller=self)
        self.vista_usuarios_registro.pack(fill="both", expand=True)
        self.vista_listado = TabListadoUsuarios(usuarios_listado_tab, controller=self)
        self.vista_listado.pack(fill="both", expand=True)

        self.vista_config = TabConfig(self.tab5, controller=self)
        self.vista_config.pack(fill="both", expand=True)
        
        # Cargas iniciales
        self.actualizar_vistas_auditoria()

    def style_treeview(self):
        style = ttk.Style(self)
        style.theme_use("default")
        
        bg_color = "#2b2b2b"
        text_color = "white"
        selected_color = "#2fa572" 
        
        style.configure("Treeview", background=bg_color, foreground=text_color, rowheight=35,
                        fieldbackground=bg_color, bordercolor="#343638", borderwidth=0, font=("Roboto", 11))
        style.map("Treeview", background=[("selected", selected_color)])
        style.configure("Treeview.Heading", background="#343638", foreground=text_color, relief="flat", font=("Roboto", 12, "bold"))
        style.map("Treeview.Heading", background=[("active", "#565b5e")])

    def mostrar_alerta_temporal(self, label, mensaje, tipo="info"):
        label.configure(text=mensaje)
        if tipo == "error":
            label.configure(text_color="#E74C3C")
        elif tipo == "exito":
            label.configure(text_color="#2ECC71")
        elif tipo == "info":
            label.configure(text_color="#3498DB")
        self.after(5000, lambda: label.configure(text=""))

    def mostrar_popup(self, titulo, mensaje):
        dialog = ctk.CTkToplevel(self)
        dialog.title(titulo)
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - 200
        y = self.winfo_y() + (self.winfo_height() // 2) - 100
        dialog.geometry(f"+{x}+{y}")
        
        lbl = ctk.CTkLabel(dialog, text=mensaje, font=("Roboto", 14), wraplength=350)
        lbl.pack(pady=40)
        
        btn = ctk.CTkButton(dialog, text="Aceptar", command=dialog.destroy, width=100)
        btn.pack()

    def actualizar_vistas_auditoria(self):
        self.vista_auditoria.cargar_auditoria(self.historial_seguridad)

    def cargar_datos_usuarios(self):
        try:
            self.usuarios_db = db.listar_usuarios()
        except DatabaseUnavailable as exc:
            print(f"[SGMVC] Administración usando usuarios simulados: {exc}")
            return False
        except Exception as exc:
            print(f"[SGMVC] Administración no pudo cargar usuarios: {exc}")
            return False
        return True

    def refrescar_datos(self):
        if self.usando_base_datos:
            self.usuarios_db = db.listar_usuarios()

if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry("1000x700")
    ctk.set_appearance_mode("Dark")
    app = AdministracionModulo(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
