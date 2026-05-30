import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
import subprocess
import sys

from structures.game_tree import GameTree, PLAYER_X, PLAYER_O, EMPTY
from structures.btree import BTree
from game.engine import TotitoGame, AutoTrainer, GameRecord
from utils.visualizer import visualize_game_tree, visualize_btree

BG_DARK     = "#0d0d1a"
BG_PANEL    = "#141428"
BG_CARD     = "#1e1e3a"
ACCENT_BLUE = "#4a9eff"
ACCENT_CYAN = "#00d4ff"
COLOR_X     = "#e74c3c"
COLOR_O     = "#2ecc71"
COLOR_DRAW  = "#f39c12"
TEXT_MAIN   = "#e8e8f0"
TEXT_DIM    = "#8888aa"
BORDER      = "#2a2a4a"

FONT_TITLE  = ("Courier New", 22, "bold")
FONT_HEADER = ("Courier New", 13, "bold")
FONT_BODY   = ("Courier New", 10)
FONT_CELL   = ("Courier New", 40, "bold")
FONT_BTN    = ("Courier New", 11, "bold")
FONT_SMALL  = ("Courier New", 9)


class TotitoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TOTITO — Tres en Raya con IA")
        self.configure(bg=BG_DARK)
        self.resizable(True, True)
        self.minsize(900, 650)

        self.game_tree = None
        self.btree_degree = tk.IntVar(value=3)
        self.history_btree = None
        self.game_engine = None
        self.trainer = None
        self.game_counter = 0
        self.building = False
        self.iterations_to_win = tk.StringVar(value="—")

        self.members = [
            {"nombre": "Yaya Prakasha Ruiz lopez", "carnet": "9490 18 213", "seccion": "B"},
            {"nombre": "Gerardo Josue Toledo Dondiego", "carnet": "9490 24 6844", "seccion": "B"},
            {"nombre": "William Emmanuel Leiva Perez", "carnet": "9490 23 3393", "seccion": "B"},
        ]

        self._build_ui()
        self._show_frame("init")

    def _build_ui(self):
        self.sidebar = tk.Frame(self, bg=BG_PANEL, width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="✦ TOTITO", bg=BG_PANEL,
                 fg=ACCENT_CYAN, font=("Courier New", 16, "bold")).pack(pady=(20,4))
        tk.Label(self.sidebar, text="Menu", bg=BG_PANEL,
                 fg=TEXT_DIM, font=FONT_SMALL).pack(pady=(0,16))

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill=tk.X, padx=16, pady=4)

        self._sidebar_btn("🎮  Jugar", lambda: self._show_frame("game"))
        self._sidebar_btn("🤖  Entrenar Manual", lambda: self._show_frame("manual_train"))
        self._sidebar_btn("⚡  Entrenar Auto", lambda: self._show_frame("auto_train"))
        self._sidebar_btn("📋  Historial", lambda: self._show_frame("history"))
        self._sidebar_btn("📊  Estadísticas", lambda: self._show_frame("stats"))
        self._sidebar_btn("👥  Integrantes", lambda: self._show_frame("members"))
        self._sidebar_btn("⚙️  Configuración", lambda: self._show_frame("config"))

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill=tk.X, padx=16, pady=12)

        tk.Label(self.sidebar, text="Partidas jugadas:", bg=BG_PANEL,
                 fg=TEXT_DIM, font=FONT_SMALL).pack()
        self.lbl_counter = tk.Label(self.sidebar, text="0", bg=BG_PANEL,
                                     fg=ACCENT_CYAN, font=("Courier New", 20, "bold"))
        self.lbl_counter.pack()

        tk.Label(self.sidebar, text="1ª victoria IA en:", bg=BG_PANEL,
                 fg=TEXT_DIM, font=FONT_SMALL).pack(pady=(10,0))
        tk.Label(self.sidebar, textvariable=self.iterations_to_win, bg=BG_PANEL,
                 fg=COLOR_O, font=("Courier New", 14, "bold")).pack()

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill=tk.X, padx=16, pady=12)
        self._sidebar_btn("🗑  Reiniciar Todo", self._reset_all, color="#c0392b")

        self.content = tk.Frame(self, bg=BG_DARK)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.frames = {}
        self._build_init_frame()
        self._build_game_frame()
        self._build_manual_train_frame()
        self._build_auto_train_frame()
        self._build_history_frame()
        self._build_stats_frame()
        self._build_members_frame()
        self._build_config_frame()

    def _sidebar_btn(self, text, cmd, color=TEXT_MAIN):
        btn = tk.Button(self.sidebar, text=text, command=cmd,
                        bg=BG_PANEL, fg=color, font=FONT_BTN,
                        relief=tk.FLAT, anchor='w', padx=20,
                        activebackground=BG_CARD, activeforeground=ACCENT_CYAN,
                        cursor='hand2', bd=0)
        btn.pack(fill=tk.X, pady=2)
        btn.bind("<Enter>", lambda e: btn.configure(bg=BG_CARD))
        btn.bind("<Leave>", lambda e: btn.configure(bg=BG_PANEL))

    def _show_frame(self, name):
        if name != "init" and (self.game_tree is None or self.building):
            return
        for f in self.frames.values():
            f.pack_forget()
        self.frames[name].pack(fill=tk.BOTH, expand=True)
        if name == "history":
            self._refresh_history()
        if name == "stats":
            self._refresh_stats()

    def _build_init_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["init"] = f

        tk.Label(f, text="✦ TOTITO", bg=BG_DARK, fg=ACCENT_CYAN,
                 font=("Courier New", 48, "bold")).pack(pady=(80,4))
        tk.Label(f, text="Proyecto Final Programación III",
                 bg=BG_DARK, fg=TEXT_DIM, font=FONT_HEADER).pack()

        self.init_status = tk.Label(f, text="Presiona INICIAR para construir el árbol de juego",
                                     bg=BG_DARK, fg=TEXT_MAIN, font=FONT_BODY)
        self.init_status.pack(pady=30)

        self.init_progress = ttk.Progressbar(f, length=400, mode='indeterminate')
        self.init_progress.pack()

        self.btn_init = tk.Button(f, text="▶  INICIAR SISTEMA",
                                   command=self._start_build,
                                   bg=ACCENT_BLUE, fg="white",
                                   font=("Courier New", 13, "bold"),
                                   relief=tk.FLAT, padx=30, pady=10,
                                   cursor='hand2')
        self.btn_init.pack(pady=30)

    def _start_build(self):
        self.building = True
        self.btn_init.configure(state=tk.DISABLED)
        self.init_progress.start(10)
        self.init_status.configure(text="Construyendo árbol de juego... (549,946 estados posibles)")

        def build():
            degree = self.btree_degree.get()
            self.game_tree = GameTree()
            self.game_tree.build()
            self.history_btree = BTree(t=degree)
            self.game_engine = TotitoGame(self.game_tree)
            self.manual_engine = TotitoGame(self.game_tree)
            self.trainer = AutoTrainer(self.game_tree)
            self.building = False
            self.after(0, self._build_done)

        threading.Thread(target=build, daemon=True).start()

    def _build_done(self):
        self.init_progress.stop()
        count = self.game_tree.get_node_count()
        self.init_status.configure(
            text=f"✓ Sistema listo — {count:,} nodos en el árbol",
            fg=COLOR_O
        )
        self.btn_init.configure(state=tk.NORMAL, text="✓ Sistema Iniciado", bg="#1e8449")
        self._show_frame("game")
        self._new_game()

    def _build_game_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["game"] = f

        header = tk.Frame(f, bg=BG_DARK)
        header.pack(fill=tk.X, padx=30, pady=(20,10))
        tk.Label(header, text="🎮  JUGAR", bg=BG_DARK, fg=ACCENT_CYAN,
                 font=FONT_TITLE).pack(side=tk.LEFT)
        self.lbl_turn = tk.Label(header, text="Turno: HUMANO (X)",
                                  bg=BG_DARK, fg=COLOR_X, font=FONT_HEADER)
        self.lbl_turn.pack(side=tk.RIGHT)

        board_outer = tk.Frame(f, bg=BG_DARK)
        board_outer.pack(pady=10)
        board_frame = tk.Frame(board_outer, bg=BORDER, bd=0)
        board_frame.pack()

        self.cell_buttons = []
        for i in range(9):
            row, col = divmod(i, 3)
            btn = tk.Button(board_frame, text="", width=3, height=1,
                            font=FONT_CELL, bg=BG_CARD, fg=TEXT_MAIN,
                            relief=tk.FLAT, bd=0,
                            activebackground="#252545",
                            cursor='hand2',
                            command=lambda pos=i: self._human_move(pos))
            btn.grid(row=row, column=col, padx=3, pady=3, ipadx=10, ipady=10)
            self.cell_buttons.append(btn)

        self.lbl_game_status = tk.Label(f, text="Haz clic en una celda para jugar",
                                         bg=BG_DARK, fg=TEXT_DIM, font=FONT_BODY)
        self.lbl_game_status.pack(pady=8)

        btn_row = tk.Frame(f, bg=BG_DARK)
        btn_row.pack(pady=8)
        tk.Button(btn_row, text="Nueva Partida", command=self._new_game,
                  bg=ACCENT_BLUE, fg="white", font=FONT_BTN,
                  relief=tk.FLAT, padx=16, pady=6, cursor='hand2').pack(side=tk.LEFT, padx=6)
        tk.Button(btn_row, text="Ver Árbol (Graphviz)", command=self._show_tree_viz,
                  bg=BG_CARD, fg=ACCENT_CYAN, font=FONT_BTN,
                  relief=tk.FLAT, padx=16, pady=6, cursor='hand2').pack(side=tk.LEFT, padx=6)

    def _new_game(self):
        if self.game_engine is None:
            return
        if self.game_engine.game_id and self.game_engine.move_count > 0 and not self.game_engine.game_over:
            self.game_engine.game_over = True
            self.game_engine.winner = 'draw'
            record = self.game_engine.finalize()
            self.history_btree.insert(record.game_id, record)

        self.game_counter += 1
        self.lbl_counter.configure(text=str(self.game_counter))
        gid = f"P-{self.game_counter:04d}"
        self.game_engine.reset(gid)
        self._refresh_board()
        self.lbl_turn.configure(text="Turno: HUMANO (X)", fg=COLOR_X)
        self.lbl_game_status.configure(text=f"Partida {gid} — Haz clic para jugar", fg=TEXT_DIM)

    def _refresh_board(self):
        board = self.game_engine.board
        winning = self.game_engine.get_winning_cells() if self.game_engine.game_over else None
        for i, btn in enumerate(self.cell_buttons):
            val = board[i]
            color = COLOR_X if val == PLAYER_X else (COLOR_O if val == PLAYER_O else TEXT_MAIN)
            bg = BG_CARD
            if winning and i in winning:
                bg = "#1a3a1a" if val == PLAYER_O else "#3a1a1a"
            btn.configure(
                text=val if val != EMPTY else "",
                fg=color, bg=bg,
                state=tk.DISABLED if (val != EMPTY or self.game_engine.game_over) else tk.NORMAL
            )

    def _human_move(self, pos):
        if not self.game_engine or self.game_engine.game_over:
            return
        if self.game_engine.current_player != PLAYER_X:
            return
        if self.game_engine.make_move(pos):
            self._refresh_board()
            if self.game_engine.game_over:
                self._end_game()
            else:
                self.lbl_turn.configure(text="Turno: IA (O)", fg=COLOR_O)
                self.after(400, self._ai_move)

    def _ai_move(self):
        if not self.game_engine or self.game_engine.game_over:
            return
        pos = self.game_engine.get_ai_move()
        if pos is not None:
            self.game_engine.make_move(pos)
            self._refresh_board()
            if self.game_engine.game_over:
                self._end_game()
            else:
                self.lbl_turn.configure(text="Turno: HUMANO (X)", fg=COLOR_X)

    def _end_game(self):
        record = self.game_engine.finalize()
        self.history_btree.insert(record.game_id, record)
        w = record.winner
        if w == PLAYER_X:
            msg = "🎉 ¡Ganaste! El humano (X) gana."
            color = COLOR_X
        elif w == PLAYER_O:
            msg = "🤖 La IA (O) gana. ¡Sigue intentando!"
            color = COLOR_O
            total = self.history_btree.get_total()
            if self.iterations_to_win.get() == "—":
                self.iterations_to_win.set(str(total))
        else:
            msg = "🤝 ¡Empate!"
            color = COLOR_DRAW
        self.lbl_game_status.configure(text=msg, fg=color)
        self.lbl_turn.configure(text="Partida terminada", fg=TEXT_DIM)
        self._refresh_board()

    def _show_tree_viz(self):
        if not self.game_engine:
            return
        board = self.game_engine.get_board_tuple()
        gid = self.game_engine.game_id or "P-0000"
        path = visualize_game_tree(self.game_tree, board, gid)
        if path and os.path.exists(path):
            self._open_file(path)
        else:
            messagebox.showinfo("Graphviz", "No se pudo generar la visualización.\nVerifica que Graphviz esté instalado.")

    def _build_manual_train_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["manual_train"] = f

        tk.Label(f, text="🤖  ENTRENAMIENTO MANUAL",
                 bg=BG_DARK, fg=ACCENT_CYAN, font=FONT_TITLE).pack(pady=(20,4), padx=30, anchor='w')
        tk.Label(f, text="Juega contra la IA para entrenarla. Cada partida ajusta los pesos del árbol.",
                 bg=BG_DARK, fg=TEXT_DIM, font=FONT_BODY).pack(padx=30, anchor='w')

        tk.Frame(f, bg=BORDER, height=1).pack(fill=tk.X, padx=30, pady=10)

        board_frame = tk.Frame(f, bg=BG_DARK)
        board_frame.pack(pady=5)

        board_inner = tk.Frame(board_frame, bg=BORDER)
        board_inner.pack(side=tk.LEFT, padx=20)

        self.train_cells = []
        for i in range(9):
            row, col = divmod(i, 3)
            btn = tk.Button(board_inner, text="", width=3, height=1,
                            font=("Courier New", 28, "bold"), bg=BG_CARD, fg=TEXT_MAIN,
                            relief=tk.FLAT, bd=0, cursor='hand2',
                            command=lambda pos=i: self._manual_human_move(pos))
            btn.grid(row=row, column=col, padx=3, pady=3, ipadx=8, ipady=8)
            self.train_cells.append(btn)

        info_panel = tk.Frame(board_frame, bg=BG_PANEL, padx=20, pady=20)
        info_panel.pack(side=tk.LEFT, fill=tk.Y)

        self.lbl_mt_turn = tk.Label(info_panel, text="Turno: HUMANO (X)",
                                     bg=BG_PANEL, fg=COLOR_X, font=FONT_HEADER)
        self.lbl_mt_turn.pack(anchor='w')

        self.lbl_mt_status = tk.Label(info_panel, text="Esperando movimiento...",
                                       bg=BG_PANEL, fg=TEXT_DIM, font=FONT_BODY,
                                       wraplength=220, justify='left')
        self.lbl_mt_status.pack(anchor='w', pady=10)

        tk.Label(info_panel, text="Pesos de movimientos disponibles:",
                 bg=BG_PANEL, fg=TEXT_DIM, font=FONT_SMALL).pack(anchor='w', pady=(10,2))

        self.mt_weights_text = tk.Text(info_panel, width=28, height=10,
                                        bg=BG_CARD, fg=TEXT_MAIN, font=FONT_SMALL,
                                        relief=tk.FLAT, state=tk.DISABLED)
        self.mt_weights_text.pack(anchor='w')

        btn_row = tk.Frame(f, bg=BG_DARK)
        btn_row.pack(pady=10)
        tk.Button(btn_row, text="Nueva Partida", command=self._manual_new_game,
                  bg=ACCENT_BLUE, fg="white", font=FONT_BTN,
                  relief=tk.FLAT, padx=16, pady=6, cursor='hand2').pack(side=tk.LEFT, padx=6)
        tk.Button(btn_row, text="Ver Árbol (Graphviz)", command=self._show_manual_tree,
                  bg=BG_CARD, fg=ACCENT_CYAN, font=FONT_BTN,
                  relief=tk.FLAT, padx=16, pady=6, cursor='hand2').pack(side=tk.LEFT, padx=6)

        self.manual_engine = None

    def _manual_new_game(self):
        if self.game_tree is None:
            return
        if self.manual_engine is None:
            self.manual_engine = TotitoGame(self.game_tree)

        if self.manual_engine.game_id and self.manual_engine.move_count > 0 and not self.manual_engine.game_over:
            self.manual_engine.game_over = True
            self.manual_engine.winner = 'draw'
            record = self.manual_engine.finalize()
            self.history_btree.insert(record.game_id, record)

        self.game_counter += 1
        self.lbl_counter.configure(text=str(self.game_counter))
        gid = f"M-{self.game_counter:04d}"
        self.manual_engine.reset(gid)
        self.lbl_mt_turn.configure(text="Turno: HUMANO (X)", fg=COLOR_X)
        self.lbl_mt_status.configure(text=f"Partida {gid}", fg=TEXT_DIM)
        self._refresh_manual_board()
        self._update_weights_display()

    def _refresh_manual_board(self):
        if not self.manual_engine:
            return
        board = self.manual_engine.board
        winning = self.manual_engine.get_winning_cells() if self.manual_engine.game_over else None
        for i, btn in enumerate(self.train_cells):
            val = board[i]
            color = COLOR_X if val == PLAYER_X else (COLOR_O if val == PLAYER_O else TEXT_MAIN)
            bg = BG_CARD
            if winning and i in winning:
                bg = "#1a3a1a" if val == PLAYER_O else "#3a1a1a"
            btn.configure(text=val if val != EMPTY else "", fg=color, bg=bg,
                          state=tk.DISABLED if (val != EMPTY or self.manual_engine.game_over) else tk.NORMAL)

    def _update_weights_display(self):
        if not self.manual_engine or not self.game_tree:
            return
        board = self.manual_engine.get_board_tuple()
        node = self.game_tree.get_node(board)
        self.mt_weights_text.configure(state=tk.NORMAL)
        self.mt_weights_text.delete("1.0", tk.END)
        if node:
            child = node.children
            while child is not None:
                if child.player == PLAYER_O:
                    pos_names = ["↖","↑","↗","←","·","→","↙","↓","↘"]
                    n = pos_names[child.move] if child.move is not None else "?"
                    line = f"  Pos {child.move} {n}  peso: {child.weight:.3f}  v:{child.visits}\n"
                    self.mt_weights_text.insert(tk.END, line)
                child = child.next_sibling
        self.mt_weights_text.configure(state=tk.DISABLED)

    def _manual_human_move(self, pos):
        if self.manual_engine is None:
            self._manual_new_game()
            return
        if self.manual_engine.game_over:
            return
        if self.manual_engine.current_player != PLAYER_X:
            return
        if self.manual_engine.make_move(pos):
            self._refresh_manual_board()
            self._update_weights_display()
            if self.manual_engine.game_over:
                self._end_manual_game()
            else:
                self.lbl_mt_turn.configure(text="Turno: IA (O)", fg=COLOR_O)
                self.after(2500, self._manual_ai_move)

    def _manual_ai_move(self):
        if not self.manual_engine or self.manual_engine.game_over:
            return
        pos = self.manual_engine.get_ai_move()
        if pos is not None:
            self.manual_engine.make_move(pos)
            self._refresh_manual_board()
            self._update_weights_display()
            if self.manual_engine.game_over:
                self._end_manual_game()
            else:
                self.lbl_mt_turn.configure(text="Turno: HUMANO (X)", fg=COLOR_X)

    def _end_manual_game(self):
        record = self.manual_engine.finalize()
        self.history_btree.insert(record.game_id, record)
        w = record.winner
        if w == PLAYER_X:
            msg = "🎉 ¡Ganaste!"
            color = COLOR_X
        elif w == PLAYER_O:
            msg = "🤖 IA ganó. Pesos ajustados ↑"
            color = COLOR_O
            if self.iterations_to_win.get() == "—":
                self.iterations_to_win.set(str(self.history_btree.get_total()))
        else:
            msg = "🤝 Empate"
            color = COLOR_DRAW
        self.lbl_mt_status.configure(text=msg, fg=color)
        self.lbl_mt_turn.configure(text="Partida terminada", fg=TEXT_DIM)
        self._refresh_manual_board()

    def _show_manual_tree(self):
        if not self.manual_engine:
            return
        board = self.manual_engine.get_board_tuple()
        gid = self.manual_engine.game_id or "M-0000"
        path = visualize_game_tree(self.game_tree, board, gid)
        if path and os.path.exists(path):
            self._open_file(path)
        else:
            messagebox.showinfo("Graphviz", "No se pudo generar la visualización.\nVerifica que Graphviz esté instalado.")

    def _build_auto_train_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["auto_train"] = f

        tk.Label(f, text="⚡  ENTRENAMIENTO AUTOMÁTICO",
                 bg=BG_DARK, fg=ACCENT_CYAN, font=FONT_TITLE).pack(pady=(20,4), padx=30, anchor='w')
        tk.Label(f, text="Simula múltiples partidas para que la IA aprenda de forma autónoma.",
                 bg=BG_DARK, fg=TEXT_DIM, font=FONT_BODY).pack(padx=30, anchor='w')

        tk.Frame(f, bg=BORDER, height=1).pack(fill=tk.X, padx=30, pady=10)

        config_row = tk.Frame(f, bg=BG_DARK)
        config_row.pack(padx=30, pady=8, anchor='w')

        tk.Label(config_row, text="Número de partidas a simular:", bg=BG_DARK,
                 fg=TEXT_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0,10))
        self.auto_num_var = tk.StringVar(value="100")
        tk.Entry(config_row, textvariable=self.auto_num_var, width=8,
                 bg=BG_CARD, fg=TEXT_MAIN, font=FONT_BODY,
                 insertbackground=TEXT_MAIN, relief=tk.FLAT).pack(side=tk.LEFT)

        tk.Button(config_row, text="▶  INICIAR ENTRENAMIENTO",
                  command=self._start_auto_train,
                  bg=COLOR_O, fg="white", font=FONT_BTN,
                  relief=tk.FLAT, padx=16, pady=6, cursor='hand2').pack(side=tk.LEFT, padx=16)

        prog_frame = tk.Frame(f, bg=BG_DARK)
        prog_frame.pack(fill=tk.X, padx=30, pady=4)
        self.auto_progress = ttk.Progressbar(prog_frame, length=500, mode='determinate')
        self.auto_progress.pack(side=tk.LEFT)
        self.auto_prog_lbl = tk.Label(prog_frame, text="", bg=BG_DARK, fg=TEXT_DIM, font=FONT_SMALL)
        self.auto_prog_lbl.pack(side=tk.LEFT, padx=10)

        tk.Label(f, text="Reporte de entrenamiento:", bg=BG_DARK, fg=TEXT_DIM,
                 font=FONT_BODY).pack(padx=30, anchor='w', pady=(10,2))

        report_frame = tk.Frame(f, bg=BG_DARK)
        report_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0,20))

        self.auto_report = tk.Text(report_frame, bg=BG_CARD, fg=TEXT_MAIN, font=FONT_SMALL,
                                    relief=tk.FLAT, state=tk.DISABLED, wrap=tk.WORD)
        scrollbar = tk.Scrollbar(report_frame, command=self.auto_report.yview)
        self.auto_report.configure(yscrollcommand=scrollbar.set)
        self.auto_report.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _start_auto_train(self):
        if not self.trainer:
            return
        try:
            n = int(self.auto_num_var.get())
            if n <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingresa un número válido de partidas.")
            return

        self.auto_progress['maximum'] = n
        self.auto_progress['value'] = 0
        self._set_report("⏳ Entrenando...\n")

        def progress_cb(done, total, wins_o, wins_x, draws):
            self.after(0, lambda: self._update_auto_progress(done, total, wins_o, wins_x, draws))

        def train_thread():
            base_id = self.game_counter
            stats, records = self.trainer.train(n, progress_callback=progress_cb)

            rec = records.head
            idx = base_id + 1
            while rec is not None:
                rec.data.game_id = f"A-{idx:04d}"
                self.history_btree.insert(rec.data.game_id, rec.data)
                idx += 1
                rec = rec.next

            self.game_counter += n
            self.after(0, lambda: self._auto_train_done(stats, records))

        threading.Thread(target=train_thread, daemon=True).start()

    def _update_auto_progress(self, done, total, wins_o, wins_x, draws):
        self.auto_progress['value'] = done
        pct = done / total * 100
        self.auto_prog_lbl.configure(text=f"{done}/{total} ({pct:.0f}%)")

    def _auto_train_done(self, stats, records):
        self.lbl_counter.configure(text=str(self.game_counter))
        self.auto_progress['value'] = stats['total']

        if stats['first_win_at'] and self.iterations_to_win.get() == "—":
            self.iterations_to_win.set(str(stats['first_win_at']))

        report = "═══════════════════════════════\n"
        report += "     REPORTE DE ENTRENAMIENTO\n"
        report += "═══════════════════════════════\n"
        report += f"  Total de partidas:  {stats['total']}\n"
        report += f"  Victorias IA (O):   {stats['wins_o']}  ({stats['win_rate']:.1f}%)\n"
        report += f"  Victorias Humano:   {stats['wins_x']}\n"
        report += f"  Empates:            {stats['draws']}\n"
        if stats['first_win_at']:
            report += f"  1ª victoria IA en: partida #{stats['first_win_at']}\n"
        else:
            report += "  1ª victoria IA:    no se registró\n"
        report += "═══════════════════════════════\n\n"
        report += "Últimas 20 partidas simuladas:\n"
        report += "───────────────────────────────\n"

        all_r = records.to_python_list()
        start = max(0, len(all_r) - 20)
        for rec in all_r[start:]:
            icon = "O ✓" if rec.winner == PLAYER_O else ("X ✓" if rec.winner == PLAYER_X else "= ")
            report += f"  [{icon}] {rec.game_id}: {rec.summary}\n"

        self._set_report(report)

    def _set_report(self, text):
        self.auto_report.configure(state=tk.NORMAL)
        self.auto_report.delete("1.0", tk.END)
        self.auto_report.insert(tk.END, text)
        self.auto_report.configure(state=tk.DISABLED)

    def _build_history_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["history"] = f

        header = tk.Frame(f, bg=BG_DARK)
        header.pack(fill=tk.X, padx=30, pady=(20,4))
        tk.Label(header, text="📋  HISTORIAL DE PARTIDAS",
                 bg=BG_DARK, fg=ACCENT_CYAN, font=FONT_TITLE).pack(side=tk.LEFT)
        tk.Button(header, text="Ver Árbol B", command=self._show_btree_viz,
                  bg=BG_CARD, fg=ACCENT_CYAN, font=FONT_BTN,
                  relief=tk.FLAT, padx=12, pady=4, cursor='hand2').pack(side=tk.RIGHT)

        tk.Frame(f, bg=BORDER, height=1).pack(fill=tk.X, padx=30, pady=6)

        cols = ("ID", "Resultado", "Movimientos", "Resumen")
        self.history_tree_widget = ttk.Treeview(f, columns=cols, show='headings', height=18)

        style = ttk.Style()
        style.theme_use('default')
        style.configure("Treeview",
                         background=BG_CARD, foreground=TEXT_MAIN,
                         fieldbackground=BG_CARD, font=FONT_SMALL, rowheight=28)
        style.configure("Treeview.Heading",
                         background=BG_PANEL, foreground=ACCENT_CYAN, font=FONT_BTN)
        style.map("Treeview", background=[('selected', ACCENT_BLUE)])

        widths = [100, 120, 110, 350]
        for col, w in zip(cols, widths):
            self.history_tree_widget.heading(col, text=col)
            self.history_tree_widget.column(col, width=w, anchor='center')

        scrollbar = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.history_tree_widget.yview)
        self.history_tree_widget.configure(yscrollcommand=scrollbar.set)
        self.history_tree_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(30,0), pady=10)
        scrollbar.pack(side=tk.LEFT, fill=tk.Y, pady=10)

    def _refresh_history(self):
        if not self.history_btree:
            return
        for row in self.history_tree_widget.get_children():
            self.history_tree_widget.delete(row)

        records = self.history_btree.get_all_records()
        for key, record in records:
            w = record.winner
            result = "IA (O) ✓" if w == PLAYER_O else ("Humano (X) ✓" if w == PLAYER_X else "Empate")
            self.history_tree_widget.insert("", tk.END, values=(
                record.game_id, result, record.total_moves, record.summary
            ))

    def _show_btree_viz(self):
        if not self.history_btree:
            return
        path = visualize_btree(self.history_btree)
        if path and os.path.exists(path):
            self._open_file(path)
        else:
            messagebox.showinfo("Graphviz", "No se pudo generar la visualización del Árbol B.")

    def _build_stats_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["stats"] = f

        tk.Label(f, text="📊  ESTADÍSTICAS",
                 bg=BG_DARK, fg=ACCENT_CYAN, font=FONT_TITLE).pack(pady=(20,4), padx=30, anchor='w')
        tk.Frame(f, bg=BORDER, height=1).pack(fill=tk.X, padx=30, pady=10)

        self.stats_frame_inner = tk.Frame(f, bg=BG_DARK)
        self.stats_frame_inner.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)

    def _refresh_stats(self):
        for w in self.stats_frame_inner.winfo_children():
            w.destroy()

        if not self.history_btree or not self.game_tree:
            tk.Label(self.stats_frame_inner, text="Sin datos aún. Juega algunas partidas primero.",
                     bg=BG_DARK, fg=TEXT_DIM, font=FONT_BODY).pack(pady=20)
            return

        records = self.history_btree.get_all_records().to_python_list()
        total = len(records)

        if total == 0:
            tk.Label(self.stats_frame_inner, text="Sin datos aún. Juega algunas partidas primero.",
                     bg=BG_DARK, fg=TEXT_DIM, font=FONT_BODY).pack(pady=20)
            return

        wins_o = sum(1 for _, r in records if r.winner == PLAYER_O)
        wins_x = sum(1 for _, r in records if r.winner == PLAYER_X)
        draws = sum(1 for _, r in records if r.winner == 'draw')

        stats = [
            ("Total partidas registradas", str(total), ACCENT_CYAN),
            ("Victorias IA (O)", f"{wins_o}  ({wins_o/total*100:.1f}%)", COLOR_O),
            ("Victorias Humano (X)", f"{wins_x}  ({wins_x/total*100:.1f}%)", COLOR_X),
            ("Empates", f"{draws}  ({draws/total*100:.1f}%)", COLOR_DRAW),
            ("Nodos en el árbol de juego", f"{self.game_tree.get_node_count():,}", ACCENT_BLUE),
            ("Grado del Árbol B", str(self.history_btree.t), TEXT_MAIN),
            ("Altura del Árbol B", str(self.history_btree._height(self.history_btree.root)), TEXT_MAIN),
            ("1ª victoria IA en iteración", self.iterations_to_win.get(), COLOR_O),
        ]

        for label, value, color in stats:
            row = tk.Frame(self.stats_frame_inner, bg=BG_CARD, pady=8)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=f"  {label}", bg=BG_CARD, fg=TEXT_DIM,
                     font=FONT_BODY, width=32, anchor='w').pack(side=tk.LEFT, padx=10)
            tk.Label(row, text=value, bg=BG_CARD, fg=color,
                     font=("Courier New", 13, "bold")).pack(side=tk.LEFT)

    def _build_members_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["members"] = f

        tk.Label(f, text="👥  INTEGRANTES DEL GRUPO",
                 bg=BG_DARK, fg=ACCENT_CYAN, font=FONT_TITLE).pack(pady=(20,4), padx=30, anchor='w')
        tk.Label(f, text="Universidad Mariano Gálvez · Programación III · Primer Semestre 2026",
                 bg=BG_DARK, fg=TEXT_DIM, font=FONT_BODY).pack(padx=30, anchor='w')

        tk.Frame(f, bg=BORDER, height=1).pack(fill=tk.X, padx=30, pady=10)

        self.members_frame_inner = tk.Frame(f, bg=BG_DARK)
        self.members_frame_inner.pack(fill=tk.BOTH, expand=True, padx=30)
        self._render_members()

        tk.Button(f, text="✏  Editar Integrantes", command=self._edit_members,
                  bg=ACCENT_BLUE, fg="white", font=FONT_BTN,
                  relief=tk.FLAT, padx=16, pady=8, cursor='hand2').pack(pady=16)

    def _render_members(self):
        for w in self.members_frame_inner.winfo_children():
            w.destroy()
        for i, m in enumerate(self.members):
            card = tk.Frame(self.members_frame_inner, bg=BG_CARD, pady=12)
            card.pack(fill=tk.X, pady=6)
            tk.Label(card, text=f"  #{i+1}", bg=BG_CARD, fg=TEXT_DIM,
                     font=FONT_BODY, width=4).pack(side=tk.LEFT)
            tk.Label(card, text=m['nombre'], bg=BG_CARD, fg=TEXT_MAIN,
                     font=("Courier New", 11, "bold"), width=28, anchor='w').pack(side=tk.LEFT)
            tk.Label(card, text=f"Carnet: {m['carnet']}", bg=BG_CARD, fg=ACCENT_CYAN,
                     font=FONT_BODY, width=20).pack(side=tk.LEFT)
            tk.Label(card, text=f"Sección: {m['seccion']}", bg=BG_CARD, fg=TEXT_DIM,
                     font=FONT_BODY).pack(side=tk.LEFT)

    def _edit_members(self):
        win = tk.Toplevel(self)
        win.title("Editar Integrantes")
        win.configure(bg=BG_DARK)
        win.geometry("500x380")

        tk.Label(win, text="Editar Integrantes", bg=BG_DARK, fg=ACCENT_CYAN,
                 font=FONT_HEADER).pack(pady=10)

        entries = []
        for m in self.members:
            row = tk.Frame(win, bg=BG_DARK)
            row.pack(fill=tk.X, padx=20, pady=4)
            name_var = tk.StringVar(value=m['nombre'])
            carnet_var = tk.StringVar(value=m['carnet'])
            sec_var = tk.StringVar(value=m['seccion'])
            tk.Entry(row, textvariable=name_var, width=22, bg=BG_CARD, fg=TEXT_MAIN,
                     font=FONT_SMALL, relief=tk.FLAT, insertbackground=TEXT_MAIN).pack(side=tk.LEFT, padx=2)
            tk.Entry(row, textvariable=carnet_var, width=14, bg=BG_CARD, fg=TEXT_MAIN,
                     font=FONT_SMALL, relief=tk.FLAT, insertbackground=TEXT_MAIN).pack(side=tk.LEFT, padx=2)
            tk.Entry(row, textvariable=sec_var, width=5, bg=BG_CARD, fg=TEXT_MAIN,
                     font=FONT_SMALL, relief=tk.FLAT, insertbackground=TEXT_MAIN).pack(side=tk.LEFT, padx=2)
            entries.append((name_var, carnet_var, sec_var))

        def save():
            for i, (nv, cv, sv) in enumerate(entries):
                self.members[i] = {'nombre': nv.get(), 'carnet': cv.get(), 'seccion': sv.get()}
            self._render_members()
            win.destroy()

        tk.Button(win, text="Guardar", command=save,
                  bg=COLOR_O, fg="white", font=FONT_BTN,
                  relief=tk.FLAT, padx=20, pady=6, cursor='hand2').pack(pady=16)

    def _build_config_frame(self):
        f = tk.Frame(self.content, bg=BG_DARK)
        self.frames["config"] = f

        tk.Label(f, text="⚙️  CONFIGURACIÓN",
                 bg=BG_DARK, fg=ACCENT_CYAN, font=FONT_TITLE).pack(pady=(20,4), padx=30, anchor='w')
        tk.Frame(f, bg=BORDER, height=1).pack(fill=tk.X, padx=30, pady=10)

        card = tk.Frame(f, bg=BG_CARD, pady=20, padx=20)
        card.pack(fill=tk.X, padx=30, pady=10)

        tk.Label(card, text="Grado mínimo del Árbol B (t):",
                 bg=BG_CARD, fg=TEXT_MAIN, font=FONT_BODY).pack(anchor='w')
        tk.Label(card, text="Define cuántas claves puede tener cada nodo del árbol B.\nValor mínimo: 2  |  Rango recomendado: 2 - 10",
                 bg=BG_CARD, fg=TEXT_DIM, font=FONT_SMALL).pack(anchor='w', pady=(4,10))

        spin_row = tk.Frame(card, bg=BG_CARD)
        spin_row.pack(anchor='w')
        tk.Spinbox(spin_row, from_=2, to=10, textvariable=self.btree_degree, width=5,
                   bg=BG_DARK, fg=TEXT_MAIN, font=FONT_BODY, relief=tk.FLAT,
                   buttonbackground=BG_PANEL).pack(side=tk.LEFT)
        tk.Label(spin_row, text="  (se aplica al reiniciar el sistema)",
                 bg=BG_CARD, fg=TEXT_DIM, font=FONT_SMALL).pack(side=tk.LEFT)

        tk.Button(f, text="Aplicar y Reiniciar Sistema",
                  command=self._apply_config,
                  bg=ACCENT_BLUE, fg="white", font=FONT_BTN,
                  relief=tk.FLAT, padx=16, pady=8, cursor='hand2').pack(padx=30, anchor='w', pady=10)

        tk.Label(f, text="⚠  Al aplicar, se reiniciará el historial y los pesos aprendidos.",
                 bg=BG_DARK, fg=COLOR_DRAW, font=FONT_SMALL).pack(padx=30, anchor='w')

    def _apply_config(self):
        if not messagebox.askyesno("Aplicar configuración",
                                    f"¿Aplicar grado t={self.btree_degree.get()}?\nEsto reiniciará el historial y los pesos."):
            return
        if self.game_tree:
            self.game_tree.reset_weights()
        degree = self.btree_degree.get()
        self.history_btree = BTree(t=degree)
        self.game_counter = 0
        self.lbl_counter.configure(text="0")
        self.iterations_to_win.set("—")
        messagebox.showinfo("Configuración aplicada",
                             f"Árbol B reiniciado con grado t={degree}.\nEl sistema está listo.")

    def _reset_all(self):
        if not messagebox.askyesno("Reiniciar", "¿Reiniciar todo? Se perderán el historial y los pesos aprendidos."):
            return
        if self.game_tree:
            self.game_tree.reset_weights()
        if self.history_btree:
            self.history_btree.reset()
        self.game_counter = 0
        self.lbl_counter.configure(text="0")
        self.iterations_to_win.set("—")
        messagebox.showinfo("Reiniciado", "El sistema ha sido reiniciado.")

    def _open_file(self, path):
        try:
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.run(["open", path])
            else:
                subprocess.run(["xdg-open", path])
        except Exception as e:
            messagebox.showinfo("Archivo generado", f"Visualización guardada en:\n{path}")


def main():
    app = TotitoApp()
    app.mainloop()


if __name__ == "__main__":
    main()
