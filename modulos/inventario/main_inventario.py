import customtkinter as ctk
from tkinter import ttk
import sys
import os

# Asegurar que el directorio raíz del proyecto esté en el path para importaciones absolutas
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from modulos.inventario.tab_registro import TabRegistro
from modulos.inventario.tab_consulta import TabConsulta
from modulos.inventario.tab_estadisticas import TabEstadisticas
from modulos.db.connection import DatabaseUnavailable
from modulos.db import repositories as db

class InventarioModulo(ctk.CTkFrame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.dashboard = None  # Se asigna desde el DashboardPrincipal
        
        # Base de datos simulada (Mock Data)
        self.categorias = [
            {"id": 1, "nombre": "Lácteos"},
            {"id": 2, "nombre": "Granos"},
            {"id": 3, "nombre": "Abarrotes"}
        ]
        
        self.productos = [
            {"codigo": "PROD-001", "nombre": "Leche Entera 1L", "descripcion": "Funda de leche pasteurizada", "categoria": "Lácteos", "costo": 0.80, "stock": 50, "stock_minimo": 10},
            {"codigo": "PROD-002", "nombre": "Arroz Súper 2kg", "descripcion": "Arroz envejecido", "categoria": "Granos", "costo": 2.50, "stock": 100, "stock_minimo": 20},
            {"codigo": "PROD-003", "nombre": "Aceite Vegetal 1L", "descripcion": "Aceite puro de girasol", "categoria": "Abarrotes", "costo": 3.00, "stock": 5, "stock_minimo": 15}, # Stock Crítico
            {"codigo": "PROD-004", "nombre": "Queso Fresco 500g", "descripcion": "Queso de mesa pasteurizado", "categoria": "Lácteos", "costo": 2.00, "stock": 12, "stock_minimo": 10},
            {"codigo": "PROD-005", "nombre": "Frijol Rojo 1kg", "descripcion": "Frijol seco", "categoria": "Granos", "costo": 1.50, "stock": 30, "stock_minimo": 15}
        ]
        self.usando_base_datos = self.cargar_datos_desde_sql()
        
        # Título principal de la ventana
        titulo_principal = ctk.CTkLabel(self, text="Sistema de Gestión - Víveres el Carrizal", font=("Roboto", 24, "bold"))
        titulo_principal.pack(pady=(20, 5))
        
        subtitulo = ctk.CTkLabel(self, text="Módulo de Inventario", font=("Roboto", 16), text_color="gray")
        subtitulo.pack(pady=(0, 10))
        
        # Configurar Tabview
        self.tabview = ctk.CTkTabview(self, width=1000, height=600)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.tab1 = self.tabview.add("Registro de Productos/Categorías")
        self.tab2 = self.tabview.add("Consulta de Inventario")
        self.tab3 = self.tabview.add("Estadísticas y Movimientos")
        
        self.style_treeview()
        
        # Instanciar pestañas
        self.vista_registro = TabRegistro(self.tab1, controller=self)
        self.vista_registro.pack(fill="both", expand=True)
        
        self.vista_consulta = TabConsulta(self.tab2, controller=self)
        self.vista_consulta.pack(fill="both", expand=True)
        
        self.vista_estadisticas = TabEstadisticas(self.tab3, controller=self)
        self.vista_estadisticas.pack(fill="both", expand=True)
        
        # Cargas Iniciales
        self.actualizar_vistas_categorias()
        self.actualizar_vistas_productos()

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
    def mostrar_alerta(self, label, mensaje, tipo="error"):
        label.configure(text=mensaje)
        if tipo == "error":
            label.configure(text_color="#E74C3C")
        elif tipo == "exito":
            label.configure(text_color="#2ECC71")
        elif tipo == "info":
            label.configure(text_color="#3498DB")
        self.after(4000, lambda: label.configure(text=""))

    def mostrar_mensaje_popup(self, titulo, mensaje):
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
        
        lbl_msg = ctk.CTkLabel(dialog, text=mensaje, font=("Roboto", 14), wraplength=350)
        lbl_msg.pack(pady=40)
        
        btn_ok = ctk.CTkButton(dialog, text="Aceptar", command=dialog.destroy, width=100)
        btn_ok.pack()

    def cargar_datos_desde_sql(self):
        try:
            categorias = db.listar_categorias()
            productos = db.listar_productos()
        except DatabaseUnavailable as exc:
            print(f"[SGMVC] Inventario usando datos simulados: {exc}")
            return False
        except Exception as exc:
            print(f"[SGMVC] Inventario no pudo cargar SQL Server: {exc}")
            return False

        self.categorias = categorias
        self.productos = productos
        return True

    def refrescar_datos(self):
        if self.usando_base_datos:
            self.categorias = db.listar_categorias()
            self.productos = db.listar_productos()

    # ==============================
    # COMUNICACIÓN CRUZADA
    # ==============================
    def actualizar_vistas_categorias(self):
        """Notifica a TabRegistro y TabConsulta que la lista de categorías ha cambiado."""
        try:
            self.refrescar_datos()
        except Exception as exc:
            print(f"[SGMVC] No se pudo refrescar categorías desde SQL Server: {exc}")
        self.vista_registro.cargar_tabla_categorias()
        self.vista_registro.actualizar_combos()
        self.vista_consulta.actualizar_combos()
        # Notificar a Ventas para que también refresque
        if self.dashboard is not None:
            self.dashboard.notificar_ventas_refresh()

    def actualizar_vistas_productos(self):
        """Notifica a TabConsulta y TabEstadisticas que el inventario ha cambiado."""
        try:
            self.refrescar_datos()
        except Exception as exc:
            print(f"[SGMVC] No se pudo refrescar productos desde SQL Server: {exc}")
        self.vista_consulta.buscar_inventario()
        self.vista_estadisticas.actualizar_dashboard()
        # Notificar a Ventas para que también refresque
        if self.dashboard is not None:
            self.dashboard.notificar_ventas_refresh()

if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry("1100x750")
    ctk.set_appearance_mode("Dark")
    app = InventarioModulo(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
