import customtkinter as ctk
from tkinter import ttk

class TabDirectorio(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        self.entry_buscar = ctk.CTkEntry(top_frame, placeholder_text="Término de búsqueda...")
        self.entry_buscar.pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        self.opt_criterio = ctk.CTkOptionMenu(top_frame, values=["Razón Social", "RUC"])
        self.opt_criterio.pack(side="left", padx=10)
        
        self.chk_activos = ctk.CTkCheckBox(top_frame, text="Solo activos", command=self.buscar_proveedores)
        self.chk_activos.pack(side="left", padx=15)
        
        btn_buscar = ctk.CTkButton(top_frame, text="Buscar", width=100, command=self.buscar_proveedores)
        btn_buscar.pack(side="left", padx=10)
        
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("ruc", "razon", "telefono", "ciudad", "estado")
        self.tree_proveedores = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree_proveedores.heading("ruc", text="Número de RUC")
        self.tree_proveedores.heading("razon", text="Razón Social")
        self.tree_proveedores.heading("telefono", text="Teléfono")
        self.tree_proveedores.heading("ciudad", text="Ciudad")
        self.tree_proveedores.heading("estado", text="Estado")
        
        self.tree_proveedores.column("ruc", width=130, anchor="center")
        self.tree_proveedores.column("razon", width=250)
        self.tree_proveedores.column("telefono", width=120, anchor="center")
        self.tree_proveedores.column("ciudad", width=120, anchor="center")
        self.tree_proveedores.column("estado", width=100, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_proveedores.yview)
        self.tree_proveedores.configure(yscrollcommand=scrollbar.set)
        
        self.tree_proveedores.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=10, pady=10)
        
        btn_editar = ctk.CTkButton(bottom_frame, text="Cargar datos en Formulario", command=self.cargar_datos_editar)
        btn_editar.pack(side="left", padx=10)
        
        btn_inactivar = ctk.CTkButton(bottom_frame, text="Inactivar", command=self.inactivar_proveedor, fg_color="#F39C12", hover_color="#D68910")
        btn_inactivar.pack(side="left", padx=10)
        
        btn_eliminar = ctk.CTkButton(bottom_frame, text="Eliminar Proveedor", command=self.eliminar_proveedor, fg_color="#E74C3C", hover_color="#C0392B")
        btn_eliminar.pack(side="right", padx=10)
        
        self.lbl_alerta = ctk.CTkLabel(bottom_frame, text="", font=("Roboto", 14, "bold"))
        self.lbl_alerta.pack(side="right", padx=20)

    def cargar_tabla_proveedores(self, lista):
        for item in self.tree_proveedores.get_children():
            self.tree_proveedores.delete(item)
        for p in lista:
            self.tree_proveedores.insert("", "end", values=(p["ruc"], p["razon_social"], p["telefono"], p["ciudad"], p["estado"]))

    def buscar_proveedores(self, evt=None):
        termino = self.entry_buscar.get().strip().lower()
        criterio = self.opt_criterio.get()
        solo_activos = self.chk_activos.get() == 1
        
        resultados = []
        for p in self.controller.proveedores:
            if solo_activos and p["estado"] != "Activo":
                continue
            if termino:
                if criterio == "RUC" and termino not in p["ruc"]:
                    continue
                if criterio == "Razón Social" and termino not in p["razon_social"].lower():
                    continue
            resultados.append(p)
            
        self.cargar_tabla_proveedores(resultados)

    def cargar_datos_editar(self):
        selected = self.tree_proveedores.selection()
        if not selected:
            self.controller.mostrar_alerta(self.lbl_alerta, "Seleccione un proveedor de la tabla.", "error")
            return
            
        ruc = str(self.tree_proveedores.item(selected[0])['values'][0])
        proveedor = next((p for p in self.controller.proveedores if p["ruc"] == ruc), None)
        
        if proveedor:
            self.controller.cambiar_tab_a_edicion()
            self.controller.vista_registro.cargar_datos_para_edicion(proveedor)

    def inactivar_proveedor(self):
        selected = self.tree_proveedores.selection()
        if not selected:
            self.controller.mostrar_alerta(self.lbl_alerta, "Seleccione un proveedor de la tabla.", "error")
            return
            
        ruc = str(self.tree_proveedores.item(selected[0])['values'][0])
        proveedor = next((p for p in self.controller.proveedores if p["ruc"] == ruc), None)
        
        if proveedor:
            if proveedor["estado"] == "Inactivo":
                self.controller.mostrar_alerta(self.lbl_alerta, "El proveedor ya está inactivo.", "info")
                return
                
            proveedor["estado"] = "Inactivo"
            self.buscar_proveedores() 
            self.controller.mostrar_alerta(self.lbl_alerta, f"Proveedor '{proveedor['razon_social']}' inactivado.", "info")

    def eliminar_proveedor(self):
        selected = self.tree_proveedores.selection()
        if not selected:
            self.controller.mostrar_alerta(self.lbl_alerta, "Seleccione un proveedor de la tabla.", "error")
            return
            
        ruc = str(self.tree_proveedores.item(selected[0])['values'][0])
        proveedor = next((p for p in self.controller.proveedores if p["ruc"] == ruc), None)
        
        if proveedor:
            if proveedor["historial_ingresos"] > 0:
                mensaje = f"No se puede eliminar a '{proveedor['razon_social']}' porque tiene un historial de {proveedor['historial_ingresos']} ingresos de mercadería. Intente inactivarlo en su lugar."
                self.controller.mostrar_dialogo_eliminacion(mensaje)
            else:
                self.controller.proveedores.remove(proveedor)
                self.controller.actualizar_vistas_proveedores()
                self.controller.mostrar_alerta(self.lbl_alerta, "Proveedor eliminado exitosamente.", "exito")
