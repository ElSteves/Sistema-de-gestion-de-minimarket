import customtkinter as ctk
from tkinter import ttk

class TabHistorial(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.cedula_actual = None
        
        self.setup_ui()

    def setup_ui(self):
        # Cabecera
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(fill="x", padx=10, pady=10)
        
        self.lbl_cliente_seleccionado = ctk.CTkLabel(info_frame, text="Cliente Seleccionado: Ninguno (Seleccione en pestaña de Consulta)", font=("Roboto", 14, "bold"))
        self.lbl_cliente_seleccionado.pack(side="left", padx=20, pady=10)
        
        # Filtros de fecha
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        lbl_desde = ctk.CTkLabel(filter_frame, text="Desde:")
        lbl_desde.pack(side="left", padx=5)
        self.entry_desde = ctk.CTkEntry(filter_frame, placeholder_text="AAAA-MM-DD", width=120)
        self.entry_desde.pack(side="left", padx=5)
        
        lbl_hasta = ctk.CTkLabel(filter_frame, text="Hasta:")
        lbl_hasta.pack(side="left", padx=5)
        self.entry_hasta = ctk.CTkEntry(filter_frame, placeholder_text="AAAA-MM-DD", width=120)
        self.entry_hasta.pack(side="left", padx=5)
        
        btn_filtrar = ctk.CTkButton(filter_frame, text="Filtrar Historial", command=self.filtrar_historial)
        btn_filtrar.pack(side="left", padx=20)
        
        # Tabla Historial
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("fecha", "tipo", "numero", "monto")
        self.tree_compras = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree_compras.heading("fecha", text="Fecha")
        self.tree_compras.heading("tipo", text="Tipo Comprobante")
        self.tree_compras.heading("numero", text="N° Factura")
        self.tree_compras.heading("monto", text="Monto Total")
        
        self.tree_compras.column("fecha", width=120, anchor="center")
        self.tree_compras.column("tipo", width=150, anchor="center")
        self.tree_compras.column("numero", width=180, anchor="center")
        self.tree_compras.column("monto", width=120, anchor="e")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_compras.yview)
        self.tree_compras.configure(yscrollcommand=scrollbar.set)
        
        self.tree_compras.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.lbl_alerta = ctk.CTkLabel(self, text="", font=("Roboto", 14, "bold"))
        self.lbl_alerta.pack(pady=10)

    def actualizar_cliente_seleccionado(self, cedula, nombres, apellidos):
        self.lbl_cliente_seleccionado.configure(text=f"Cliente Seleccionado: {cedula} - {nombres} {apellidos}")
        self.cedula_actual = cedula
        self.cargar_compras(cedula)

    def cargar_compras(self, cedula, fecha_inicio=None, fecha_fin=None):
        # Limpiar
        for item in self.tree_compras.get_children():
            self.tree_compras.delete(item)
            
        # Filtrar compras usando la base de datos central en el controller
        compras_cliente = [c for c in self.controller.compras if c["cedula"] == cedula]
        
        if fecha_inicio and fecha_fin:
             compras_cliente = [c for c in compras_cliente if fecha_inicio <= c["fecha"] <= fecha_fin]
             
        if not compras_cliente:
            self.controller.mostrar_alerta(self.lbl_alerta, "No se encontraron resultados en este período.", "error")
        else:
            self.lbl_alerta.configure(text="")
            
        for c in compras_cliente:
            self.tree_compras.insert("", "end", values=(c["fecha"], c["tipo"], c["numero"], c["monto"]))

    def filtrar_historial(self):
        if not self.cedula_actual:
            self.controller.mostrar_alerta(self.lbl_alerta, "Seleccione un cliente en la pestaña de Consulta primero.", "error")
            return
            
        desde = self.entry_desde.get().strip()
        hasta = self.entry_hasta.get().strip()
        
        self.cargar_compras(self.cedula_actual, desde, hasta)
