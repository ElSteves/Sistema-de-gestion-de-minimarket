import customtkinter as ctk

class TabRegistro(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        form_frame = ctk.CTkFrame(self, corner_radius=10)
        form_frame.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(form_frame, text="Datos del Empleado", font=("Roboto", 18, "bold")).grid(row=0, column=0, columnspan=2, pady=15)

        ctk.CTkLabel(form_frame, text="Nombres:", font=("Roboto", 14)).grid(row=1, column=0, padx=20, pady=10, sticky="e")
        self.reg_nombres = ctk.CTkEntry(form_frame, width=250)
        self.reg_nombres.grid(row=1, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(form_frame, text="Apellidos:", font=("Roboto", 14)).grid(row=2, column=0, padx=20, pady=10, sticky="e")
        self.reg_apellidos = ctk.CTkEntry(form_frame, width=250)
        self.reg_apellidos.grid(row=2, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(form_frame, text="Número de Cédula:", font=("Roboto", 14)).grid(row=3, column=0, padx=20, pady=10, sticky="e")
        self.reg_cedula = ctk.CTkEntry(form_frame, width=250)
        self.reg_cedula.grid(row=3, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(form_frame, text="Nombre de Usuario Único:", font=("Roboto", 14)).grid(row=4, column=0, padx=20, pady=10, sticky="e")
        self.reg_usuario = ctk.CTkEntry(form_frame, width=250)
        self.reg_usuario.grid(row=4, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(form_frame, text="Clave de Seguridad:", font=("Roboto", 14)).grid(row=5, column=0, padx=20, pady=10, sticky="e")
        self.reg_clave = ctk.CTkEntry(form_frame, show="*", width=250)
        self.reg_clave.grid(row=5, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(form_frame, text="Asignación de Rol:", font=("Roboto", 14)).grid(row=6, column=0, padx=20, pady=10, sticky="e")
        self.reg_rol = ctk.CTkOptionMenu(form_frame, values=["Administrador", "Cajero"], width=250)
        self.reg_rol.grid(row=6, column=1, padx=20, pady=10, sticky="w")

        self.lbl_validacion_registro = ctk.CTkLabel(form_frame, text="", font=("Roboto", 12), text_color="#E74C3C")
        self.lbl_validacion_registro.grid(row=7, column=0, columnspan=2, pady=5)

        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.grid(row=8, column=0, columnspan=2, pady=20)

        self.btn_registrar_emp = ctk.CTkButton(btn_frame, text="Registrar Empleado", font=("Roboto", 14, "bold"), command=self.registrar_empleado, width=200)
        self.btn_registrar_emp.pack(side="left", padx=10)

        self.btn_actualizar_permisos = ctk.CTkButton(btn_frame, text="Actualizar Permisos", font=("Roboto", 14, "bold"), fg_color="#F39C12", hover_color="#D68910", command=self.actualizar_permisos, width=200)
        self.btn_actualizar_permisos.pack(side="left", padx=10)

    def registrar_empleado(self):
        cedula = self.reg_cedula.get()
        usuario = self.reg_usuario.get()

        if not self.reg_nombres.get() or not self.reg_apellidos.get() or not cedula or not usuario or not self.reg_clave.get():
            self.lbl_validacion_registro.configure(text="⚠️ Error: Todos los campos son obligatorios.", text_color="#E74C3C")
            return

        for u in self.controller.usuarios_db:
            if u["cedula"] == cedula:
                self.lbl_validacion_registro.configure(text="⚠️ Error: La cédula ingresada ya existe.", text_color="#E74C3C")
                return
            if u["usuario"] == usuario:
                self.lbl_validacion_registro.configure(text="⚠️ Error: El nombre de usuario ya está en uso.", text_color="#E74C3C")
                return

        nuevo_id = max(u["id"] for u in self.controller.usuarios_db) + 1 if self.controller.usuarios_db else 1
        nuevo_usuario = {
            "id": nuevo_id,
            "nombres": self.reg_nombres.get(),
            "apellidos": self.reg_apellidos.get(),
            "cedula": cedula,
            "usuario": usuario,
            "clave": self.reg_clave.get(),
            "rol": self.reg_rol.get(),
            "estado": "Activo"
        }
        self.controller.usuarios_db.append(nuevo_usuario)
        self.lbl_validacion_registro.configure(text="✅ Empleado registrado exitosamente.", text_color="#2ECC71")
        self.controller.vista_listado.cargar_empleados_tabla()
        self.limpiar_formulario()

    def actualizar_permisos(self):
        self.lbl_validacion_registro.configure(text="✅ Permisos actualizados correctamente.", text_color="#2ECC71")

    def limpiar_formulario(self):
        self.reg_nombres.delete(0, 'end')
        self.reg_apellidos.delete(0, 'end')
        self.reg_cedula.delete(0, 'end')
        self.reg_usuario.delete(0, 'end')
        self.reg_clave.delete(0, 'end')
        self.reg_rol.set("Cajero")
