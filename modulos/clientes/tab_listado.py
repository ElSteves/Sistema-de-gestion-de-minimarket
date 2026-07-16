import customtkinter as ctk
from tkinter import ttk
from modulos.db import repositories as db

class TabListado(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        
        self.setup_ui()

    def setup_ui(self):
        # Barra superior de filtros
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        self.entry_buscar = ctk.CTkEntry(top_frame, placeholder_text="Término de búsqueda...")
        self.entry_buscar.pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        self.opt_criterio = ctk.CTkOptionMenu(top_frame, values=["Cédula/RUC", "Nombre/Apellido"])
        self.opt_criterio.pack(side="left", padx=10)
        
        self.opt_estado = ctk.CTkOptionMenu(top_frame, values=["Todos", "Activo", "Inactivo"], command=self.buscar_clientes)
        self.opt_estado.pack(side="left", padx=10)
        
        btn_buscar = ctk.CTkButton(top_frame, text="Buscar", width=100, command=self.buscar_clientes)
        btn_buscar.pack(side="left", padx=10)
        
        # Contenedor de la tabla
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("cedula", "nombres", "apellidos", "telefono", "estado")
        self.tree_clientes = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree_clientes.heading("cedula", text="Cédula / RUC")
        self.tree_clientes.heading("nombres", text="Nombres")
        self.tree_clientes.heading("apellidos", text="Apellidos")
        self.tree_clientes.heading("telefono", text="Teléfono")
        self.tree_clientes.heading("estado", text="Estado")
        
        self.tree_clientes.column("cedula", width=120, anchor="center")
        self.tree_clientes.column("nombres", width=180)
        self.tree_clientes.column("apellidos", width=180)
        self.tree_clientes.column("telefono", width=120, anchor="center")
        self.tree_clientes.column("estado", width=100, anchor="center")
        
        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_clientes.yview)
        self.tree_clientes.configure(yscrollcommand=scrollbar.set)
        
        self.tree_clientes.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Evento de selección para informar al controlador
        self.tree_clientes.bind("<<TreeviewSelect>>", self.on_cliente_seleccionado)
        
        # Barra inferior de acciones
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=10, pady=10)
        
        btn_editar = ctk.CTkButton(bottom_frame, text="Editar Datos", command=self.solicitar_edicion)
        btn_editar.pack(side="left", padx=10)
        
        btn_inactivar = ctk.CTkButton(bottom_frame, text="Inactivar Cliente", command=self.inactivar_cliente, fg_color="#F39C12", hover_color="#D68910")
        btn_inactivar.pack(side="left", padx=10)
        
        btn_eliminar = ctk.CTkButton(bottom_frame, text="Eliminar", command=self.eliminar_cliente, fg_color="#E74C3C", hover_color="#C0392B")
        btn_eliminar.pack(side="right", padx=10)
        
        self.lbl_alerta = ctk.CTkLabel(bottom_frame, text="", font=("Roboto", 14, "bold"))
        self.lbl_alerta.pack(side="right", padx=20)

    def on_cliente_seleccionado(self, event):
        selected = self.tree_clientes.selection()
        if selected:
            item = self.tree_clientes.item(selected[0])
            cedula = str(item['values'][0])
            nombres = item['values'][1]
            apellidos = item['values'][2]
            
            # Avisar al controlador que se seleccionó un cliente (para el historial)
            self.controller.notificar_cliente_seleccionado(cedula, nombres, apellidos)

    def cargar_tabla_clientes(self, lista_clientes):
        # Limpiar tabla
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)
            
        for c in lista_clientes:
            self.tree_clientes.insert("", "end", values=(c["cedula"], c["nombres"], c["apellidos"], c["telefono"], c["estado"]))

    def buscar_clientes(self, evt=None):
        termino = self.entry_buscar.get().strip().lower()
        criterio = self.opt_criterio.get()
        estado = self.opt_estado.get()
        
        resultados = []
        for c in self.controller.clientes:
            if estado != "Todos" and c["estado"] != estado:
                continue
                
            if termino:
                if criterio == "Cédula/RUC" and termino not in c["cedula"]:
                    continue
                if criterio == "Nombre/Apellido" and termino not in c["nombres"].lower() and termino not in c["apellidos"].lower():
                    continue
                    
            resultados.append(c)
            
        self.cargar_tabla_clientes(resultados)

    def solicitar_edicion(self):
        selected = self.tree_clientes.selection()
        if not selected:
            self.controller.mostrar_alerta(self.lbl_alerta, "Seleccione un cliente de la tabla.", "error")
            return
            
        cedula = str(self.tree_clientes.item(selected[0])['values'][0])
        cliente = next((c for c in self.controller.clientes if c["cedula"] == cedula), None)
        
        if cliente:
            self.controller.editar_cliente(cliente)

    def inactivar_cliente(self):
        selected = self.tree_clientes.selection()
        if not selected:
            self.controller.mostrar_alerta(self.lbl_alerta, "Seleccione un cliente primero.", "error")
            return
            
        cedula = str(self.tree_clientes.item(selected[0])['values'][0])
        cliente = next((c for c in self.controller.clientes if c["cedula"] == cedula), None)
        
        if cliente:
            if getattr(self.controller, "usando_base_datos", False):
                try:
                    cliente["estado"] = "Inactivo"
                    db.actualizar_cliente(cliente)
                    self.controller.actualizar_tablas()
                except Exception as exc:
                    self.controller.mostrar_alerta(self.lbl_alerta, f"Error SQL: {exc}", "error")
                    return
            else:
                cliente["estado"] = "Inactivo"
                self.cargar_tabla_clientes(self.controller.clientes)
            self.controller.mostrar_alerta(self.lbl_alerta, f"Cliente {cliente['nombres']} inactivado.", "info")

    def eliminar_cliente(self):
        selected = self.tree_clientes.selection()
        if not selected:
            self.controller.mostrar_alerta(self.lbl_alerta, "Seleccione un cliente primero.", "error")
            return
            
        cedula = str(self.tree_clientes.item(selected[0])['values'][0])
        cliente = next((c for c in self.controller.clientes if c["cedula"] == cedula), None)
        
        if cliente:
            if cliente["facturas"] > 0:
                self.controller.mostrar_alerta(self.lbl_alerta, f"Error: El cliente tiene {cliente['facturas']} facturas asociadas.", "error")
            else:
                if getattr(self.controller, "usando_base_datos", False):
                    try:
                        db.eliminar_cliente(cedula)
                        self.controller.actualizar_tablas()
                    except Exception as exc:
                        self.controller.mostrar_alerta(self.lbl_alerta, f"Error SQL: {exc}", "error")
                        return
                else:
                    self.controller.clientes.remove(cliente)
                    self.cargar_tabla_clientes(self.controller.clientes)
                self.controller.mostrar_alerta(self.lbl_alerta, "Cliente eliminado exitosamente.", "exito")
