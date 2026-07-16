import customtkinter as ctk
from modulos.db import repositories as db


def cedula_ecuatoriana_valida(cedula):
    """Valida una cédula ecuatoriana con su dígito verificador."""
    if len(cedula) != 10 or not cedula.isdigit():
        return False

    provincia = int(cedula[:2])
    tercer_digito = int(cedula[2])
    if not 1 <= provincia <= 24 or not 0 <= tercer_digito <= 5:
        return False

    suma = 0
    for posicion, caracter in enumerate(cedula[:9], start=1):
        digito = int(caracter)
        valor = digito * 2 if posicion % 2 == 1 else digito
        suma += valor - 9 if valor >= 10 else valor

    verificador = (10 - (suma % 10)) % 10
    return verificador == int(cedula[-1])
class TabRegistro(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller # Referencia al contenedor principal (main_clientes)
        
        self.setup_ui()

    def setup_ui(self):
        # Centrar el contenido con grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        self.grid_columnconfigure(3, weight=1)
        
        # Contenedor central
        form_frame = ctk.CTkFrame(self, fg_color="transparent")
        form_frame.grid(row=0, column=0, columnspan=4, pady=20)
        
        # Título
        lbl_titulo = ctk.CTkLabel(form_frame, text="Datos del Cliente", font=("Roboto", 20, "bold"))
        lbl_titulo.grid(row=0, column=0, columnspan=2, pady=(10, 20))
        
        # Campos de texto
        self.entry_cedula = ctk.CTkEntry(form_frame, placeholder_text="Número de Cédula / RUC", width=350)
        self.entry_cedula.grid(row=1, column=0, columnspan=2, padx=10, pady=10)

        self.btn_validar_cedula = ctk.CTkButton(
            form_frame,
            text="Validar",
            width=90,
            command=self.validar_cedula,
        )
        self.btn_validar_cedula.grid(row=1, column=2, padx=(0, 10), pady=10)
        
        self.entry_nombres = ctk.CTkEntry(form_frame, placeholder_text="Nombres", width=170)
        self.entry_nombres.grid(row=2, column=0, padx=(10, 5), pady=10)
        
        self.entry_apellidos = ctk.CTkEntry(form_frame, placeholder_text="Apellidos", width=170)
        self.entry_apellidos.grid(row=2, column=1, padx=(5, 10), pady=10)
        
        self.entry_telefono = ctk.CTkEntry(form_frame, placeholder_text="Teléfono", width=170)
        self.entry_telefono.grid(row=3, column=0, padx=(10, 5), pady=10)
        
        self.entry_correo = ctk.CTkEntry(form_frame, placeholder_text="Correo Electrónico", width=170)
        self.entry_correo.grid(row=3, column=1, padx=(5, 10), pady=10)
        
        self.entry_direccion = ctk.CTkEntry(form_frame, placeholder_text="Dirección Domiciliaria", width=350)
        self.entry_direccion.grid(row=4, column=0, columnspan=2, padx=10, pady=10)
        
        # Switch Estado
        estado_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        estado_frame.grid(row=5, column=0, columnspan=2, pady=10)
        
        lbl_estado = ctk.CTkLabel(estado_frame, text="Estado en Sistema:")
        lbl_estado.pack(side="left", padx=10)
        self.switch_estado = ctk.CTkSwitch(estado_frame, text="Activo")
        self.switch_estado.select() # Activo por defecto
        self.switch_estado.pack(side="left", padx=10)
        
        # Botones de Acción
        botones_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        botones_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        self.btn_registrar = ctk.CTkButton(botones_frame, text="Registrar Cliente", command=self.registrar_cliente, height=40)
        self.btn_registrar.pack(side="left", padx=10)
        
        self.btn_guardar = ctk.CTkButton(botones_frame, text="Guardar Cambios", command=self.guardar_cambios, 
                                         height=40, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"), state="disabled")
        self.btn_guardar.pack(side="left", padx=10)

        self.btn_cancelar = ctk.CTkButton(botones_frame, text="Cancelar", command=self.limpiar_formulario, 
                                         height=40, fg_color="#E74C3C", hover_color="#C0392B", width=80)
        self.btn_cancelar.pack(side="left", padx=10)
        
        # Etiqueta de alertas exclusiva de esta pestaña
        self.lbl_alerta = ctk.CTkLabel(form_frame, text="", font=("Roboto", 14, "bold"))
        self.lbl_alerta.grid(row=7, column=0, columnspan=2, pady=5)

    def limpiar_formulario(self):
        self.entry_cedula.configure(state="normal")
        self.entry_cedula.delete(0, 'end')
        self.entry_nombres.delete(0, 'end')
        self.entry_apellidos.delete(0, 'end')
        self.entry_telefono.delete(0, 'end')
        self.entry_correo.delete(0, 'end')
        self.entry_direccion.delete(0, 'end')
        self.switch_estado.select()
        self.lbl_alerta.configure(text="")
        self.btn_registrar.configure(state="normal")
        self.btn_guardar.configure(state="disabled")
        
    def cargar_datos_para_edicion(self, cliente):
        self.limpiar_formulario()
        self.entry_cedula.insert(0, cliente["cedula"])
        self.entry_cedula.configure(state="disabled") # No permitir cambiar cédula
        
        self.entry_nombres.insert(0, cliente["nombres"])
        self.entry_apellidos.insert(0, cliente["apellidos"])
        self.entry_telefono.insert(0, cliente["telefono"])
        self.entry_correo.insert(0, cliente["correo"])
        self.entry_direccion.insert(0, cliente["direccion"])
        
        if cliente["estado"] == "Activo":
            self.switch_estado.select()
        else:
            self.switch_estado.deselect()
            
        self.btn_registrar.configure(state="disabled")
        self.btn_guardar.configure(state="normal")

    def validar_cedula(self):
        cedula = self.entry_cedula.get().strip()
        if cedula_ecuatoriana_valida(cedula):
            self.controller.mostrar_alerta(
                self.lbl_alerta,
                "Cédula válida.",
                "exito",
            )
            return True

        self.controller.mostrar_alerta(
            self.lbl_alerta,
            "Cédula inválida. Verifique los 10 dígitos y el dígito verificador.",
            "error",
        )
        return False

    def registrar_cliente(self):
        cedula = self.entry_cedula.get().strip()
        nombres = self.entry_nombres.get().strip()
        apellidos = self.entry_apellidos.get().strip()
        
        if not cedula or not nombres or not apellidos:
            self.controller.mostrar_alerta(self.lbl_alerta, "Error: Cédula, Nombres y Apellidos son obligatorios.", "error")
            return
            
        if not cedula_ecuatoriana_valida(cedula):
             self.controller.mostrar_alerta(self.lbl_alerta, "Error: La cédula ecuatoriana no es válida.", "error")
             return
            
        if any(c["cedula"] == cedula for c in self.controller.clientes):
            self.controller.mostrar_alerta(self.lbl_alerta, "Error: El número de cédula ya está registrado.", "error")
            return
            
        nuevo_cliente = {
            "cedula": cedula,
            "nombres": nombres,
            "apellidos": apellidos,
            "telefono": self.entry_telefono.get().strip(),
            "correo": self.entry_correo.get().strip(),
            "direccion": self.entry_direccion.get().strip(),
            "estado": "Activo" if self.switch_estado.get() == 1 else "Inactivo",
            "facturas": 0
        }
        
        if getattr(self.controller, "usando_base_datos", False):
            try:
                db.crear_cliente(nuevo_cliente)
            except Exception as exc:
                self.controller.mostrar_alerta(self.lbl_alerta, f"Error SQL: {exc}", "error")
                return
        else:
            self.controller.clientes.append(nuevo_cliente)
        self.controller.mostrar_alerta(self.lbl_alerta, "¡Cliente registrado con éxito!", "exito")
        self.limpiar_formulario()
        self.controller.actualizar_tablas()

    def guardar_cambios(self):
        cedula = self.entry_cedula.get().strip()
        cliente = next((c for c in self.controller.clientes if c["cedula"] == cedula), None)
        
        if not cliente:
            self.controller.mostrar_alerta(self.lbl_alerta, "Error crítico: Cliente no encontrado.", "error")
            return
            
        cliente["nombres"] = self.entry_nombres.get().strip()
        cliente["apellidos"] = self.entry_apellidos.get().strip()
        cliente["telefono"] = self.entry_telefono.get().strip()
        cliente["correo"] = self.entry_correo.get().strip()
        cliente["direccion"] = self.entry_direccion.get().strip()
        cliente["estado"] = "Activo" if self.switch_estado.get() == 1 else "Inactivo"

        if getattr(self.controller, "usando_base_datos", False):
            try:
                db.actualizar_cliente(cliente)
            except Exception as exc:
                self.controller.mostrar_alerta(self.lbl_alerta, f"Error SQL: {exc}", "error")
                return
        
        self.controller.mostrar_alerta(self.lbl_alerta, "Cambios guardados correctamente.", "exito")
        self.limpiar_formulario()
        self.controller.actualizar_tablas()
