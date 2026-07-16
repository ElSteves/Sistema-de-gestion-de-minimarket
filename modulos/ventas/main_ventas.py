import customtkinter as ctk
from tkinter import ttk
import sys
import os

# Asegurar que el directorio raíz del proyecto esté en el path para importaciones absolutas
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from modulos.ventas.tab_pos import TabPOS
from modulos.ventas.tab_historial import TabHistorial
from modulos.ventas.tab_promociones import TabPromociones
from modulos.ventas.tab_reportes import TabReportes
from datetime import datetime
from modulos.db.connection import DatabaseUnavailable
from modulos.db import repositories as db

class VentasModulo(ctk.CTkFrame):
    def __init__(self, master=None, usuario_actual=None, **kwargs):
        super().__init__(master, **kwargs)
        self.usuario_actual = usuario_actual
        
        # Base de datos simulada (Mock Data) y Estado Global
        self.caja_abierta = False
        self.cajero_actual = ""
        self.monto_inicial = 0.0
        
        self.carrito = [] # Lista de diccionarios: {producto, cantidad, total}
        self.descuento_actual = 0.0 # Valor en dólares
        self.total_actual = 0.0
        self.costo_actual = 0.0
        
        self.productos = [
            {"codigo": "7861001", "nombre": "Leche Entera 1L", "precio": 0.90, "costo": 0.80, "stock": 50},
            {"codigo": "7861002", "nombre": "Arroz Súper 2kg", "precio": 3.00, "costo": 2.50, "stock": 100},
            {"codigo": "7861003", "nombre": "Aceite Girasol 1L", "precio": 3.50, "costo": 3.00, "stock": 5}, # Stock Crítico/Limitado
            {"codigo": "7861004", "nombre": "Queso Fresco 500g", "precio": 2.50, "costo": 2.00, "stock": 20},
            {"codigo": "7861005", "nombre": "Frijol Rojo 1kg", "precio": 2.00, "costo": 1.50, "stock": 30}
        ]
        
        self.clientes = [
            {"cedula": "1712345678", "nombre": "Juan Pérez"},
            {"cedula": "0923456789", "nombre": "María Gómez"},
            {"cedula": "9999999999", "nombre": "Consumidor Final"}
        ]
        
        self.historial_ventas = [
            {"numero": "FAC-001-00001", "fecha": "2023-10-01", "cliente": "Juan Pérez", "cajero": "Ana L.", "total": 15.50, "estado": "Pagada", "costo": 12.00},
            {"numero": "FAC-001-00002", "fecha": "2023-10-05", "cliente": "María Gómez", "cajero": "Ana L.", "total": 24.00, "estado": "Pagada", "costo": 19.50},
            {"numero": "FAC-001-00003", "fecha": "2023-10-10", "cliente": "Consumidor Final", "cajero": "Carlos M.", "total": 8.00, "estado": "Pagada", "costo": 6.50}
        ]
        
        self.promociones_vigentes = [
            {"nombre": "10% en Lácteos", "codigo": "PROMO10L"},
            {"nombre": "$2 descuento en Arroz", "codigo": "ARROZ2"}
        ]
        self.usando_base_datos = self.cargar_datos_desde_sql()
        
        # Títulos
        titulo_principal = ctk.CTkLabel(self, text="Sistema de Gestión - Víveres el Carrizal", font=("Roboto", 24, "bold"))
        titulo_principal.pack(pady=(15, 5))
        
        subtitulo = ctk.CTkLabel(self, text="Módulo de Ventas y Facturación", font=("Roboto", 16), text_color="gray")
        subtitulo.pack(pady=(0, 10))
        
        # Configurar Tabview
        self.tabview = ctk.CTkTabview(self, width=1100, height=650)
        self.tabview.pack(padx=20, pady=5, fill="both", expand=True)
        
        self.tab1 = self.tabview.add("Caja y Punto de Venta (POS)")
        self.tab2 = self.tabview.add("Historial de Ventas")
        self.tab3 = self.tabview.add("Promociones")
        self.tab4 = self.tabview.add("Reportes (Admin)")
        
        # Estilos compartidos
        self.style_treeview()
        
        # Instanciar las vistas (Tabs) inyectando self como controller
        self.vista_pos = TabPOS(self.tab1, controller=self)
        self.vista_pos.pack(fill="both", expand=True)
        
        self.vista_historial = TabHistorial(self.tab2, controller=self)
        self.vista_historial.pack(fill="both", expand=True)
        
        self.vista_promociones = TabPromociones(self.tab3, controller=self)
        self.vista_promociones.pack(fill="both", expand=True)
        
        self.vista_reportes = TabReportes(self.tab4, controller=self)
        self.vista_reportes.pack(fill="both", expand=True)
        
        # Cargas Iniciales
        self.vista_historial.cargar_historial(self.historial_ventas)
        self.vista_reportes.actualizar_reportes()
        self.vista_pos.toggle_estado_pos("disabled") # Bloqueado hasta abrir caja

    def style_treeview(self):
        style = ttk.Style(self)
        style.theme_use("default")
        
        bg_color = "#2b2b2b"
        text_color = "white"
        selected_color = "#2fa572" 
        
        style.configure("Treeview",
                        background=bg_color,
                        foreground=text_color,
                        rowheight=35,
                        fieldbackground=bg_color,
                        bordercolor="#343638",
                        borderwidth=0,
                        font=("Roboto", 11))
                        
        style.map("Treeview", background=[("selected", selected_color)])
                  
        style.configure("Treeview.Heading",
                        background="#343638",
                        foreground=text_color,
                        relief="flat",
                        font=("Roboto", 12, "bold"))
                        
        style.map("Treeview.Heading", background=[("active", "#565b5e")])

    # ==============================
    # UTILIDADES DEL CONTROLADOR
    # ==============================
    def mostrar_alerta_temporal(self, label, mensaje, tipo="error"):
        label.configure(text=mensaje)
        if tipo == "error":
            label.configure(text_color="#E74C3C")
        elif tipo == "exito":
            label.configure(text_color="#2ECC71")
        elif tipo == "info":
            label.configure(text_color="#3498DB")
        self.after(4000, lambda: label.configure(text=""))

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

    def cargar_datos_desde_sql(self):
        try:
            productos = db.listar_productos()
            clientes = db.listar_clientes()
            ventas = db.listar_historial_ventas()
        except DatabaseUnavailable as exc:
            print(f"[SGMVC] Ventas usando datos simulados: {exc}")
            return False
        except Exception as exc:
            print(f"[SGMVC] Ventas no pudo cargar SQL Server: {exc}")
            return False

        self.productos = productos
        self.clientes = [
            {"cedula": c["cedula"], "nombre": f"{c['nombres']} {c['apellidos']}".strip()}
            for c in clientes
            if c["estado"] == "Activo"
        ]
        if not any(c["cedula"] == "9999999999" for c in self.clientes):
            self.clientes.append({"cedula": "9999999999", "nombre": "Consumidor Final"})
        self.historial_ventas = ventas
        return True

    def refrescar_datos(self):
        if self.usando_base_datos:
            self.cargar_datos_desde_sql()
            if hasattr(self, "vista_pos"):
                self.vista_pos.actualizar_selector_clientes()

    # ==============================
    # COMUNICACIÓN CRUZADA
    # ==============================
    def actualizar_ui_carrito(self):
        """Notifica al TabPOS que recalcule y refresque el carrito (ej. al aplicar un descuento)"""
        self.vista_pos.actualizar_carrito_ui()
        
    def actualizar_vistas_post_venta(self):
        """Llamado tras confirmar una venta. Refresca Historial y Reportes."""
        try:
            self.refrescar_datos()
        except Exception as exc:
            print(f"[SGMVC] No se pudo refrescar ventas desde SQL Server: {exc}")
        self.vista_historial.cargar_historial(self.historial_ventas)
        self.vista_reportes.actualizar_reportes()


# Ejecución independiente
if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry("1200x800")
    ctk.set_appearance_mode("Dark")
    app = VentasModulo(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
