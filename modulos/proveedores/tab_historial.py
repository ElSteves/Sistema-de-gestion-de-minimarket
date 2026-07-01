import customtkinter as ctk
from tkinter import ttk

class TabHistorial(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(top_frame, text="Proveedor:", font=("Roboto", 12, "bold")).pack(side="left", padx=(0, 5))
        
        self.combo_proveedor = ctk.CTkComboBox(top_frame, width=250, values=["Todos"])
        self.combo_proveedor.pack(side="left", padx=(0, 20))
        
        ctk.CTkLabel(top_frame, text="Desde:").pack(side="left", padx=5)
        self.entry_desde = ctk.CTkEntry(top_frame, placeholder_text="AAAA-MM-DD", width=110)
        self.entry_desde.pack(side="left", padx=5)
        
        ctk.CTkLabel(top_frame, text="Hasta:").pack(side="left", padx=5)
        self.entry_hasta = ctk.CTkEntry(top_frame, placeholder_text="AAAA-MM-DD", width=110)
        self.entry_hasta.pack(side="left", padx=5)
        
        btn_consultar = ctk.CTkButton(top_frame, text="Consultar Ingresos", command=self.consultar_ingresos)
        btn_consultar.pack(side="left", padx=20)
        
        self.resumen_frame = ctk.CTkFrame(self, fg_color="#1E3F30", corner_radius=10)
        self.resumen_frame.pack(fill="x", padx=10, pady=10)
        
        self.lbl_resumen = ctk.CTkLabel(self.resumen_frame, text="Total de Mercadería Recibida en este período: 0", font=("Roboto", 16, "bold"), text_color="#2ECC71")
        self.lbl_resumen.pack(pady=15)
        
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("fecha", "producto", "cantidad", "comprobante")
        self.tree_historial = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree_historial.heading("fecha", text="Fecha de Ingreso")
        self.tree_historial.heading("producto", text="Producto Recibido")
        self.tree_historial.heading("cantidad", text="Cantidad")
        self.tree_historial.heading("comprobante", text="Comprobante de Entrega")
        
        self.tree_historial.column("fecha", width=120, anchor="center")
        self.tree_historial.column("producto", width=250)
        self.tree_historial.column("cantidad", width=100, anchor="center")
        self.tree_historial.column("comprobante", width=180, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_historial.yview)
        self.tree_historial.configure(yscrollcommand=scrollbar.set)
        
        self.tree_historial.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.lbl_alerta = ctk.CTkLabel(self, text="", font=("Roboto", 14, "bold"))
        self.lbl_alerta.pack(pady=10)

    def actualizar_combo_proveedores(self):
        valores = ["Todos"]
        for p in self.controller.proveedores:
            valores.append(f"{p['ruc']} - {p['razon_social']}")
        
        self.combo_proveedor.configure(values=valores)
        self.combo_proveedor.set("Todos")

    def consultar_ingresos(self):
        prov_seleccionado = self.combo_proveedor.get()
        desde = self.entry_desde.get().strip()
        hasta = self.entry_hasta.get().strip()
        
        ruc_filtro = None
        if prov_seleccionado != "Todos":
            ruc_filtro = prov_seleccionado.split(" - ")[0]
            
        for item in self.tree_historial.get_children():
            self.tree_historial.delete(item)
            
        resultados = self.controller.abastecimientos.copy()
        
        if ruc_filtro:
            resultados = [a for a in resultados if a["ruc"] == ruc_filtro]
            
        if desde:
            resultados = [a for a in resultados if a["fecha"] >= desde]
        if hasta:
            resultados = [a for a in resultados if a["fecha"] <= hasta]
            
        if not resultados:
            self.controller.mostrar_alerta(self.lbl_alerta, "No hay datos de ingresos para los filtros seleccionados.", "info")
            self.lbl_resumen.configure(text="Total de Mercadería Recibida en este período: 0 unidades")
        else:
            self.lbl_alerta.configure(text="")
            
        total_cantidades = 0
        for a in resultados:
            self.tree_historial.insert("", "end", values=(a["fecha"], a["producto"], a["cantidad"], a["comprobante"]))
            total_cantidades += a["cantidad"]
            
        self.lbl_resumen.configure(text=f"Total de Mercadería Recibida en este período: {total_cantidades} unidades")
