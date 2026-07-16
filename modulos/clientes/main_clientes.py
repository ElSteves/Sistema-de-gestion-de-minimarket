import customtkinter as ctk
from tkinter import ttk
import sys
import os

# Asegurar que el directorio raíz del proyecto esté en el path para importaciones absolutas
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from modulos.clientes.tab_registro import TabRegistro
from modulos.clientes.tab_listado import TabListado
from modulos.clientes.tab_historial import TabHistorial
from modulos.db.connection import DatabaseUnavailable
from modulos.db import repositories as db

class ClienteModulo(ctk.CTkFrame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.dashboard = None  # Se asigna desde el DashboardPrincipal
        
        # Base de datos simulada compartida (Mock Data)
        self.clientes = [
            {"cedula": "1712345678", "nombres": "Juan Pablo", "apellidos": "Pérez Sánchez", "telefono": "0991234567", "correo": "juan.perez@email.com", "direccion": "Av. Siempre Viva 123", "estado": "Activo", "facturas": 3},
            {"cedula": "1798765432", "nombres": "María Fernanda", "apellidos": "Gómez López", "telefono": "0987654321", "correo": "maria.gomez@email.com", "direccion": "Calle Falsa 123", "estado": "Activo", "facturas": 0},
            {"cedula": "0923456789", "nombres": "Carlos Luis", "apellidos": "Martínez Ruiz", "telefono": "0976543210", "correo": "carlos.martinez@email.com", "direccion": "Av. 9 de Octubre", "estado": "Inactivo", "facturas": 10},
            {"cedula": "1001234567", "nombres": "Ana Lucía", "apellidos": "Torres Silva", "telefono": "0961234567", "correo": "ana.torres@email.com", "direccion": "Av. 10 de Agosto", "estado": "Activo", "facturas": 0}
        ]
        
        self.compras = [
            {"cedula": "1712345678", "fecha": "2023-10-01", "tipo": "Factura", "numero": "001-001-000000123", "monto": "$25.50"},
            {"cedula": "1712345678", "fecha": "2023-10-15", "tipo": "Factura", "numero": "001-001-000000145", "monto": "$12.00"},
            {"cedula": "1712345678", "fecha": "2023-10-20", "tipo": "Nota de Venta", "numero": "001-001-000000167", "monto": "$5.00"},
            {"cedula": "0923456789", "fecha": "2023-09-10", "tipo": "Factura", "numero": "001-001-000000089", "monto": "$150.00"}
        ]
        self.usando_base_datos = self.cargar_datos_desde_sql()
        
        # UI Base
        titulo_principal = ctk.CTkLabel(self, text="Sistema de Gestión - Víveres el Carrizal", font=("Roboto", 24, "bold"))
        titulo_principal.pack(pady=(20, 5))
        
        subtitulo = ctk.CTkLabel(self, text="Módulo de Clientes", font=("Roboto", 16), text_color="gray")
        subtitulo.pack(pady=(0, 10))
        
        # Configurar Tabview
        self.tabview = ctk.CTkTabview(self, width=900, height=550)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.tab1 = self.tabview.add("Registro y Modificación")
        self.tab2 = self.tabview.add("Consulta y Listado")
        self.tab3 = self.tabview.add("Historial de Compras")
        
        self.style_treeview()
        
        # Inyectar las vistas refactorizadas pasando 'self' como controller
        self.vista_registro = TabRegistro(self.tab1, controller=self)
        self.vista_registro.pack(fill="both", expand=True)
        
        self.vista_listado = TabListado(self.tab2, controller=self)
        self.vista_listado.pack(fill="both", expand=True)
        
        self.vista_historial = TabHistorial(self.tab3, controller=self)
        self.vista_historial.pack(fill="both", expand=True)
        
        # Carga Inicial
        self.vista_listado.cargar_tabla_clientes(self.clientes)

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
    # MÉTODOS DE COMUNICACIÓN (CONTROLLER)
    # ==============================
    def mostrar_alerta(self, label, mensaje, tipo="error"):
        label.configure(text=mensaje)
        if tipo == "error":
            label.configure(text_color="#E74C3C")
        elif tipo == "exito":
            label.configure(text_color="#2ECC71")
        elif tipo == "info":
            label.configure(text_color="#3498DB")
        self.after(3500, lambda: label.configure(text=""))

    def cargar_datos_desde_sql(self):
        try:
            self.clientes = db.listar_clientes()
            self.compras = db.listar_compras_cliente()
        except DatabaseUnavailable as exc:
            print(f"[SGMVC] Clientes usando datos simulados: {exc}")
            return False
        except Exception as exc:
            print(f"[SGMVC] Clientes no pudo cargar SQL Server: {exc}")
            return False
        return True

    def refrescar_datos(self):
        if self.usando_base_datos:
            self.clientes = db.listar_clientes()
            self.compras = db.listar_compras_cliente()

    def actualizar_tablas(self):
        """Llamado desde TabRegistro cuando se crea o actualiza un cliente"""
        try:
            self.refrescar_datos()
        except Exception as exc:
            print(f"[SGMVC] No se pudo refrescar clientes desde SQL Server: {exc}")
        self.vista_listado.cargar_tabla_clientes(self.clientes)
        # Notificar a Ventas para que también refresque
        if self.dashboard is not None:
            self.dashboard.notificar_ventas_refresh()

    def editar_cliente(self, cliente):
        """Llamado desde TabListado para enviar datos a TabRegistro"""
        self.tabview.set("Registro y Modificación")
        self.vista_registro.cargar_datos_para_edicion(cliente)

    def abrir_registro(self):
        """Abre el formulario limpio para registrar un nuevo cliente."""
        self.tabview.set("Registro y Modificación")
        self.vista_registro.limpiar_formulario()

    def notificar_cliente_seleccionado(self, cedula, nombres, apellidos):
        """Llamado desde TabListado para actualizar el estado de TabHistorial"""
        self.vista_historial.actualizar_cliente_seleccionado(cedula, nombres, apellidos)

# Ejecución independiente opcional para pruebas
if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry("1000x700")
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("green")
    app = ClienteModulo(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
