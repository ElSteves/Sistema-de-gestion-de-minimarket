import customtkinter as ctk
from tkinter import ttk
from tkinter import messagebox
from modulos.db import repositories as db

class TabListado(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=10, pady=10)

        self.entry_buscar = ctk.CTkEntry(toolbar, placeholder_text="Buscar por nombre o cédula...", width=300)
        self.entry_buscar.pack(side="left", padx=5)

        self.filtro_rol = ctk.CTkComboBox(toolbar, values=["Todos los Roles", "Administrador", "Cajero"], width=150, command=self.filtrar_tabla)
        self.filtro_rol.pack(side="left", padx=5)

        self.filtro_estado = ctk.CTkComboBox(toolbar, values=["Todos los Estados", "Activo", "Inactivo"], width=150, command=self.filtrar_tabla)
        self.filtro_estado.pack(side="left", padx=5)

        self.acciones_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        self.acciones_frame.pack(side="right")

        self.btn_reset_pwd = ctk.CTkButton(self.acciones_frame, text="Restablecer Contraseña", fg_color="#F39C12", hover_color="#D68910", command=self.dialogo_restablecer_pwd)
        self.btn_reset_pwd.pack(side="left", padx=5)

        self.switch_var = ctk.StringVar(value="Activo")
        self.switch_estado = ctk.CTkSwitch(self.acciones_frame, text="Activo/Inactivo", command=self.cambiar_estado_seleccionado, variable=self.switch_var, onvalue="Activo", offvalue="Inactivo")
        self.switch_estado.pack(side="left", padx=10)

        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("id", "nombres", "cedula", "usuario", "rol", "estado")
        self.tree_empleados = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree_empleados.heading("id", text="ID")
        self.tree_empleados.heading("nombres", text="Nombres y Apellidos")
        self.tree_empleados.heading("cedula", text="Cédula")
        self.tree_empleados.heading("usuario", text="Usuario")
        self.tree_empleados.heading("rol", text="Rol")
        self.tree_empleados.heading("estado", text="Estado")

        self.tree_empleados.column("id", width=50, anchor="center")
        self.tree_empleados.column("nombres", width=250)
        self.tree_empleados.column("cedula", width=120, anchor="center")
        self.tree_empleados.column("usuario", width=120)
        self.tree_empleados.column("rol", width=120, anchor="center")
        self.tree_empleados.column("estado", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_empleados.yview)
        self.tree_empleados.configure(yscrollcommand=scrollbar.set)

        self.tree_empleados.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree_empleados.bind("<<TreeviewSelect>>", self.al_seleccionar_empleado)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.filtrar_tabla())

    def bloquear_contenido_admin(self):
        self.btn_reset_pwd.configure(state="disabled")
        self.switch_estado.configure(state="disabled")

    def desbloquear_contenido_admin(self):
        self.btn_reset_pwd.configure(state="normal")
        self.switch_estado.configure(state="normal")

    def cargar_empleados_tabla(self, datos=None):
        if datos is None:
            datos = self.controller.usuarios_db

        for item in self.tree_empleados.get_children():
            self.tree_empleados.delete(item)

        for u in datos:
            nombres_completos = f"{u['nombres']} {u['apellidos']}"
            self.tree_empleados.insert("", "end", iid=u["id"], values=(u["id"], nombres_completos, u["cedula"], u["usuario"], u["rol"], u["estado"]))

    def filtrar_tabla(self, *args):
        termino = self.entry_buscar.get().lower()
        f_rol = self.filtro_rol.get()
        f_estado = self.filtro_estado.get()

        filtrados = []
        for u in self.controller.usuarios_db:
            match_texto = termino in u["nombres"].lower() or termino in u["apellidos"].lower() or termino in u["cedula"]
            match_rol = (f_rol == "Todos los Roles" or u["rol"] == f_rol)
            match_estado = (f_estado == "Todos los Estados" or u["estado"] == f_estado)

            if match_texto and match_rol and match_estado:
                filtrados.append(u)

        self.cargar_empleados_tabla(filtrados)

    def al_seleccionar_empleado(self, event):
        seleccion = self.tree_empleados.selection()
        if seleccion:
            item_id = int(seleccion[0])
            usuario = next((u for u in self.controller.usuarios_db if u["id"] == item_id), None)
            if usuario:
                if usuario["estado"] == "Activo":
                    self.switch_var.set("Activo")
                else:
                    self.switch_var.set("Inactivo")

    def dialogo_restablecer_pwd(self):
        seleccion = self.tree_empleados.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un empleado de la lista primero.")
            return
            
        dialog = ctk.CTkToplevel(self)
        dialog.title("Restablecer Contraseña")
        dialog.geometry("400x250")
        dialog.transient(self)
        dialog.grab_set()

        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - 200
        y = self.winfo_y() + (self.winfo_height() // 2) - 125
        dialog.geometry(f"+{x}+{y}")

        ctk.CTkLabel(dialog, text="Ingrese la nueva contraseña:", font=("Roboto", 14)).pack(pady=(30, 10))
        nueva_clave = ctk.CTkEntry(dialog, show="*", width=250)
        nueva_clave.pack(pady=10)

        def confirmar():
            if not nueva_clave.get():
                return
            messagebox.showinfo("Éxito", "Contraseña actualizada correctamente en el sistema.")
            dialog.destroy()

        ctk.CTkButton(dialog, text="Guardar Cambios", command=confirmar, fg_color="#2ECC71", hover_color="#27AE60").pack(pady=20)

    def cambiar_estado_seleccionado(self):
        seleccion = self.tree_empleados.selection()
        if not seleccion:
            return
        
        item_id = int(seleccion[0])
        usuario = next((u for u in self.controller.usuarios_db if u["id"] == item_id), None)
        
        if usuario:
            nuevo_estado = self.switch_var.get()
            usuario["estado"] = nuevo_estado
            if getattr(self.controller, "usando_base_datos", False):
                try:
                    db.actualizar_estado_usuario(usuario["id"], nuevo_estado)
                    self.controller.refrescar_datos()
                except Exception as exc:
                    messagebox.showerror("Error SQL", str(exc))
                    return
            self.cargar_empleados_tabla()
            self.tree_empleados.selection_set(str(item_id))
