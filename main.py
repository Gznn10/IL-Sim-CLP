import tkinter as tk
from tkinter import ttk, filedialog, messagebox

class CLPSimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("IL-Sim: Simulador de CLP (Estufa) - Desenvolvido por Gabriel Afonso e Guilherme Augusto")
        self.root.geometry("1100x600")
        self.root.configure(padx=10, pady=10)

        # Variáveis do Sistema (Motor do CLP)
        self.modo_operacao = "STOP"
        self.acumulador = False
        
        # Expandindo a memória para suportar Temporizadores e Contadores
        self.memoria = {
            'I': [False] * 32, # Entradas
            'O': [False] * 32, # Saídas
            'M': [False] * 32, # Memórias Booleanas
            # Temporizadores: ACC = Acumulador, PRE = Preset, DN = Done, EN = Enable
            'T': [{'ACC': 0, 'PRE': 0, 'DN': False, 'EN': False} for _ in range(32)],
            # Contadores: ACC = Acumulador, PRE = Preset, DN = Done, last_in = Memória de Borda
            'C': [{'ACC': 0, 'PRE': 0, 'DN': False, 'last_in': False} for _ in range(32)]
        }
        self.tree_items = {}

        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=1)
        self.root.columnconfigure(2, weight=1)

        self.create_editor_panel()
        self.create_io_panel()
        self.create_datatable_panel()

        # Inicia o Ciclo de Varredura (100ms)
        self.scan_cycle()

    # --- FUNÇÕES DE ARQUIVO ---
    def salvar_programa(self):
        arquivo = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if arquivo:
            try:
                # Adicionado o parâmetro encoding='utf-8'
                with open(arquivo, 'w', encoding='utf-8') as f:
                    f.write(self.text_editor.get("1.0", tk.END))
                messagebox.showinfo("Sucesso", "Programa salvo com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar: {e}")

    def carregar_programa(self):
        arquivo = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if arquivo:
            try:
                # Adicionado o parâmetro encoding='utf-8'
                with open(arquivo, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                self.text_editor.delete("1.0", tk.END)
                self.text_editor.insert(tk.END, conteudo)
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar: {e}")

    def set_modo(self, modo):
        self.modo_operacao = modo
        if modo == "PROGRAM":
            self.text_editor.config(state=tk.NORMAL)
        else:
            self.text_editor.config(state=tk.DISABLED)
            if modo == "STOP":
                self.memoria['O'] = [False] * 32
                self.atualizar_saidas_fisicas()

    def create_editor_panel(self):
        frame_editor = tk.LabelFrame(self.root, text="Editor de Código (Lista de Instruções)", padx=10, pady=10)
        frame_editor.grid(row=0, column=0, sticky="nsew", padx=5)

        self.text_editor = tk.Text(frame_editor, height=20, width=30)
        self.text_editor.pack(fill=tk.BOTH, expand=True, pady=5)
        
        frame_file_btns = tk.Frame(frame_editor)
        frame_file_btns.pack(fill=tk.X, pady=5)
        tk.Button(frame_file_btns, text="Carregar", width=12, command=self.carregar_programa).pack(side=tk.LEFT, expand=True)
        tk.Button(frame_file_btns, text="Salvar", width=12, command=self.salvar_programa).pack(side=tk.RIGHT, expand=True)

        frame_mode_btns = tk.LabelFrame(frame_editor, text="Modo de Operação", pady=5)
        frame_mode_btns.pack(fill=tk.X, pady=10)
        tk.Button(frame_mode_btns, text="PROGRAM", bg="#FFD700", command=lambda: self.set_modo("PROGRAM")).pack(side=tk.LEFT, expand=True, padx=2)
        tk.Button(frame_mode_btns, text="STOP", bg="#FF4500", fg="white", command=lambda: self.set_modo("STOP")).pack(side=tk.LEFT, expand=True, padx=2)
        tk.Button(frame_mode_btns, text="RUN", bg="#32CD32", fg="white", command=lambda: self.set_modo("RUN")).pack(side=tk.LEFT, expand=True, padx=2)

    def create_io_panel(self):
        frame_io = tk.LabelFrame(self.root, text="I/O Simulator - Estufa", padx=10, pady=10)
        frame_io.grid(row=0, column=1, sticky="nsew", padx=5)

        tk.Label(frame_io, text="Entradas (Sensores)", font=("Arial", 10, "bold")).pack(pady=5)
        self.var_sensor_umidade = tk.IntVar()
        tk.Checkbutton(frame_io, text="I0: Solo Seco (Umidade Baixa)", variable=self.var_sensor_umidade).pack(anchor="w")
        self.var_sensor_temp = tk.IntVar()
        tk.Checkbutton(frame_io, text="I1: Temperatura Alta (>30°C)", variable=self.var_sensor_temp).pack(anchor="w")
        self.var_emergencia = tk.IntVar()
        tk.Checkbutton(frame_io, text="I2: Parada de Emergência", variable=self.var_emergencia).pack(anchor="w")
        
        # Sensor para teste de Contador (Ex: Contar sementes/frutos caindo)
        self.var_sensor_peca = tk.IntVar()
        tk.Checkbutton(frame_io, text="I3: Sensor de Passagem (Contagem)", variable=self.var_sensor_peca).pack(anchor="w")

        ttk.Separator(frame_io, orient='horizontal').pack(fill='x', pady=15)

        tk.Label(frame_io, text="Saídas (Atuadores)", font=("Arial", 10, "bold")).pack(pady=5)
        self.lbl_bomba = tk.Label(frame_io, text="O0: Bomba de Irrigação", bg="gray", fg="white", width=25, pady=5)
        self.lbl_bomba.pack(pady=2)
        self.lbl_exaustor = tk.Label(frame_io, text="O1: Exaustor / Ventilador", bg="gray", fg="white", width=25, pady=5)
        self.lbl_exaustor.pack(pady=2)
        self.lbl_alarme = tk.Label(frame_io, text="O2: Alarme / Finalizado", bg="gray", fg="white", width=25, pady=5)
        self.lbl_alarme.pack(pady=2)

    def create_datatable_panel(self):
        frame_data = tk.LabelFrame(self.root, text="Data Table", padx=10, pady=10)
        frame_data.grid(row=0, column=2, sticky="nsew", padx=5)

        columns = ("Endereço", "Valor")
        self.tree = ttk.Treeview(frame_data, columns=columns, show="headings", height=20)
        self.tree.heading("Endereço", text="Endereço")
        self.tree.heading("Valor", text="Valor")
        self.tree.column("Endereço", width=100, anchor=tk.CENTER)
        self.tree.column("Valor", width=100, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True)

        enderecos_iniciais = ['I0', 'I1', 'I2', 'I3', 'O0', 'O1', 'O2', 'M0', 'T0.ACC', 'T0.DN', 'C0.ACC', 'C0.DN']
        for end in enderecos_iniciais:
            self.tree_items[end] = self.tree.insert("", tk.END, values=(end, "0"))

    # --- MOTOR DO CLP ---
    def ler_entradas_fisicas(self):
        self.memoria['I'][0] = bool(self.var_sensor_umidade.get())
        self.memoria['I'][1] = bool(self.var_sensor_temp.get())
        self.memoria['I'][2] = bool(self.var_emergencia.get())
        self.memoria['I'][3] = bool(self.var_sensor_peca.get())

    def atualizar_saidas_fisicas(self):
        self.lbl_bomba.config(bg="blue" if self.memoria['O'][0] else "gray")
        self.lbl_exaustor.config(bg="green" if self.memoria['O'][1] else "gray")
        self.lbl_alarme.config(bg="red" if self.memoria['O'][2] else "gray")

    def atualizar_datatable(self):
        for end, item_id in self.tree_items.items():
            tipo = end[0]
            if tipo in ['T', 'C']:
                base, attr = end.split('.')
                idx = int(base[1:])
                valor = self.memoria[tipo][idx][attr]
                if isinstance(valor, bool): valor = 1 if valor else 0
            else:
                idx = int(end[1:])
                valor = 1 if self.memoria[tipo][idx] else 0
            self.tree.item(item_id, values=(end, valor))

    def processar_programa(self):
        codigo = self.text_editor.get("1.0", tk.END).strip().split('\n')
        self.acumulador = False

        for linha in codigo:
            linha = linha.strip().upper()
            if not linha or linha.startswith('//'): continue

            partes = linha.split()
            instrucao = partes[0]
            
            # Tratamento da instrução NOT (ex: AND NOT I2)
            inverter = False
            if len(partes) == 3 and partes[1] == 'NOT':
                inverter = True
                partes = [partes[0], partes[2]] 
            
            # Leitura de Operandos (I0, O1, T0.DN, C0.ACC)
            operando_val = False
            if len(partes) > 1 and instrucao not in ['TON', 'TOF', 'CTU', 'CTD', 'RES']:
                endereco = partes[1]
                tipo = endereco[0]
                if tipo in ['T', 'C']:
                    if '.' in endereco:
                        base, attr = endereco.split('.')
                        idx = int(base[1:])
                        operando_val = self.memoria[tipo][idx][attr]
                else:
                    idx = int(endereco[1:])
                    operando_val = self.memoria[tipo][idx]
                
                if inverter:
                    operando_val = not operando_val

            # Execução das Instruções Básicas
            if instrucao == 'LD':
                self.acumulador = operando_val
            elif instrucao == 'AND':
                self.acumulador = self.acumulador and operando_val
            elif instrucao == 'OR':
                self.acumulador = self.acumulador or operando_val
            elif instrucao == 'NOT':
                self.acumulador = not self.acumulador
            elif instrucao == 'OUT':
                endereco = partes[1]
                tipo = endereco[0]
                idx = int(endereco[1:])
                self.memoria[tipo][idx] = self.acumulador
                
            # Temporizador ON DELAY
            elif instrucao == 'TON':
                idx = int(partes[1][1:])
                preset = int(partes[2])
                t = self.memoria['T'][idx]
                t['PRE'] = preset
                if self.acumulador:
                    if t['ACC'] < t['PRE']:
                        t['ACC'] += 1
                    if t['ACC'] >= t['PRE']:
                        t['DN'] = True
                else:
                    t['ACC'] = 0
                    t['DN'] = False

            # Temporizador OFF DELAY
            elif instrucao == 'TOF':
                idx = int(partes[1][1:])
                preset = int(partes[2])
                t = self.memoria['T'][idx]
                t['PRE'] = preset
                if self.acumulador:
                    t['ACC'] = 0
                    t['DN'] = True
                else:
                    if t['DN']:
                        if t['ACC'] < t['PRE']:
                            t['ACC'] += 1
                        else:
                            t['DN'] = False

            # Contador Progressivo (UP)
            elif instrucao == 'CTU':
                idx = int(partes[1][1:])
                preset = int(partes[2])
                c = self.memoria['C'][idx]
                c['PRE'] = preset
                if self.acumulador and not c.get('last_in', False):
                    c['ACC'] += 1
                c['last_in'] = self.acumulador
                # CORREÇÃO: DN só liga se atingir ou passar o limite
                c['DN'] = (c['ACC'] >= c['PRE']) 

            # Contador Regressivo (DOWN)
            elif instrucao == 'CTD':
                idx = int(partes[1][1:])
                preset = int(partes[2])
                c = self.memoria['C'][idx]
                c['PRE'] = preset
                if self.acumulador and not c.get('last_in_d', False):
                    # Trava física: Só subtrai se o acumulador for maior que zero
                    if c['ACC'] > 0:
                        c['ACC'] -= 1
                c['last_in_d'] = self.acumulador
                c['DN'] = (c['ACC'] >= c['PRE'])

            # Reset de Contadores/Temporizadores
            elif instrucao == 'RES':
                if self.acumulador:
                    tipo = partes[1][0]
                    idx = int(partes[1][1:])
                    self.memoria[tipo][idx]['ACC'] = 0
                    self.memoria[tipo][idx]['DN'] = False

    def scan_cycle(self):
        if self.modo_operacao == "RUN":
            self.ler_entradas_fisicas()
            self.processar_programa()
            self.atualizar_saidas_fisicas()
            
        if self.modo_operacao != "PROGRAM":
            self.ler_entradas_fisicas()
            self.atualizar_datatable()

        self.root.after(100, self.scan_cycle)

if __name__ == "__main__":
    root = tk.Tk()
    app = CLPSimulatorApp(root)
    app.set_modo("PROGRAM")
    root.mainloop()