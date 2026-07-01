import customtkinter as ctk
from tkinter import ttk

class TabConsulta(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        # Barra superior
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        self.entry_buscar_inv = ctk.CTkEntry(top_frame, placeholder_text="Buscar por Código o Nombre...", width=300)
        self.entry_buscar_inv.pack(side="left", padx=(0, 10))
        
        self.combo_filtro_cat = ctk.CTkOptionMenu(top_frame, values=["Todas las Categorías"], command=self.buscar_inventario)
        self.combo_filtro_cat.pack(side="left", padx=10)
        
        btn_buscar = ctk.CTkButton(top_frame, text="Buscar / Filtrar", command=self.buscar_inventario, width=120)
        btn_buscar.pack(side="left", padx=10)
        
        # Leyenda
        leyenda_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        leyenda_frame.pack(side="right", padx=10)
        ctk.CTkLabel(leyenda_frame, text="🔴", text_color="#E74C3C").pack(side="left")
        ctk.CTkLabel(leyenda_frame, text=" = Stock Crítico (<= Mínimo)", font=("Roboto", 12)).pack(side="left")

        # Tabla
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("codigo", "nombre", "categoria", "costo", "stock", "minimo")
        self.tree_inventario = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree_inventario.heading("codigo", text="Código")
        self.tree_inventario.heading("nombre", text="Nombre del Producto")
        self.tree_inventario.heading("categoria", text="Categoría")
        self.tree_inventario.heading("costo", text="Costo ($)")
        self.tree_inventario.heading("stock", text="Stock Actual")
        self.tree_inventario.heading("minimo", text="Stock Mínimo")
        
        self.tree_inventario.column("codigo", width=100, anchor="center")
        self.tree_inventario.column("nombre", width=300)
        self.tree_inventario.column("categoria", width=150, anchor="center")
        self.tree_inventario.column("costo", width=100, anchor="e")
        self.tree_inventario.column("stock", width=120, anchor="center")
        self.tree_inventario.column("minimo", width=120, anchor="center")
        
        self.tree_inventario.tag_configure('critico', foreground='#E74C3C')
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_inventario.yview)
        self.tree_inventario.configure(yscrollcommand=scrollbar.set)
        
        self.tree_inventario.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.lbl_resultados = ctk.CTkLabel(self, text="Resultados: 0", font=("Roboto", 12, "bold"))
        self.lbl_resultados.pack(pady=5, anchor="w", padx=20)

    def actualizar_combos(self):
        nombres_cat = [c["nombre"] for c in self.controller.categorias]
        filtros = ["Todas las Categorías"] + nombres_cat
        self.combo_filtro_cat.configure(values=filtros)
        self.combo_filtro_cat.set("Todas las Categorías")

    def cargar_tabla_inventario(self, lista):
        for item in self.tree_inventario.get_children():
            self.tree_inventario.delete(item)
            
        for p in lista:
            es_critico = p["stock"] <= p["stock_minimo"]
            tags = ('critico',) if es_critico else ()
            costo_fmt = f"${p['costo']:.2f}"
            stock_display = f"{p['stock']} ⚠️" if es_critico else p["stock"]
            
            self.tree_inventario.insert("", "end", values=(p["codigo"], p["nombre"], p["categoria"], costo_fmt, stock_display, p["stock_minimo"]), tags=tags)
            
        self.lbl_resultados.configure(text=f"Mostrando: {len(lista)} producto(s)")

    def buscar_inventario(self, evt=None):
        termino = self.entry_buscar_inv.get().strip().lower()
        cat_filtro = self.combo_filtro_cat.get()
        
        resultados = []
        for p in self.controller.productos:
            if cat_filtro != "Todas las Categorías" and p["categoria"] != cat_filtro:
                continue
                
            if termino:
                if termino not in p["codigo"].lower() and termino not in p["nombre"].lower():
                    continue
                    
            resultados.append(p)
            
        self.cargar_tabla_inventario(resultados)
