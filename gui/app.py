"""
app.py — Interface graphique Tkinter du Keyce OpenAPI Generator
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import sys
from pathlib import Path
 
# Ajouter la racine du projet au path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
 
from generator.parser import OpenAPIParser
from generator.writer import SDKWriter
 
 
class KeyceGeneratorApp:
    """Application principale Tkinter du Keyce OpenAPI Generator."""
 
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Keyce OpenAPI Generator")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        self.root.configure(bg="#1E2A3A")
 
        self.spec_path = tk.StringVar()
        self.output_dir = tk.StringVar(value=str(ROOT / "output"))
        self.parser = None
 
        self._build_ui()
 
    # ── Construction de l'UI ─────────────────────────────────
 
    def _build_ui(self):
        """Construit tous les widgets de la fenêtre."""
        # Titre
        title_frame = tk.Frame(self.root, bg="#1E2A3A")
        title_frame.pack(fill=tk.X, padx=20, pady=(20, 5))
        tk.Label(title_frame, text="⚙ Keyce OpenAPI Generator",
                 font=("Arial", 20, "bold"), fg="#4FC3F7", bg="#1E2A3A").pack()
        tk.Label(title_frame, text="Générateur de SDK Python basé sur OpenAPI 3.0",
                 font=("Arial", 11), fg="#90CAF9", bg="#1E2A3A").pack()
 
        ttk.Separator(self.root).pack(fill=tk.X, padx=20, pady=10)
 
        # Sélection du fichier spec
        file_frame = tk.LabelFrame(self.root, text=" 1. Fichier OpenAPI (YAML/JSON) ",
                                   font=("Arial", 10, "bold"), fg="#4FC3F7",
                                   bg="#263850", bd=2)
        file_frame.pack(fill=tk.X, padx=20, pady=5)
 
        inner = tk.Frame(file_frame, bg="#263850")
        inner.pack(fill=tk.X, padx=10, pady=8)
        tk.Entry(inner, textvariable=self.spec_path, width=65,
                 font=("Courier New", 10), bg="#1A2535", fg="#E0E0E0",
                 insertbackground="white").pack(side=tk.LEFT, padx=(0,8))
        tk.Button(inner, text="Parcourir...", command=self._browse_spec,
                  bg="#1976D2", fg="white", font=("Arial", 9, "bold"),
                  relief=tk.FLAT, padx=12).pack(side=tk.LEFT)
 
        # Dossier de sortie
        out_frame = tk.LabelFrame(self.root, text=" 2. Dossier de sortie ",
                                  font=("Arial", 10, "bold"), fg="#4FC3F7",
                                  bg="#263850", bd=2)
        out_frame.pack(fill=tk.X, padx=20, pady=5)
 
        inner2 = tk.Frame(out_frame, bg="#263850")
        inner2.pack(fill=tk.X, padx=10, pady=8)
        tk.Entry(inner2, textvariable=self.output_dir, width=65,
                 font=("Courier New", 10), bg="#1A2535", fg="#E0E0E0",
                 insertbackground="white").pack(side=tk.LEFT, padx=(0,8))
        tk.Button(inner2, text="Choisir...", command=self._browse_output,
                  bg="#1976D2", fg="white", font=("Arial", 9, "bold"),
                  relief=tk.FLAT, padx=12).pack(side=tk.LEFT)
 
        # Boutons d'action
        btn_frame = tk.Frame(self.root, bg="#1E2A3A")
        btn_frame.pack(fill=tk.X, padx=20, pady=12)
 
        self.btn_analyze = tk.Button(
            btn_frame, text="🔍 Analyser la spec",
            command=self._analyze, bg="#00796B", fg="white",
            font=("Arial", 11, "bold"), relief=tk.FLAT, padx=20, pady=8)
        self.btn_analyze.pack(side=tk.LEFT, padx=(0, 10))
 
        self.btn_generate = tk.Button(
            btn_frame, text="🚀 Générer le SDK",
            command=self._generate, bg="#E65100", fg="white",
            font=("Arial", 11, "bold"), relief=tk.FLAT, padx=20, pady=8)
        self.btn_generate.pack(side=tk.LEFT, padx=(0, 10))
 
        tk.Button(
            btn_frame, text="✖ Effacer le journal",
            command=self._clear_log, bg="#455A64", fg="white",
            font=("Arial", 10), relief=tk.FLAT, padx=12, pady=8
        ).pack(side=tk.LEFT)
 
        # Barre de progression
        self.progress = ttk.Progressbar(self.root, mode="indeterminate", length=860)
        self.progress.pack(padx=20, pady=(0,5))
 
        # Journal (console)
        log_frame = tk.LabelFrame(self.root, text=" Journal ",
                                  font=("Arial", 10, "bold"), fg="#4FC3F7",
                                  bg="#263850", bd=2)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0,20))
 
        self.log = scrolledtext.ScrolledText(
            log_frame, height=18, font=("Courier New", 10),
            bg="#0D1117", fg="#58D68D", insertbackground="white",
            state=tk.DISABLED)
        self.log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
 
        # Couleurs du journal
        self.log.tag_config("ERROR", foreground="#FF5252")
        self.log.tag_config("SUCCESS", foreground="#69F0AE")
        self.log.tag_config("INFO", foreground="#82B1FF")
        self.log.tag_config("NORMAL", foreground="#58D68D")
 
        self._log("Keyce OpenAPI Generator prêt. Charge une spec pour commencer.", "INFO")
 
    # ── Actions ──────────────────────────────────────────────
 
    def _browse_spec(self):
        path = filedialog.askopenfilename(
            title="Sélectionner la spec OpenAPI",
            filetypes=[("OpenAPI files", "*.yaml *.yml *.json"), ("All files", "*.*")]
        )
        if path:
            self.spec_path.set(path)
            self._log(f"Fichier sélectionné : {path}", "INFO")
 
    def _browse_output(self):
        path = filedialog.askdirectory(title="Dossier de sortie")
        if path:
            self.output_dir.set(path)
            self._log(f"Dossier de sortie : {path}", "INFO")
 
    def _analyze(self):
        path = self.spec_path.get().strip()
        if not path:
            messagebox.showwarning("Attention", "Sélectionne d'abord un fichier OpenAPI.")
            return
        threading.Thread(target=self._do_analyze, args=(path,), daemon=True).start()
 
    def _do_analyze(self, path):
        self._set_busy(True)
        try:
            self._log(f"Analyse de : {path}", "INFO")
            parser = OpenAPIParser(path)
            parser.load()
            self.parser = parser
            endpoints = parser.get_endpoints()
            schemas = parser.get_schemas()
 
            self._log(f"Titre        : {parser.get_title()}", "SUCCESS")
            self._log(f"Version API  : {parser.get_version()}", "SUCCESS")
            self._log(f"Base URL     : {parser.get_base_url()}", "SUCCESS")
            self._log(f"Endpoints    : {len(endpoints)}", "SUCCESS")
            self._log(f"Schemas      : {len(schemas)}", "SUCCESS")
            self._log("─" * 50, "NORMAL")
            for ep in endpoints:
                self._log(f"  {ep['method']:7} {ep['path']:40} {ep.get('summary','')}", "NORMAL")
        except Exception as e:
            self._log(f"ERREUR : {e}", "ERROR")
        finally:
            self._set_busy(False)
 
    def _generate(self):
        path = self.spec_path.get().strip()
        out  = self.output_dir.get().strip()
        if not path:
            messagebox.showwarning("Attention", "Sélectionne d'abord un fichier OpenAPI.")
            return
        threading.Thread(target=self._do_generate, args=(path, out), daemon=True).start()
 
    def _do_generate(self, path, out_dir):
        self._set_busy(True)
        try:
            self._log(f"Démarrage de la génération...", "INFO")
            parser = OpenAPIParser(path)
            parser.load()
            writer = SDKWriter(parser, out_dir)
            result = writer.generate()
            self._log(f"SDK généré avec succès !", "SUCCESS")
            self._log(f"Fichier : {result}", "SUCCESS")
            messagebox.showinfo("Succès", f"SDK généré !\n{result}")
        except Exception as e:
            self._log(f"ERREUR : {e}", "ERROR")
            messagebox.showerror("Erreur", str(e))
        finally:
            self._set_busy(False)
 
    def _clear_log(self):
        self.log.configure(state=tk.NORMAL)
        self.log.delete("1.0", tk.END)
        self.log.configure(state=tk.DISABLED)
 
    # ── Utilitaires UI ───────────────────────────────────────
 
    def _log(self, message: str, tag: str = "NORMAL"):
        """Thread-safe : ajoute une ligne dans le journal."""
        def _write():
            self.log.configure(state=tk.NORMAL)
            self.log.insert(tk.END, message + "\n", tag)
            self.log.see(tk.END)
            self.log.configure(state=tk.DISABLED)
        self.root.after(0, _write)
 
    def _set_busy(self, busy: bool):
        """Active/désactive la barre de progression et les boutons."""
        def _update():
            if busy:
                self.progress.start(10)
                self.btn_analyze.configure(state=tk.DISABLED)
                self.btn_generate.configure(state=tk.DISABLED)
            else:
                self.progress.stop()
                self.btn_analyze.configure(state=tk.NORMAL)
                self.btn_generate.configure(state=tk.NORMAL)
        self.root.after(0, _update)
 
 
def launch():
    root = tk.Tk()
    app = KeyceGeneratorApp(root)
    root.mainloop()
 
 
if __name__ == "__main__":
    launch()