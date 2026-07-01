import customtkinter as ctk
from tkinter import ttk

class TabAuditoria(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        btn_exportar = ctk.CTkButton(top_frame, text="Exportar Log a CSV", command=lambda: self.controller.mostrar_popup("Exportar Log", "Archivo de auditoría exportado a /documentos/auditoria.csv de forma exitosa."))
        btn_exportar.pack(side="left", padx=10)
        
        self.chk_filtro_rest = ctk.CTkCheckBox(top_frame, text="Ver solo Restauraciones", command=self.filtrar_auditoria)
        self.chk_filtro_rest.pack(side="right", padx=10)
        
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("usuario", "accion", "fecha")
        self.tree_auditoria = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree_auditoria.heading("usuario", text="Usuario")
        self.tree_auditoria.heading("accion", text="Acción Realizada")
        self.tree_auditoria.heading("fecha", text="Fecha y Hora Exacta")
        
        self.tree_auditoria.column("usuario", width=150, anchor="center")
        self.tree_auditoria.column("accion", width=400)
        self.tree_auditoria.column("fecha", width=250, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_auditoria.yview)
        self.tree_auditoria.configure(yscrollcommand=scrollbar.set)
        
        self.tree_auditoria.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def cargar_auditoria(self, datos):
        for item in self.tree_auditoria.get_children():
            self.tree_auditoria.delete(item)
            
        for d in datos:
            self.tree_auditoria.insert("", "end", values=(d["usuario"], d["accion"], d["fecha"]))

    def filtrar_auditoria(self):
        solo_restauraciones = self.chk_filtro_rest.get() == 1
        
        resultados = []
        for d in self.controller.historial_seguridad:
            if solo_restauraciones and "Restauración" not in d["accion"]:
                continue
            resultados.append(d)
            
        self.cargar_auditoria(resultados)
