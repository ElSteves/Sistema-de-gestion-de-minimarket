import customtkinter as ctk
from modulos.db import repositories as db

class TabRegistro(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        form_frame = ctk.CTkFrame(self, fg_color="transparent")
        form_frame.grid(row=0, column=0, columnspan=2, pady=20)
        
        ctk.CTkLabel(form_frame, text="Datos del Proveedor", font=("Roboto", 20, "bold")).grid(row=0, column=0, columnspan=2, pady=(10, 20))
        
        self.entry_ruc = ctk.CTkEntry(form_frame, placeholder_text="Número de RUC (13 dígitos)", width=350)
        self.entry_ruc.grid(row=1, column=0, columnspan=2, padx=10, pady=10)
        
        self.entry_razon = ctk.CTkEntry(form_frame, placeholder_text="Razón Social / Nombre Comercial", width=350)
        self.entry_razon.grid(row=2, column=0, columnspan=2, padx=10, pady=10)
        
        self.entry_telefono = ctk.CTkEntry(form_frame, placeholder_text="Teléfono de Contacto", width=170)
        self.entry_telefono.grid(row=3, column=0, padx=(10, 5), pady=10, sticky="e")
        
        self.entry_correo = ctk.CTkEntry(form_frame, placeholder_text="Correo Electrónico", width=170)
        self.entry_correo.grid(row=3, column=1, padx=(5, 10), pady=10, sticky="w")
        
        self.entry_direccion = ctk.CTkEntry(form_frame, placeholder_text="Dirección de la Empresa", width=170)
        self.entry_direccion.grid(row=4, column=0, padx=(10, 5), pady=10, sticky="e")
        
        self.entry_ciudad = ctk.CTkEntry(form_frame, placeholder_text="Ciudad", width=170)
        self.entry_ciudad.grid(row=4, column=1, padx=(5, 10), pady=10, sticky="w")
        
        estado_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        estado_frame.grid(row=5, column=0, columnspan=2, pady=15)
        
        ctk.CTkLabel(estado_frame, text="Estado:").pack(side="left", padx=10)
        self.seg_estado = ctk.CTkSegmentedButton(estado_frame, values=["Activo", "Inactivo"])
        self.seg_estado.set("Activo")
        self.seg_estado.pack(side="left", padx=10)
        
        botones_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        botones_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        self.btn_registrar = ctk.CTkButton(botones_frame, text="Registrar Proveedor", command=self.registrar_proveedor, height=40)
        self.btn_registrar.pack(side="left", padx=10)
        
        self.btn_actualizar = ctk.CTkButton(botones_frame, text="Actualizar Información", command=self.actualizar_proveedor, height=40, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"), state="disabled")
        self.btn_actualizar.pack(side="left", padx=10)

        self.btn_cancelar = ctk.CTkButton(botones_frame, text="Cancelar / Limpiar", command=self.limpiar_formulario, height=40, fg_color="#E74C3C", hover_color="#C0392B")
        self.btn_cancelar.pack(side="left", padx=10)
        
        self.lbl_alerta = ctk.CTkLabel(form_frame, text="", font=("Roboto", 14, "bold"))
        self.lbl_alerta.grid(row=7, column=0, columnspan=2, pady=10)

    def limpiar_formulario(self):
        self.entry_ruc.configure(state="normal")
        self.entry_ruc.delete(0, 'end')
        self.entry_razon.delete(0, 'end')
        self.entry_telefono.delete(0, 'end')
        self.entry_correo.delete(0, 'end')
        self.entry_direccion.delete(0, 'end')
        self.entry_ciudad.delete(0, 'end')
        self.seg_estado.set("Activo")
        self.btn_registrar.configure(state="normal")
        self.btn_actualizar.configure(state="disabled")

    def cargar_datos_para_edicion(self, proveedor):
        self.limpiar_formulario()
        self.entry_ruc.insert(0, proveedor["ruc"])
        self.entry_ruc.configure(state="disabled") 
        self.entry_razon.insert(0, proveedor["razon_social"])
        self.entry_telefono.insert(0, proveedor["telefono"])
        self.entry_correo.insert(0, proveedor["correo"])
        self.entry_direccion.insert(0, proveedor["direccion"])
        self.entry_ciudad.insert(0, proveedor["ciudad"])
        self.seg_estado.set(proveedor["estado"])
        self.btn_registrar.configure(state="disabled")
        self.btn_actualizar.configure(state="normal")

    def registrar_proveedor(self):
        ruc = self.entry_ruc.get().strip()
        razon = self.entry_razon.get().strip()
        
        if not ruc or not razon:
            self.controller.mostrar_alerta(self.lbl_alerta, "Error: El RUC y la Razón Social son campos obligatorios.", "error")
            return
            
        if not ruc.isdigit() or len(ruc) != 13:
             self.controller.mostrar_alerta(self.lbl_alerta, "Error: El formato del RUC no es válido (Debe tener 13 dígitos).", "error")
             return
            
        if any(p["ruc"] == ruc for p in self.controller.proveedores):
            self.controller.mostrar_alerta(self.lbl_alerta, "Error: El RUC ya está registrado en el sistema.", "error")
            return
            
        nuevo_proveedor = {
            "ruc": ruc,
            "razon_social": razon,
            "telefono": self.entry_telefono.get().strip(),
            "correo": self.entry_correo.get().strip(),
            "direccion": self.entry_direccion.get().strip(),
            "ciudad": self.entry_ciudad.get().strip(),
            "estado": self.seg_estado.get(),
            "historial_ingresos": 0
        }
        
        if getattr(self.controller, "usando_base_datos", False):
            try:
                db.crear_proveedor(nuevo_proveedor)
            except Exception as exc:
                self.controller.mostrar_alerta(self.lbl_alerta, f"Error SQL: {exc}", "error")
                return
        else:
            self.controller.proveedores.append(nuevo_proveedor)
        self.controller.mostrar_alerta(self.lbl_alerta, f"Éxito: Proveedor '{razon}' registrado correctamente.", "exito")
        self.limpiar_formulario()
        self.controller.actualizar_vistas_proveedores()

    def actualizar_proveedor(self):
        ruc = self.entry_ruc.get().strip()
        proveedor = next((p for p in self.controller.proveedores if p["ruc"] == ruc), None)
        
        if not proveedor:
            self.controller.mostrar_alerta(self.lbl_alerta, "Error crítico: Proveedor no encontrado.", "error")
            return
            
        proveedor["razon_social"] = self.entry_razon.get().strip()
        proveedor["telefono"] = self.entry_telefono.get().strip()
        proveedor["correo"] = self.entry_correo.get().strip()
        proveedor["direccion"] = self.entry_direccion.get().strip()
        proveedor["ciudad"] = self.entry_ciudad.get().strip()
        proveedor["estado"] = self.seg_estado.get()

        if getattr(self.controller, "usando_base_datos", False):
            try:
                db.actualizar_proveedor(proveedor)
            except Exception as exc:
                self.controller.mostrar_alerta(self.lbl_alerta, f"Error SQL: {exc}", "error")
                return
        
        self.controller.mostrar_alerta(self.lbl_alerta, "Éxito: Proveedor actualizado correctamente.", "exito")
        self.limpiar_formulario()
        self.controller.actualizar_vistas_proveedores()
