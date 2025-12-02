import customtkinter as ctk
import numpy as np
import re
from functools import partial 

class VectoresFrame(ctk.CTkFrame):
    def __init__(self, master, menu_command=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.menu_command = menu_command
        self.max_dim = 6 
        
        # Almacenamiento de entradas
        self.entries_A = []
        self.entries_u = []
        self.entries_v = []
        self.entries_x = []
        
        # --- Configuración de Layout ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1) 

        # --- Fila 0: Título y Botón de Menú ---
        ctk.CTkLabel(self, text="🧠 Propiedades y Operaciones de Vectores y Matrices", 
                     font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        if self.menu_command:
            ctk.CTkButton(self, text="🏠 Menú Principal", command=lambda: self.menu_command("dashboard")).grid(
                row=0, column=0, padx=20, pady=10, sticky="e"
            )

        # --- Fila 1: Contenedor de Entradas (Matriz A, Vectores, Expresiones) ---
        self.input_container = ctk.CTkFrame(self)
        self.input_container.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.input_container.grid_columnconfigure((0, 1, 2, 3), weight=1) 
        
        current_col = 0
        
        # 1. Panel Matriz A (N x M)
        self._crear_matriz_principal_panel(self.input_container, current_col)
        current_col += 1

        # 2. Panel de Vectores (u, v, x)
        self._crear_vectores_panel(self.input_container, current_col)
        current_col += 1
        
        # 3. Panel de Expresión y Resultado (Ocupa las dos columnas restantes)
        self._crear_expresion_y_resultado_panel(self.input_container, current_col, 2)
        
        # Inicialización de la Matriz A (3x3) y Vectores (3x1)
        self._regenerar_matriz_A()
        self._regenerar_vectores(3)

        # --- Área de Resultados (Fila 2 y 3) ---
        ctk.CTkLabel(self, text="🔍 Pasos y Verificación:", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, padx=20, pady=5, sticky="w")
        self.results_textbox = ctk.CTkTextbox(self, width=800, height=400)
        self.results_textbox.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")

    def _create_matrix_input_grid(self, parent, rows, cols, name, start_row, start_col=0, default_val="0"):
        """Crea una cuadrícula de entradas para una matriz pequeña y retorna las entries."""
        
        entries = []
        for i in range(rows):
            row_entries = []
            for j in range(cols):
                entry = ctk.CTkEntry(parent, width=40, justify='center')
                entry.insert(0, default_val)
                entry.grid(row=start_row + i, column=start_col + j, padx=1, pady=1)
                row_entries.append(entry)
            entries.append(row_entries)
        return entries

    def _parse_matrix(self, entries):
        """Lee y convierte las entradas a NumPy array, manteniendo la forma Nx1 para vectores."""
        try:
            data = [[float(e.get()) for e in row] for row in entries]
            if not data or not data[0]:
                raise ValueError("No se encontraron datos.")
                
            np_array = np.array(data)
            
            # Asegurar que los vectores columna sigan siendo Nx1
            if np_array.shape[1] == 1:
                return np_array.reshape(-1, 1) 
            
            return np_array
        except ValueError as e:
            self.results_textbox.insert("end", f"Error de parsing: {e}\n")
            raise ValueError("Valores no numéricos detectados.")
        except Exception:
             raise ValueError("Matriz vacía o error de formato.")

    # --- SETUP PANELES ---

    def _crear_matriz_principal_panel(self, master, col):
        panel = ctk.CTkFrame(master)
        panel.grid(row=0, column=col, padx=10, pady=10, sticky="n")
        
        ctk.CTkLabel(panel, text="Matriz Principal A (N x M)", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=4, pady=5)
        
        # Controles de Dimensión
        dim_frame = ctk.CTkFrame(panel, fg_color="transparent")
        dim_frame.grid(row=1, column=0, columnspan=4, pady=5, sticky="w")
        
        ctk.CTkLabel(dim_frame, text="Filas (n):").pack(side="left")
        self.nA_entry = ctk.CTkEntry(dim_frame, width=40); self.nA_entry.insert(0, "3"); self.nA_entry.pack(side="left", padx=2)
        ctk.CTkLabel(dim_frame, text="Cols (m):").pack(side="left", padx=(10, 0))
        self.mA_entry = ctk.CTkEntry(dim_frame, width=40); self.mA_entry.insert(0, "3"); self.mA_entry.pack(side="left", padx=2)
        
        ctk.CTkButton(dim_frame, text="Generar", command=self._regenerar_matriz_A).pack(side="left", padx=10)
        
        # Contenedor de Entradas de Matriz
        self.A_input_frame = ctk.CTkFrame(panel)
        self.A_input_frame.grid(row=2, column=0, columnspan=4, padx=5, pady=5)
        
        # Botón para regenerar vectores
        ctk.CTkButton(panel, text="Ajustar Vectores (u, v, x) a N", 
                      command=lambda: self._regenerar_vectores(int(self.nA_entry.get()))).grid(row=3, column=0, columnspan=4, pady=(10, 5))
        
        return panel

    def _crear_vectores_panel(self, master, col):
        panel = ctk.CTkFrame(master)
        panel.grid(row=0, column=col, padx=10, pady=10, sticky="n")
        ctk.CTkLabel(panel, text="Vectores de Entrada (N x 1)", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        
        # Contenedor de la cuadrícula de vectores
        self.vector_input_frame = ctk.CTkFrame(panel, fg_color="transparent")
        self.vector_input_frame.pack(pady=5)
        
        # Colocación de Etiquetas de Variables (Fila 0)
        ctk.CTkLabel(self.vector_input_frame, text="Vector u").grid(row=0, column=0, padx=10)
        ctk.CTkLabel(self.vector_input_frame, text="Vector v").grid(row=0, column=1, padx=10)
        ctk.CTkLabel(self.vector_input_frame, text="Vector x").grid(row=0, column=2, padx=10)
        
        # Contenedores de inputs (Fila 1)
        self.u_input_frame = ctk.CTkFrame(self.vector_input_frame, fg_color="transparent"); self.u_input_frame.grid(row=1, column=0, padx=5)
        self.v_input_frame = ctk.CTkFrame(self.vector_input_frame, fg_color="transparent"); self.v_input_frame.grid(row=1, column=1, padx=5)
        self.x_input_frame = ctk.CTkFrame(self.vector_input_frame, fg_color="transparent"); self.x_input_frame.grid(row=1, column=2, padx=5)
        
        return panel
        
    def _crear_expresion_y_resultado_panel(self, master, start_col, span):
        panel = ctk.CTkFrame(master)
        panel.grid(row=0, column=start_col, columnspan=span, padx=10, pady=10, sticky="n")
        
        ctk.CTkLabel(panel, text="Evaluación de Expresiones", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        ctk.CTkLabel(panel, text="Variables: A, u, v, x. Transpuestas: uT, vT, xT, AT.", font=ctk.CTkFont(size=11)).pack(pady=5)
        ctk.CTkLabel(panel, text="Operadores: @ (Mult. Mat.), + (Suma), * (Mult. Escalar)").pack(pady=(0, 10))

        ctk.CTkLabel(panel, text="Expresión (Ej: (A@x)T):").pack(pady=(5, 0))
        
        self.expression_entry = ctk.CTkEntry(panel, width=300)
        self.expression_entry.insert(0, "A @ u + v")
        self.expression_entry.pack(padx=10, pady=5, fill="x")
        
        ctk.CTkButton(panel, text="Resolver Expresión", command=self.resolver_expresion).pack(pady=10)

    # --- LÓGICA DE REGENERACIÓN Y EVALUACIÓN ---
    
    def _regenerar_matriz_input(self, parent_frame, N, M):
        """Función auxiliar para limpiar y crear la cuadrícula."""
        for widget in parent_frame.winfo_children(): widget.destroy()
        entries_list = []
        for i in range(N):
            row_entries = []
            for j in range(M):
                entry = ctk.CTkEntry(parent_frame, width=40, justify='center')
                entry.insert(0, "0")
                entry.grid(row=i, column=j, padx=1, pady=1)
                row_entries.append(entry)
            entries_list.append(row_entries)
        return entries_list

    def _regenerar_matriz_A(self):
        """Actualiza la Matriz A al cambiar las dimensiones."""
        try:
            N = int(self.nA_entry.get())
            M = int(self.mA_entry.get())
            if N < 1 or M < 1 or N > self.max_dim or M > self.max_dim:
                 raise ValueError(f"Dimensiones deben estar entre 1 y {self.max_dim}.")
            self.entries_A = self._regenerar_matriz_input(self.A_input_frame, N, M)
        except ValueError as e:
            self.results_textbox.insert("end", f"❌ Error de Dimensión: {e}\n")

    def _regenerar_vectores(self, N):
        """Genera o ajusta los vectores u, v, x a la dimensión N."""
        
        # Vectores siempre son Nx1
        self.entries_u = self._regenerar_matriz_input(self.u_input_frame, N, 1)
        self.entries_v = self._regenerar_matriz_input(self.v_input_frame, N, 1)
        self.entries_x = self._regenerar_matriz_input(self.x_input_frame, N, 1)

        # Llenar ejemplo (Ajustado a N)
        for entries in [self.entries_u, self.entries_v, self.entries_x]:
            for i in range(len(entries)):
                entries[i][0].delete(0, "end")
                entries[i][0].insert(0, "1" if i == 0 else "0")

    def resolver_expresion(self):
        self.results_textbox.delete("1.0", "end")
        expression_str = self.expression_entry.get().strip()
        
        try:
            # 1. Parsear todas las matrices/vectores necesarios
            A = self._parse_matrix(self.entries_A)
            u = self._parse_matrix(self.entries_u)
            v = self._parse_matrix(self.entries_v)
            x = self._parse_matrix(self.entries_x)
            
            # 2. Crear el mapa de variables para evaluación
            var_map = {
                'A': A, 'u': u, 'v': v, 'x': x,
                'uT': u.T, 'vT': v.T, 'xT': x.T, 'AT': A.T,
                '@': np.matmul, 'dot': np.dot, 'np': np, 
                '+': np.add, '-': np.subtract, '*': np.multiply, '/': np.divide, 
                'sum': np.sum 
            }
            
            # 3. Limpieza de sintaxis de transpuesta para evaluación:
            # Convertir (Ax)T -> (A@x).T
            cleaned_exp = expression_str.replace('T@', '.T @')
            cleaned_exp = cleaned_exp.replace('T', '.T')

            # 4. Evaluación segura
            result = eval(cleaned_exp, {"__builtins__": None}, var_map)

            # 5. Formatear y Mostrar
            self.results_textbox.insert("end", f"--- RESULTADO DE LA EXPRESIÓN ---\n")
            self.results_textbox.insert("end", f"Expresión: {expression_str}\n\n")
            
            if isinstance(result, np.ndarray):
                self.results_textbox.insert("end", f"Tipo de Resultado: {result.shape}\n")
                self.results_textbox.insert("end", f"Resultado:\n{np.array2string(result, precision=4, prefix='   ')}\n")
            else:
                self.results_textbox.insert("end", f"Tipo de Resultado: Escalar\n")
                self.results_textbox.insert("end", f"Resultado: {result}\n")
            
            # --- Ejemplo: A*v (Multiplicación elemento a elemento) ---
            if expression_str == 'A * v':
                 self.results_textbox.insert("end", "\nNOTA: La operación '*' (multiplicación) es elemento por elemento. Revise si quería la multiplicación matricial '@'.\n")

        except NameError as e:
            self.results_textbox.insert("end", f"❌ Error de Sintaxis/Variables: {e}. Use A, u, v, x, uT, vT, xT, AT.\n")
        except ValueError as e:
            self.results_textbox.insert("end", f"❌ Error de Entrada: {e}.\n")
        except TypeError as e:
            self.results_textbox.insert("end", f"❌ Error de Dimensiones o Tipos: {e}. Verifique la compatibilidad matricial (@).\n")
        except Exception as e:
            self.results_textbox.insert("end", f"❌ Error Genérico: {type(e).__name__}: {e}.\n")