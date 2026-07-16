import customtkinter as ctk
from tkinter import ttk
import sys
import os

# Asegurar que el directorio raíz del proyecto esté en el path para importaciones absolutas
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from modulos.proveedores.tab_registro import TabRegistro
from modulos.proveedores.tab_directorio import TabDirectorio
from modulos.proveedores.tab_historial import TabHistorial
from modulos.db.connection import DatabaseUnavailable
from modulos.db import repositories as db

class ProveedoresModulo(ctk.CTkFrame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        
        # Base de datos simulada (Mock Data)
        self.proveedores = [
            {"ruc": "1790016919001", "razon_social": "Corporación Favorita C.A.", "telefono": "022990000", "correo": "contacto@favorita.com", "direccion": "Av. General Enríquez", "ciudad": "Quito", "estado": "Activo", "historial_ingresos": 15},
            {"ruc": "0990004196001", "razon_social": "Cervecería Nacional CN S.A.", "telefono": "042833000", "correo": "ventas@cervecerianacional.ec", "direccion": "Km 16.5 Vía Daule", "ciudad": "Guayaquil", "estado": "Activo", "historial_ingresos": 8},
            {"ruc": "1790001385001", "razon_social": "Pronaca", "telefono": "023955000", "correo": "info@pronaca.com", "direccion": "Los Naranjos N44-15", "ciudad": "Quito", "estado": "Inactivo", "historial_ingresos": 0},
            {"ruc": "1790013510001", "razon_social": "Nestlé Ecuador S.A.", "telefono": "023985000", "correo": "serviciocliente@ec.nestle.com", "direccion": "Av. Simón Bolívar", "ciudad": "Quito", "estado": "Activo", "historial_ingresos": 4}
        ]
        
        self.abastecimientos = [
            {"ruc": "1790016919001", "fecha": "2023-10-05", "producto": "Aceite Girasol 1L", "cantidad": 50, "comprobante": "FAC-001-002-12345"},
            {"ruc": "1790016919001", "fecha": "2023-10-12", "producto": "Arroz Super 2kg", "cantidad": 100, "comprobante": "FAC-001-002-12399"},
            {"ruc": "0990004196001", "fecha": "2023-10-10", "producto": "Cerveza Pilsener 600ml", "cantidad": 200, "comprobante": "FAC-005-001-98765"},
            {"ruc": "1790013510001", "fecha": "2023-09-28", "producto": "Leche La Lechera 1L", "cantidad": 60, "comprobante": "FAC-002-001-45678"}
        ]
        self.usando_base_datos = self.cargar_datos_desde_sql()
        
        # UI Base
        titulo_principal = ctk.CTkLabel(self, text="Sistema de Gestión - Víveres el Carrizal", font=("Roboto", 24, "bold"))
        titulo_principal.pack(pady=(20, 5))
        
        subtitulo = ctk.CTkLabel(self, text="Módulo de Proveedores", font=("Roboto", 16), text_color="gray")
        subtitulo.pack(pady=(0, 10))
        
        # Configurar Tabview
        self.tabview = ctk.CTkTabview(self, width=950, height=600)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.tab1 = self.tabview.add("Registro y Edición")
        self.tab2 = self.tabview.add("Directorio y Listado")
        self.tab3 = self.tabview.add("Abastecimiento e Historial")
        
        self.style_treeview()
        
        # Instanciar Pestañas
        self.vista_registro = TabRegistro(self.tab1, controller=self)
        self.vista_registro.pack(fill="both", expand=True)
        
        self.vista_directorio = TabDirectorio(self.tab2, controller=self)
        self.vista_directorio.pack(fill="both", expand=True)
        
        self.vista_historial = TabHistorial(self.tab3, controller=self)
        self.vista_historial.pack(fill="both", expand=True)
        
        # Cargas Iniciales
        self.vista_directorio.cargar_tabla_proveedores(self.proveedores)
        self.vista_historial.actualizar_combo_proveedores()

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

    # ==============================
    # UTILIDADES DEL CONTROLADOR
    # ==============================
    def mostrar_alerta(self, label, mensaje, tipo="error"):
        label.configure(text=mensaje)
        if tipo == "error":
            label.configure(text_color="#E74C3C")
        elif tipo == "exito":
            label.configure(text_color="#2ECC71")
        elif tipo == "info":
            label.configure(text_color="#3498DB")
        self.after(4000, lambda: label.configure(text=""))

    def mostrar_dialogo_eliminacion(self, mensaje):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Advertencia del Sistema")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - 200
        y = self.winfo_y() + (self.winfo_height() // 2) - 100
        dialog.geometry(f"+{x}+{y}")
        
        ctk.CTkLabel(dialog, text="⚠️", font=("Arial", 40), text_color="#F39C12").pack(pady=(20, 5))
        ctk.CTkLabel(dialog, text=mensaje, font=("Roboto", 14), wraplength=350).pack(pady=10)
        ctk.CTkButton(dialog, text="Entendido", command=dialog.destroy, width=100).pack(pady=10)

    def cargar_datos_desde_sql(self):
        try:
            self.proveedores = db.listar_proveedores()
            self.abastecimientos = db.listar_abastecimientos()
        except DatabaseUnavailable as exc:
            print(f"[SGMVC] Proveedores usando datos simulados: {exc}")
            return False
        except Exception as exc:
            print(f"[SGMVC] Proveedores no pudo cargar SQL Server: {exc}")
            return False
        return True

    def refrescar_datos(self):
        if self.usando_base_datos:
            self.proveedores = db.listar_proveedores()
            self.abastecimientos = db.listar_abastecimientos()

    # ==============================
    # COMUNICACIÓN CRUZADA
    # ==============================
    def actualizar_vistas_proveedores(self):
        try:
            self.refrescar_datos()
        except Exception as exc:
            print(f"[SGMVC] No se pudo refrescar proveedores desde SQL Server: {exc}")
        self.vista_directorio.buscar_proveedores()
        self.vista_historial.actualizar_combo_proveedores()
        
    def cambiar_tab_a_edicion(self):
        self.tabview.set("Registro y Edición")

if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry("1000x700")
    ctk.set_appearance_mode("Dark")
    app = ProveedoresModulo(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
