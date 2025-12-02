import customtkinter as ctk
import numpy as np
import re 
from fractions import Fraction # Necesario para la precisión

class SistemasEcuacionesFrame(ctk.CTkFrame):
    def __init__(self, master, menu_command=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.menu_command = menu_command
        self.var_names = {} 
        
        # --- Configuración de Layout y Adaptabilidad ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1) 

        # --- Fila 0: Título y Botón de Menú ---
        ctk.CTkLabel(self, text="🧩 Solución de Sistemas de Ecuaciones (N Ecuaciones x M Variables)", 
                     font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        if self.menu_command:
            ctk.CTkButton(self, text="🏠 Menú Principal", command=lambda: self.menu_command("dashboard")).grid(
                row=0, column=0, padx=20, pady=10, sticky="e"
            )

        # --- Controles de Dimensión (Fila 1) ---
        self.dim_frame = ctk.CTkFrame(self)
        self.dim_frame.grid(row=1, column=0, padx=20, pady=5, sticky="w")
        
        # Entradas N y M
        ctk.CTkLabel(self.dim_frame, text="Filas (N Ecuaciones):").pack(side="left", padx=5)
        self.rows_entry = ctk.CTkEntry(self.dim_frame, width=50); self.rows_entry.insert(0, "3"); self.rows_entry.pack(side="left")
        ctk.CTkLabel(self.dim_frame, text="Columnas (M Variables):").pack(side="left", padx=5)
        self.cols_entry = ctk.CTkEntry(self.dim_frame, width=50); self.cols_entry.insert(0, "3"); self.cols_entry.pack(side="left")
        
        ctk.CTkButton(self.dim_frame, text="Generar Matriz", command=self.generar_celdas).pack(side="left", padx=10)

        # --- Contenedor Matriz y Textbox Opcional (Fila 2) ---
        self.input_container = ctk.CTkFrame(self)
        self.input_container.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.input_container.grid_columnconfigure(0, weight=1) 
        self.input_container.grid_columnconfigure(1, weight=1) 
        
        # 2a. Frame Contenedor de la Matriz Aumentada
        self.matrix_wrapper_frame = ctk.CTkFrame(self.input_container)
        self.matrix_wrapper_frame.grid(row=0, column=0, padx=(0, 10), sticky="n")
        ctk.CTkLabel(self.matrix_wrapper_frame, text="Matriz Aumentada (Manual):").pack(pady=5)
        self.matrix_input_frame = ctk.CTkFrame(self.matrix_wrapper_frame)
        self.matrix_input_frame.pack(padx=5, pady=5)
        self.entries = [] 

        # 2b. Textbox de Entrada Opcional
        self.parse_frame = ctk.CTkFrame(self.input_container)
        self.parse_frame.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(self.parse_frame, text="Opcional: Ingresar Ecuaciones (x, y, z...):").pack(pady=5)
        self.equations_textbox = ctk.CTkTextbox(self.parse_frame, width=300, height=150)
        self.equations_textbox.insert("1.0", "x + 2y = 5\ny = 3 - 4x")
        self.equations_textbox.pack(padx=5, pady=5, fill="both", expand=True)
        ctk.CTkButton(self.parse_frame, text="Parsear y Llenar Matriz", command=self.parsear_y_llenar).pack(pady=5)


        self.generar_celdas()

        # --- Botones de Métodos (Fila 3) ---
        self.button_frame = ctk.CTkFrame(self)
        self.button_frame.grid(row=3, column=0, padx=20, pady=10, sticky="w")
        
        ctk.CTkButton(self.button_frame, text="Eliminación Gaussiana", command=lambda: self.resolver("Gauss")).pack(side="left", padx=10)
        ctk.CTkButton(self.button_frame, text="Gauss-Jordan", command=lambda: self.resolver("Jordan")).pack(side="left", padx=10)
        ctk.CTkButton(self.button_frame, text="Regla de Cramer", command=lambda: self.resolver("Cramer")).pack(side="left", padx=10)
        
        # --- Área de Resultados (Fila 4 y 5) ---
        self.result_label = ctk.CTkLabel(self, text="🔍 Pasos de la Solución:", font=ctk.CTkFont(weight="bold"))
        self.result_label.grid(row=4, column=0, padx=20, pady=5, sticky="w")
        
        self.steps_textbox = ctk.CTkTextbox(self, width=800, height=350)
        self.steps_textbox.grid(row=5, column=0, padx=20, pady=10, sticky="nsew")

    def generar_celdas(self):
        """Limpia y crea una cuadrícula de CTkEntry para la matriz N x (M+1)."""
        
        for widget in self.matrix_input_frame.winfo_children(): widget.destroy()
        self.entries = []
        
        try:
            N = int(self.rows_entry.get())
            M = int(self.cols_entry.get())
            
            if N < 1 or M < 1 or N > 8 or M > 8:
                 raise ValueError("N y M deben estar entre 1 y 8.")

            for i in range(N): 
                row_entries = []
                for j in range(M + 1):
                    
                    if j == M: 
                        separator = ctk.CTkLabel(self.matrix_input_frame, text="|", width=10)
                        separator.grid(row=i, column=j*2 - 1, padx=(5, 5))
                        
                    entry = ctk.CTkEntry(self.matrix_input_frame, width=40, justify='center')
                    entry.insert(0, "0")
                    entry.grid(row=i, column=j*2, padx=1, pady=1)
                    row_entries.append(entry)
                self.entries.append(row_entries)
                
        except ValueError as e:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", f"❌ Error de dimensión o valor: {e}")

    def _format_float_to_str(self, value):
        """Convierte un float a string de forma limpia (sin decimales si es entero)."""
        if value == int(value):
            return str(int(value))
        return f"{value:.4f}".rstrip('0').rstrip('.')

    def parsear_y_llenar(self):
        """Lee las ecuaciones del textbox, parsea los coeficientes y llena las celdas."""
        
        equations_text = self.equations_textbox.get("1.0", "end-1c").strip()
        if not equations_text:
            self.steps_textbox.insert("end", "Advertencia: El campo de ecuaciones está vacío.\n")
            return

        lines = [line.strip() for line in equations_text.split('\n') if line.strip()]
        
        try:
            parsed_data = self._analyze_system(lines)
            N_eq = parsed_data['N_eq']
            M_vars = parsed_data['M_vars']
            
            self.rows_entry.delete(0, "end"); self.rows_entry.insert(0, str(N_eq))
            self.cols_entry.delete(0, "end"); self.cols_entry.insert(0, str(M_vars))
            self.generar_celdas() 

            if N_eq != len(self.entries) or M_vars != len(self.entries[0]) - 1:
                raise ValueError("Error al generar celdas tras el parseo.")

            for i, eq_str in enumerate(lines):
                row_coeffs = self._parse_single_equation(eq_str, parsed_data['var_map'])
                
                for j in range(M_vars + 1):
                    value = row_coeffs[j]
                    entry = self.entries[i][j]
                    entry.delete(0, "end")
                    entry.insert(0, self._format_float_to_str(value)) # Usa el formato limpio
            
            self.var_names = parsed_data['sorted_vars'] 
            var_names_str = ", ".join(self.var_names)
            self.steps_textbox.insert("end", f"✅ Matriz llenada correctamente. Sistema {N_eq}x{M_vars} usando variables: {var_names_str}.\n")

        except ValueError as e:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", f"❌ Error de parseo: {e}")
        except Exception as e:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", f"❌ Error inesperado durante el parseo: {e}")

    def _analyze_system(self, equations_list):
        """
        Determina N, M y el mapeo de variables con prioridad (x, y, z) a columnas.
        """
        var_set = set()
        var_pattern = r'[a-zA-Z]' 
        
        for eq in equations_list:
            variables = re.findall(var_pattern, eq)
            var_set.update(variables)
        
        if not var_set:
             raise ValueError("No se encontraron variables (x, y, z, etc.) en las ecuaciones.")

        priority_vars = ['x', 'y', 'z']
        primary_vars = [v for v in priority_vars if v in var_set]
        other_vars = [v for v in sorted(list(var_set)) if v not in priority_vars and v not in ['x', 'y', 'z']]
        sorted_vars = primary_vars + other_vars
        var_map = {name: i for i, name in enumerate(sorted_vars)}
        
        return {
            'N_eq': len(equations_list),
            'M_vars': len(sorted_vars),
            'var_map': var_map,
            'sorted_vars': sorted_vars 
        }

    def _parse_single_equation(self, eq_str, var_map):
        """
        Parsear una sola ecuación, reordenar términos (Ax = b) y devolver [A_i1, ..., A_iM, b_i].
        Implementa el manejo de coeficiente implícito (x -> 1x) de forma compatible.
        """
        N_vars = len(var_map)
        coeffs = [0.0] * (N_vars + 1) 
        
        if '=' not in eq_str:
            raise ValueError(f"Ecuación inválida: Falta el signo '=' en '{eq_str}'")

        sides = eq_str.split('=')
        left_side = sides[0].strip()
        right_side = sides[1].strip()
        
        def get_terms_for_matrix(side_str):
            terms = []
            processed_side = side_str.replace(' ', '')
            
            # --- MANEJO CRÍTICO DEL COEFICIENTE IMPLÍCITO (x -> 1x) ---
            processed_side = re.sub(r'(^|(?<=[+-]))([a-zA-Z])', r'\g<1>1\2', processed_side)
            
            # 2. Normaliza los signos para facilitar el split (e.g., cambia -1x a - 1x)
            processed_side = re.sub(r'([+-])', r' \1', processed_side).strip()
            
            # 3. Asegurar signo delante del primer término
            if processed_side and processed_side[0] not in ('+', '-'):
                processed_side = '+' + processed_side
            
            # 4. El patrón busca coeficientes y variables
            for term in processed_side.split(' '):
                if not term: continue
                match = re.match(r'([+-]?\s*\d*\.?\d*)\s*([a-zA-Z]?)', term)
                
                if match:
                    coeff_part, var_name = match.groups()
                    
                    try:
                        coeff = float(coeff_part)
                    except ValueError:
                        continue

                    terms.append({'coeff': coeff, 'var': var_name})
            return terms

        new_coeffs = [0.0] * (N_vars + 1)
        
        # 1. Analizar lado izquierdo 
        for term in get_terms_for_matrix(left_side):
            if term['var'] and term['var'] in var_map:
                new_coeffs[var_map[term['var']]] += term['coeff'] 
            elif not term['var']:
                new_coeffs[N_vars] -= term['coeff'] # Constante a vector b (signo contrario)

        # 2. Analizar lado derecho 
        for term in get_terms_for_matrix(right_side):
            if term['var'] and term['var'] in var_map:
                new_coeffs[var_map[term['var']]] -= term['coeff'] # Coeficiente A (signo contrario)
            elif not term['var']:
                new_coeffs[N_vars] += term['coeff'] # Constante a vector b (signo original)
        
        return new_coeffs

    def _parse_matrix(self):
        """Lee los valores de las celdas de entrada y forma la matriz NumPy (N x M+1)."""
        matrix_data = []
        try:
            for row in self.entries:
                row_data = [float(entry.get()) for entry in row]
                matrix_data.append(row_data)
            return np.array(matrix_data)
        except ValueError:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", "❌ Error: Todos los campos deben contener números válidos.")
            return None

    def _print_solution(self, sol_vector):
        """Imprime la solución única asociando valores a los nombres de las variables."""
        M = len(sol_vector)
        
        var_names = getattr(self, 'var_names', [f"X{i+1}" for i in range(M)])
        
        self.steps_textbox.insert("end", "\n\n--- SOLUCIÓN POR VARIABLE ---\n")
        
        if len(sol_vector) == M:
            for name, value in zip(var_names, sol_vector):
                # Usar el formato de float limpio
                self.steps_textbox.insert("end", f"Variable {name}: {self._format_float_to_str(value)}\n")
        else:
            self.steps_textbox.insert("end", f"Error: Longitud de la solución no coincide con el número de variables ({M}).\n")

    def _obtener_solucion_parametica(self, M_reduced, rank):
        """Identifica variables libres y expresa la solución paramétrica (en fracciones exactas)."""
        N, M_plus_1 = M_reduced.shape
        M = M_plus_1 - 1
        
        pivot_cols = []
        for i in range(rank):
            for j in range(M):
                if abs(M_reduced[i, j]) > 1e-9:
                    pivot_cols.append(j)
                    break
        
        free_cols = [j for j in range(M) if j not in pivot_cols]
        free_var_map = {j: f"t{i+1}" for i, j in enumerate(free_cols)}
        
        solution_expressions = {}
        for j in free_cols:
            solution_expressions[j] = free_var_map[j]
            
        # Iterar sobre las filas pivote de la forma escalonada reducida
        for i in range(rank - 1, -1, -1):
            pivot_col = pivot_cols[i]
            
            # Término constante (constante de la fila)
            constant_term = Fraction(M_reduced[i, M]).limit_denominator(1000)
            expression = str(constant_term)
            
            for j in range(pivot_col + 1, M):
                if abs(M_reduced[i, j]) > 1e-9:
                    coeff_float = -M_reduced[i, j] # Coeficiente va con signo opuesto
                    coeff = Fraction(coeff_float).limit_denominator(1000) # Convertir a fracción
                    
                    term_exp = solution_expressions.get(j, "Error: Var no definida") 
                    var_name = self.var_names[j] if hasattr(self, 'var_names') and len(self.var_names) > j else f"X{j+1}"
                    
                    # Si es una variable libre, usamos su parámetro t1, t2...
                    if j in free_cols:
                         term_part = f"{coeff}{free_var_map[j]}"
                    else:
                         # Si es básica, usamos su expresión ya calculada
                         term_part = f"{coeff}({term_exp})"
                    
                    sign = "+" if coeff_float >= 0 else "" # Usar el signo del float original
                    
                    expression += f" {sign} {term_part}"
            
            solution_expressions[pivot_col] = expression.strip().replace("+-", "-")
            
        # 4. Mostrar el resultado
        self.steps_textbox.insert("end", "\n--- SOLUCIÓN PARAMÉTRICA EN FRACCIONES ---\n")
        
        for j in range(M):
            var_name = self.var_names[j] if hasattr(self, 'var_names') and len(self.var_names) > j else f"X{j+1}"
            sol_exp = solution_expressions.get(j, "N/A")
            
            if sol_exp.startswith("+ "):
                 sol_exp = sol_exp[2:]
            
            self.steps_textbox.insert("end", f"Variable {var_name}: {sol_exp}\n")


    def _ejecutar_gauss_eliminacion(self, M_aug, mode="Gauss"):
        """Implementa la Eliminación Gaussiana o Gauss-Jordan paso a paso."""
        N, M_plus_1 = M_aug.shape
        M = M_plus_1 - 1
        M_copy = M_aug.copy()
        steps = []
        
        # Fase 1: Eliminación (Forma Escalonada)
        steps.append("\n--- FASE 1: ELIMINACIÓN FORWARD (A -> Triangular Superior) ---\n")
        
        for i in range(min(N, M)):
            # 1. Pivoteo (Buscar el pivote más grande)
            max_row = i
            for k in range(i + 1, N):
                if abs(M_copy[k, i]) > abs(M_copy[max_row, i]):
                    max_row = k
            if max_row != i:
                M_copy[[i, max_row]] = M_copy[[max_row, i]]
                steps.append(f"Paso {len(steps)+1}: Intercambio R{i+1} <-> R{max_row+1}\n{np.array2string(M_copy, precision=4)}\n")

            if abs(M_copy[i, i]) < 1e-9:
                continue

            # 2. Normalización del Pivote 
            if (mode == "Jordan" or mode == "Gauss") and abs(M_copy[i, i] - 1.0) > 1e-9:
                pivot = M_copy[i, i]
                M_copy[i, :] = M_copy[i, :] / pivot
                steps.append(f"Paso {len(steps)+1}: Normalización R{i+1} = R{i+1} / {pivot:.4f}\n{np.array2string(M_copy, precision=4)}\n")
                
            # 3. Eliminación
            for k in range(i + 1, N):
                factor = M_copy[k, i] / M_copy[i, i] if abs(M_copy[i, i]) > 1e-9 else 0
                M_copy[k, :] -= factor * M_copy[i, :]
                steps.append(f"Paso {len(steps)+1}: Eliminación R{k+1} = R{k+1} - ({factor:.4f})R{i+1}\n{np.array2string(M_copy, precision=4)}\n")

        # Fase 2: Reducción Total (Gauss-Jordan)
        if mode == "Jordan":
            steps.append("\n--- FASE 2: REDUCCIÓN DE GAUSS-JORDAN (Hacia Atrás) ---\n")
            
            for i in range(min(N, M) - 1, -1, -1):
                if abs(M_copy[i, i]) < 1e-9:
                    continue 

                # Aseguramos el pivote 1 (si no lo hicimos antes)
                if abs(M_copy[i, i] - 1.0) > 1e-9:
                    pivot = M_copy[i, i]
                    M_copy[i, :] = M_copy[i, :] / pivot
                    steps.append(f"Paso {len(steps)+1}: Normalización R{i+1} = R{i+1} / {pivot:.4f}\n{np.array2string(M_copy, precision=4)}\n")

                # Reducción
                for k in range(i - 1, -1, -1):
                    factor = M_copy[k, i]
                    M_copy[k, :] -= factor * M_copy[i, :]
                    steps.append(f"Paso {len(steps)+1}: Reducción R{k+1} = R{k+1} - ({factor:.4f})R{i+1}\n{np.array2string(M_copy, precision=4)}\n")
        
        return steps, M_copy

    def _resolver_sustitucion_regresiva(self, M_reduced):
        """Resuelve el sistema final triangular superior (o reducido) por sustitución regresiva."""
        N, M_plus_1 = M_reduced.shape
        M = M_plus_1 - 1
        X = np.zeros(M)
        
        pivot_rows = [i for i in range(N) if abs(M_reduced[i, i]) > 1e-9]
        if not pivot_rows:
            return X 

        for i in range(len(pivot_rows) - 1, -1, -1):
            row_index = pivot_rows[i]
            
            X[row_index] = M_reduced[row_index, M]
            
            for j in range(row_index + 1, M):
                X[row_index] -= M_reduced[row_index, j] * X[j]
            
            pivot_val = M_reduced[row_index, row_index]
            if abs(pivot_val) > 1e-9:
                 X[row_index] /= pivot_val
            
        return X

    def _parse_matrix(self):
        """Lee los valores de las celdas de entrada y forma la matriz NumPy (N x M+1)."""
        matrix_data = []
        try:
            for row in self.entries:
                row_data = [float(entry.get()) for entry in row]
                matrix_data.append(row_data)
            return np.array(matrix_data)
        except ValueError:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", "❌ Error: Todos los campos deben contener números válidos.")
            return None

    def _print_solution(self, sol_vector):
        """Imprime la solución única asociando valores a los nombres de las variables."""
        M = len(sol_vector)
        
        var_names = getattr(self, 'var_names', [f"X{i+1}" for i in range(M)])
        
        self.steps_textbox.insert("end", "\n\n--- SOLUCIÓN POR VARIABLE ---\n")
        
        if len(sol_vector) == M:
            for name, value in zip(var_names, sol_vector):
                self.steps_textbox.insert("end", f"Variable {name}: {self._format_float_to_str(value)}\n")
        else:
            self.steps_textbox.insert("end", f"Error: Longitud de la solución no coincide con el número de variables ({M}).\n")


    def resolver(self, method):
        """Función principal para ejecutar y mostrar la solución, incluyendo pasos detallados."""
        M_aug = self._parse_matrix() 
        self.steps_textbox.delete("1.0", "end")
        
        if M_aug is None: return

        N = M_aug.shape[0]        
        M = M_aug.shape[1] - 1    
        
        if M <= 0:
            self.steps_textbox.insert("end", "Error: Debe haber al menos una variable (M > 0).")
            return
        
        A = M_aug[:, :M]    
        B = M_aug[:, M]     

        # --- REGLA DE CRAMER ---
        if method == "Cramer":
            if N != M:
                self.steps_textbox.insert("end", "Error: La Regla de Cramer solo se aplica a **sistemas cuadrados** (N = M).")
                return
            
            self.steps_textbox.insert("end", "--- MÉTODO: REGLA DE CRAMER ---\n")
            
            try:
                DetA = np.linalg.det(A)
                self.steps_textbox.insert("end", f"1. Calcular el determinante de A: det(A) = {DetA:.4f}\n")

                if abs(DetA) < 1e-9:
                    self.steps_textbox.insert("end", "\n❌ El determinante es cero o muy cercano a cero. El sistema es singular.")
                    return

                sol = []
                for i in range(N):
                    Ai = A.copy()
                    Ai[:, i] = B
                    DetAi = np.linalg.det(Ai)
                    xi = DetAi / DetA
                    sol.append(xi)
                    self.steps_textbox.insert("end", f"2. Sustituir columna {i+1} de A con B. Calcular det(A{i+1}) = {DetAi:.4f}\n")
                    self.steps_textbox.insert("end", f"3. Solución parcial X{i+1} = det(A{i+1}) / det(A) = {xi:.4f}\n")

                self.steps_textbox.insert("end", f"\n✅ Solución Final (Vector): X = {np.array2string(np.array(sol), precision=4)}")
                self._print_solution(np.array(sol))
                return
            
            except Exception as e:
                self.steps_textbox.insert("end", f"\nError inesperado en Cramer: {type(e).__name__}: {e}")
                return

        
        # --- GAUSS / GAUSS-JORDAN ---
        self.steps_textbox.insert("end", f"--- MÉTODO DE {method.upper()} ---\n")
        self.steps_textbox.insert("end", f"Matriz Aumentada:\n{M_aug}\n\n")
        
        try:
            steps, M_reduced = self._ejecutar_gauss_eliminacion(M_aug, method)
            
            for step in steps:
                self.steps_textbox.insert("end", step + "\n")
            
            rank_A = np.linalg.matrix_rank(M_reduced[:, :M])
            rank_M = np.linalg.matrix_rank(M_reduced)
            
            self.steps_textbox.insert("end", f"\n--- ANÁLISIS DE CONSISTENCIA ---\n")
            self.steps_textbox.insert("end", f"Rango(A) = {rank_A}, Rango([A|B]) = {rank_M}, Variables = {M}\n")
            
            if rank_A < rank_M:
                 self.steps_textbox.insert("end", "Resultado: **Sistema Inconsistente (Sin Solución)**.\n")
            
            elif rank_A == rank_M:
                if rank_A == M:
                    self.steps_textbox.insert("end", "Resultado: **Sistema Consistente Determinado (Solución Única)**.\n")
                    
                    X_sol = self._resolver_sustitucion_regresiva(M_reduced)
                    self.steps_textbox.insert("end", f"\n✅ Solución (Vector): X = {np.array2string(X_sol, precision=4)}")
                    self._print_solution(X_sol)
                
                elif rank_A < M:
                    self.steps_textbox.insert("end", f"Resultado: **Sistema Consistente Indeterminado (Infinitas Soluciones)**.\n")
                    self.steps_textbox.insert("end", f"({M - rank_A} variable(s) libre(s)).")
                    
                    self._obtener_solucion_parametica(M_reduced, rank_A)


        except Exception as e:
            self.steps_textbox.insert("end", f"\n❌ Error durante la ejecución de Gauss/Jordan: {type(e).__name__}: {e}")

    # ----------------------------------------------------------------------
    # --- MÉTODOS AUXILIARES PARA PASO A PASO Y FORMATO ---
    # ----------------------------------------------------------------------

    def _obtener_solucion_parametica(self, M_reduced, rank):
        """Identifica variables libres y expresa la solución paramétrica (en fracciones exactas)."""
        N, M_plus_1 = M_reduced.shape
        M = M_plus_1 - 1
        
        pivot_cols = []
        for i in range(rank):
            for j in range(M):
                if abs(M_reduced[i, j]) > 1e-9:
                    pivot_cols.append(j)
                    break
        
        free_cols = [j for j in range(M) if j not in pivot_cols]
        free_var_map = {j: f"t{i+1}" for i, j in enumerate(free_cols)}
        
        solution_expressions = {}
        for j in free_cols:
            solution_expressions[j] = free_var_map[j]
            
        # Iterar sobre las filas pivote de la forma escalonada reducida
        for i in range(rank - 1, -1, -1):
            pivot_col = pivot_cols[i]
            
            # Término constante (constante de la fila)
            constant_term_float = M_reduced[i, M]
            constant_term = Fraction(constant_term_float).limit_denominator(1000)
            expression = str(constant_term)
            
            for j in range(pivot_col + 1, M):
                if abs(M_reduced[i, j]) > 1e-9:
                    coeff_float = -M_reduced[i, j] # Coeficiente va con signo opuesto
                    coeff = Fraction(coeff_float).limit_denominator(1000) # Convertir a fracción
                    
                    term_exp = solution_expressions.get(j, "Error: Var no definida")
                    var_name = self.var_names[j] if hasattr(self, 'var_names') and len(self.var_names) > j else f"X{j+1}"
                    
                    # Si es una variable libre, usamos su parámetro t1, t2...
                    if j in free_cols:
                         term_part = f"{coeff}{free_var_map[j]}"
                    else:
                         # Si es básica, usamos su expresión ya calculada
                         term_part = f"{coeff}({term_exp})"
                    
                    sign = "+" if coeff_float >= 0 else "" # Usar el signo del float original
                    
                    expression += f" {sign} {term_part}"
            
            solution_expressions[pivot_col] = expression.strip().replace("+-", "-")
            
        # 4. Mostrar el resultado
        self.steps_textbox.insert("end", "\n--- SOLUCIÓN PARAMÉTRICA EN FRACCIONES ---\n")
        
        for j in range(M):
            var_name = self.var_names[j] if hasattr(self, 'var_names') and len(self.var_names) > j else f"X{j+1}"
            sol_exp = solution_expressions.get(j, "N/A")
            
            if sol_exp.startswith("+ "):
                 sol_exp = sol_exp[2:]
            
            # Limpiamos el formato final (ejemplo: '1/2t1' en lugar de '1/2 t1')
            sol_exp = sol_exp.replace(" ", "")

            self.steps_textbox.insert("end", f"Variable {var_name}: {sol_exp}\n")


    def _ejecutar_gauss_eliminacion(self, M_aug, mode="Gauss"):
        """Implementa la Eliminación Gaussiana o Gauss-Jordan paso a paso."""
        N, M_plus_1 = M_aug.shape
        M = M_plus_1 - 1
        M_copy = M_aug.copy()
        steps = []
        
        # Fase 1: Eliminación (Forma Escalonada)
        steps.append("\n--- FASE 1: ELIMINACIÓN FORWARD (A -> Triangular Superior) ---\n")
        
        for i in range(min(N, M)):
            # 1. Pivoteo (Buscar el pivote más grande)
            max_row = i
            for k in range(i + 1, N):
                if abs(M_copy[k, i]) > abs(M_copy[max_row, i]):
                    max_row = k
            if max_row != i:
                M_copy[[i, max_row]] = M_copy[[max_row, i]]
                steps.append(f"Paso {len(steps)+1}: Intercambio R{i+1} <-> R{max_row+1}\n{np.array2string(M_copy, precision=4)}\n")

            if abs(M_copy[i, i]) < 1e-9:
                continue

            # 2. Normalización del Pivote 
            if (mode == "Jordan" or mode == "Gauss") and abs(M_copy[i, i] - 1.0) > 1e-9:
                pivot = M_copy[i, i]
                M_copy[i, :] = M_copy[i, :] / pivot
                steps.append(f"Paso {len(steps)+1}: Normalización R{i+1} = R{i+1} / {pivot:.4f}\n{np.array2string(M_copy, precision=4)}\n")
                
            # 3. Eliminación
            for k in range(i + 1, N):
                factor = M_copy[k, i] / M_copy[i, i] if abs(M_copy[i, i]) > 1e-9 else 0
                M_copy[k, :] -= factor * M_copy[i, :]
                steps.append(f"Paso {len(steps)+1}: Eliminación R{k+1} = R{k+1} - ({factor:.4f})R{i+1}\n{np.array2string(M_copy, precision=4)}\n")

        # Fase 2: Reducción Total (Gauss-Jordan)
        if mode == "Jordan":
            steps.append("\n--- FASE 2: REDUCCIÓN DE GAUSS-JORDAN (Hacia Atrás) ---\n")
            
            for i in range(min(N, M) - 1, -1, -1):
                if abs(M_copy[i, i]) < 1e-9:
                    continue 

                # Aseguramos el pivote 1 (si no lo hicimos antes)
                if abs(M_copy[i, i] - 1.0) > 1e-9:
                    pivot = M_copy[i, i]
                    M_copy[i, :] = M_copy[i, :] / pivot
                    steps.append(f"Paso {len(steps)+1}: Normalización R{i+1} = R{i+1} / {pivot:.4f}\n{np.array2string(M_copy, precision=4)}\n")

                # Reducción
                for k in range(i - 1, -1, -1):
                    factor = M_copy[k, i]
                    M_copy[k, :] -= factor * M_copy[i, :]
                    steps.append(f"Paso {len(steps)+1}: Reducción R{k+1} = R{k+1} - ({factor:.4f})R{i+1}\n{np.array2string(M_copy, precision=4)}\n")
        
        return steps, M_copy

    def _resolver_sustitucion_regresiva(self, M_reduced):
        """Resuelve el sistema final triangular superior (o reducido) por sustitución regresiva."""
        N, M_plus_1 = M_reduced.shape
        M = M_plus_1 - 1
        X = np.zeros(M)
        
        pivot_rows = [i for i in range(N) if abs(M_reduced[i, i]) > 1e-9]
        if not pivot_rows:
            return X 

        for i in range(len(pivot_rows) - 1, -1, -1):
            row_index = pivot_rows[i]
            
            X[row_index] = M_reduced[row_index, M]
            
            for j in range(row_index + 1, M):
                X[row_index] -= M_reduced[row_index, j] * X[j]
            
            pivot_val = M_reduced[row_index, row_index]
            if abs(pivot_val) > 1e-9:
                 X[row_index] /= pivot_val
            
        return X