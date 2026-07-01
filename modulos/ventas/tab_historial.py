import customtkinter as ctk
from tkinter import ttk

class TabHistorial(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        # Filtros
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        self.entry_hist_comp = ctk.CTkEntry(top_frame, placeholder_text="N° Comprobante")
        self.entry_hist_comp.pack(side="left", padx=5)
        
        ctk.CTkLabel(top_frame, text="Desde:").pack(side="left", padx=5)
        self.entry_hist_desde = ctk.CTkEntry(top_frame, placeholder_text="AAAA-MM-DD", width=100)
        self.entry_hist_desde.pack(side="left", padx=5)
        
        ctk.CTkLabel(top_frame, text="Hasta:").pack(side="left", padx=5)
        self.entry_hist_hasta = ctk.CTkEntry(top_frame, placeholder_text="AAAA-MM-DD", width=100)
        self.entry_hist_hasta.pack(side="left", padx=5)
        
        valores_cli = ["Todos los Clientes"] + [c['nombre'] for c in self.controller.clientes]
        self.combo_hist_cli = ctk.CTkOptionMenu(top_frame, values=valores_cli)
        self.combo_hist_cli.pack(side="left", padx=5)
        
        btn_buscar_hist = ctk.CTkButton(top_frame, text="Buscar", command=self.buscar_historial, width=80)
        btn_buscar_hist.pack(side="left", padx=10)
        
        # Tabla Historial
        columns = ("numero", "fecha", "cliente", "cajero", "total", "estado")
        self.tree_hist = ttk.Treeview(self, columns=columns, show="headings")
        
        self.tree_hist.heading("numero", text="Número")
        self.tree_hist.heading("fecha", text="Fecha")
        self.tree_hist.heading("cliente", text="Cliente")
        self.tree_hist.heading("cajero", text="Cajero")
        self.tree_hist.heading("total", text="Total")
        self.tree_hist.heading("estado", text="Estado")
        
        self.tree_hist.column("numero", width=120, anchor="center")
        self.tree_hist.column("fecha", width=100, anchor="center")
        self.tree_hist.column("cliente", width=250)
        self.tree_hist.column("cajero", width=150)
        self.tree_hist.column("total", width=100, anchor="e")
        self.tree_hist.column("estado", width=100, anchor="center")
        
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree_hist.yview)
        self.tree_hist.configure(yscrollcommand=scrollbar.set)
        
        self.tree_hist.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)
        
        self.lbl_hist_msg = ctk.CTkLabel(self, text="", font=("Roboto", 14, "bold"))
        self.lbl_hist_msg.pack(side="bottom", pady=5)

    def cargar_historial(self, datos):
        for item in self.tree_hist.get_children():
            self.tree_hist.delete(item)
            
        if not datos:
            self.lbl_hist_msg.configure(text="No se encontraron resultados.", text_color="#F39C12")
        else:
            self.lbl_hist_msg.configure(text="")
            for v in datos:
                self.tree_hist.insert("", "end", values=(v["numero"], v["fecha"], v["cliente"], v["cajero"], f"${v['total']:.2f}", v["estado"]))

    def buscar_historial(self):
        comp = self.entry_hist_comp.get().strip().lower()
        desde = self.entry_hist_desde.get().strip()
        hasta = self.entry_hist_hasta.get().strip()
        cliente = self.combo_hist_cli.get()
        
        resultados = []
        for v in self.controller.historial_ventas:
            if comp and comp not in v["numero"].lower():
                continue
            if desde and v["fecha"] < desde:
                continue
            if hasta and v["fecha"] > hasta:
                continue
            if cliente != "Todos los Clientes" and cliente != v["cliente"]:
                continue
            resultados.append(v)
            
        self.cargar_historial(resultados)
