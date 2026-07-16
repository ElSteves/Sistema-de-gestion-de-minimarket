import customtkinter as ctk
from tkinter import ttk
from modulos.db import repositories as db

class TabRegistro(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # --- SECCIÓN 1: PRODUCTOS ---
        frame_productos = ctk.CTkFrame(self)
        frame_productos.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        lbl_titulo_prod = ctk.CTkLabel(frame_productos, text="Registro de Productos", font=("Roboto", 18, "bold"))
        lbl_titulo_prod.grid(row=0, column=0, columnspan=2, pady=(15, 20))
        
        self.entry_codigo = ctk.CTkEntry(frame_productos, placeholder_text="Código de Producto (ej. PROD001)", width=250)
        self.entry_codigo.grid(row=1, column=0, padx=20, pady=10, sticky="w")
        
        self.entry_nombre = ctk.CTkEntry(frame_productos, placeholder_text="Nombre del Producto", width=250)
        self.entry_nombre.grid(row=1, column=1, padx=20, pady=10, sticky="w")
        
        self.entry_codigo_barras = ctk.CTkEntry(frame_productos, placeholder_text="Código de Barras (EAN/UPC)", width=250)
        self.entry_codigo_barras.grid(row=2, column=0, padx=20, pady=10, sticky="w")

        self.entry_desc = ctk.CTkEntry(frame_productos, placeholder_text="Descripción", width=250)
        self.entry_desc.grid(row=2, column=1, padx=20, pady=10, sticky="w")
        
        lbl_cat_form = ctk.CTkLabel(frame_productos, text="Categoría:")
        lbl_cat_form.grid(row=3, column=0, padx=20, pady=(10,0), sticky="w")
        self.combo_cat_form = ctk.CTkComboBox(frame_productos, width=250, values=[])
        self.combo_cat_form.grid(row=4, column=0, padx=20, pady=(0,10), sticky="w")
        
        self.entry_costo = ctk.CTkEntry(frame_productos, placeholder_text="Precio de Costo ($)", width=250)
        self.entry_costo.grid(row=4, column=1, padx=20, pady=(0,10), sticky="w")
        
        self.entry_stock = ctk.CTkEntry(frame_productos, placeholder_text="Stock Inicial", width=250)
        self.entry_stock.grid(row=5, column=0, padx=20, pady=10, sticky="w")
        
        self.entry_stock_min = ctk.CTkEntry(frame_productos, placeholder_text="Stock Mínimo", width=250)
        self.entry_stock_min.grid(row=5, column=1, padx=20, pady=10, sticky="w")
        
        btn_frame_prod = ctk.CTkFrame(frame_productos, fg_color="transparent")
        btn_frame_prod.grid(row=6, column=0, columnspan=2, pady=20)
        
        self.btn_guardar_prod = ctk.CTkButton(btn_frame_prod, text="Guardar Producto", command=self.guardar_producto)
        self.btn_guardar_prod.pack(side="left", padx=10)
        
        self.btn_limpiar_prod = ctk.CTkButton(btn_frame_prod, text="Limpiar", fg_color="#7F8C8D", hover_color="#95A5A6", command=self.limpiar_form_productos)
        self.btn_limpiar_prod.pack(side="left", padx=10)
        
        self.lbl_alerta_prod = ctk.CTkLabel(frame_productos, text="", font=("Roboto", 13, "bold"))
        self.lbl_alerta_prod.grid(row=7, column=0, columnspan=2, pady=5)
        
        # --- SECCIÓN 2: CATEGORÍAS ---
        frame_cats = ctk.CTkFrame(self)
        frame_cats.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        lbl_titulo_cat = ctk.CTkLabel(frame_cats, text="Gestión de Categorías", font=("Roboto", 18, "bold"))
        lbl_titulo_cat.pack(pady=(15, 20))
        
        input_cat_frame = ctk.CTkFrame(frame_cats, fg_color="transparent")
        input_cat_frame.pack(fill="x", padx=15, pady=5)
        
        self.entry_cat_nueva = ctk.CTkEntry(input_cat_frame, placeholder_text="Nombre nueva categoría...", width=200)
        self.entry_cat_nueva.pack(side="left", padx=(0, 10))
        
        btn_crear_cat = ctk.CTkButton(input_cat_frame, text="Crear", width=80, command=self.crear_categoria)
        btn_crear_cat.pack(side="left")
        
        self.tree_cats = ttk.Treeview(frame_cats, columns=("id", "nombre"), show="headings", height=8)
        self.tree_cats.heading("id", text="ID")
        self.tree_cats.heading("nombre", text="Categoría")
        self.tree_cats.column("id", width=50, anchor="center")
        self.tree_cats.column("nombre", width=200)
        self.tree_cats.pack(fill="both", expand=True, padx=15, pady=15)
        
        btn_frame_cat = ctk.CTkFrame(frame_cats, fg_color="transparent")
        btn_frame_cat.pack(pady=10)
        
        btn_eliminar_cat = ctk.CTkButton(btn_frame_cat, text="Eliminar", fg_color="#E74C3C", hover_color="#C0392B", width=100, command=self.eliminar_categoria)
        btn_eliminar_cat.pack(side="left", padx=10)
        
        self.lbl_alerta_cat = ctk.CTkLabel(frame_cats, text="", font=("Roboto", 13, "bold"))
        self.lbl_alerta_cat.pack(pady=5)

    def limpiar_form_productos(self):
        self.entry_codigo.delete(0, 'end')
        self.entry_codigo_barras.delete(0, 'end')
        self.entry_nombre.delete(0, 'end')
        self.entry_desc.delete(0, 'end')
        self.entry_costo.delete(0, 'end')
        self.entry_stock.delete(0, 'end')
        self.entry_stock_min.delete(0, 'end')
        if self.controller.categorias:
            self.combo_cat_form.set(self.controller.categorias[0]["nombre"])

    def guardar_producto(self):
        codigo = self.entry_codigo.get().strip().replace("-", "").replace(" ", "").upper()
        codigo_barras = self.entry_codigo_barras.get().strip().replace(" ", "")
        if not codigo_barras:
            codigo_barras = codigo
        nombre = self.entry_nombre.get().strip()
        costo_str = self.entry_costo.get().strip()
        stock_str = self.entry_stock.get().strip()
        stock_min_str = self.entry_stock_min.get().strip()
        
        if not codigo or not nombre or not costo_str or not stock_str or not stock_min_str:
            self.controller.mostrar_alerta(self.lbl_alerta_prod, "Error: Todos los campos son obligatorios.", "error")
            return

        if len(codigo) > 13 or not codigo.isalnum():
            self.controller.mostrar_alerta(
                self.lbl_alerta_prod,
                "Error: El código debe tener máximo 13 letras/números. Use PROD001, no PROD-001.",
                "error",
            )
            return

        if len(codigo_barras) > 50 or not codigo_barras.isalnum():
            self.controller.mostrar_alerta(
                self.lbl_alerta_prod,
                "Error: El código de barras debe tener máximo 50 letras/números.",
                "error",
            )
            return

        if len(nombre) > 30:
            self.controller.mostrar_alerta(self.lbl_alerta_prod, "Error: El nombre debe tener máximo 30 caracteres.", "error")
            return

        if len(self.entry_desc.get().strip()) > 50:
            self.controller.mostrar_alerta(self.lbl_alerta_prod, "Error: La descripción debe tener máximo 50 caracteres.", "error")
            return
            
        if any(p["codigo"] == codigo for p in self.controller.productos):
            self.controller.mostrar_alerta(self.lbl_alerta_prod, f"Error: El código '{codigo}' ya está registrado.", "error")
            return
            
        try:
            costo = float(costo_str)
            stock = int(stock_str)
            stock_min = int(stock_min_str)
            
            if costo <= 0:
                self.controller.mostrar_alerta(self.lbl_alerta_prod, "Error: El Costo debe ser > 0.", "error")
                return
            if stock <= 0:
                self.controller.mostrar_alerta(self.lbl_alerta_prod, "Error: Stock inicial debe ser mayor que 0.", "error")
                return
            if stock_min < 0:
                self.controller.mostrar_alerta(self.lbl_alerta_prod, "Error: Stock mínimo no puede ser negativo.", "error")
                return
                
        except ValueError:
            self.controller.mostrar_alerta(self.lbl_alerta_prod, "Error: Costo debe ser número. Stock debe ser entero.", "error")
            return
            
        nuevo_prod = {
            "codigo": codigo,
            "codigo_barras": codigo_barras,
            "nombre": nombre,
            "descripcion": self.entry_desc.get().strip(),
            "categoria": self.combo_cat_form.get(),
            "costo": costo,
            "stock": stock,
            "stock_minimo": stock_min
        }
        
        if getattr(self.controller, "usando_base_datos", False):
            try:
                db.crear_producto(nuevo_prod)
            except Exception as exc:
                self.controller.mostrar_alerta(self.lbl_alerta_prod, f"Error SQL: {exc}", "error")
                return
        else:
            self.controller.productos.append(nuevo_prod)
        self.controller.mostrar_alerta(self.lbl_alerta_prod, f"Éxito: Producto '{nombre}' guardado.", "exito")
        self.limpiar_form_productos()
        
        self.controller.actualizar_vistas_productos()

    def cargar_tabla_categorias(self):
        for item in self.tree_cats.get_children():
            self.tree_cats.delete(item)
        for c in self.controller.categorias:
            self.tree_cats.insert("", "end", values=(c["id"], c["nombre"]))
            
    def actualizar_combos(self):
        nombres_cat = [c["nombre"] for c in self.controller.categorias]
        self.combo_cat_form.configure(values=nombres_cat)
        if nombres_cat:
            self.combo_cat_form.set(nombres_cat[0])

    def crear_categoria(self):
        nombre = self.entry_cat_nueva.get().strip()
        if not nombre:
            self.controller.mostrar_alerta(self.lbl_alerta_cat, "Error: Ingrese un nombre.", "error")
            return
            
        if any(c["nombre"].lower() == nombre.lower() for c in self.controller.categorias):
            self.controller.mostrar_alerta(self.lbl_alerta_cat, "Error: La categoría ya existe.", "error")
            return
            
        if getattr(self.controller, "usando_base_datos", False):
            try:
                db.crear_categoria(nombre)
            except Exception as exc:
                self.controller.mostrar_alerta(self.lbl_alerta_cat, f"Error SQL: {exc}", "error")
                return
        else:
            nuevo_id = max([c["id"] for c in self.controller.categorias]) + 1 if self.controller.categorias else 1
            self.controller.categorias.append({"id": nuevo_id, "nombre": nombre})
        self.entry_cat_nueva.delete(0, 'end')
        
        self.controller.mostrar_alerta(self.lbl_alerta_cat, "Éxito: Categoría creada.", "exito")
        self.controller.actualizar_vistas_categorias()

    def eliminar_categoria(self):
        selected = self.tree_cats.selection()
        if not selected:
            self.controller.mostrar_alerta(self.lbl_alerta_cat, "Seleccione una categoría.", "error")
            return
            
        cat_nombre = self.tree_cats.item(selected[0])['values'][1]
        tiene_productos = any(p["categoria"] == cat_nombre for p in self.controller.productos)
        
        if tiene_productos:
            self.controller.mostrar_mensaje_popup("Acción Denegada", f"No se puede eliminar '{cat_nombre}' porque tiene productos asociados.")
            return
            
        if getattr(self.controller, "usando_base_datos", False):
            try:
                cat_id = self.tree_cats.item(selected[0])['values'][0]
                db.eliminar_categoria(cat_id)
            except Exception as exc:
                self.controller.mostrar_alerta(self.lbl_alerta_cat, f"Error SQL: {exc}", "error")
                return
        else:
            self.controller.categorias = [c for c in self.controller.categorias if c["nombre"] != cat_nombre]
        self.controller.actualizar_vistas_categorias()
        self.controller.mostrar_alerta(self.lbl_alerta_cat, "Categoría eliminada.", "exito")
