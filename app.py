import os
import queue
import subprocess
import threading
from tkinter import filedialog, messagebox

import customtkinter as ctk

import core


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("APEX SSD Cleaner")
        self.geometry("760x560")
        self.minsize(640, 480)
        self.fila = queue.Queue()
        self.temporarios = []

        ctk.CTkLabel(self, text="APEX SSD Cleaner", font=("Segoe UI", 24, "bold")).pack(pady=(16, 8))
        self.uso = ctk.CTkLabel(self, text="")
        self.uso.pack()
        self.barra = ctk.CTkProgressBar(self)
        self.barra.pack(fill="x", padx=24, pady=8)

        botoes = ctk.CTkFrame(self, fg_color="transparent")
        botoes.pack(pady=8)
        self.b_analisar = ctk.CTkButton(botoes, text="Analisar temporários", command=self.analisar)
        self.b_limpar = ctk.CTkButton(botoes, text="Limpar", command=self.limpar, state="disabled")
        self.b_maiores = ctk.CTkButton(botoes, text="Maiores arquivos", command=self.maiores)
        for b in (self.b_analisar, self.b_limpar, self.b_maiores):
            b.pack(side="left", padx=6)

        self.saida = ctk.CTkTextbox(self, font=("Consolas", 12), wrap="none")
        self.saida.pack(fill="both", expand=True, padx=24, pady=(8, 20))
        self.saida.bind("<Double-Button-1>", self.abrir_local)

        self.atualizar_disco()
        self.after(100, self.verificar_fila)

    def atualizar_disco(self):
        total, usado, livre = core.disco()
        self.uso.configure(text=f"Usado: {core.formatar(usado)} de {core.formatar(total)}  •  Livre: {core.formatar(livre)}")
        self.barra.set(usado / total)

    def escrever(self, texto):
        self.saida.delete("1.0", "end")
        self.saida.insert("end", texto)

    def executar(self, tarefa, ao_terminar):
        """Roda em segundo plano para a janela não travar."""
        for b in (self.b_analisar, self.b_limpar, self.b_maiores):
            b.configure(state="disabled")
        self.escrever("Trabalhando...")

        def trabalho():
            try:
                self.fila.put((ao_terminar, tarefa()))
            except Exception as erro:
                self.fila.put((lambda e: self.escrever(f"Erro: {e}"), erro))

        threading.Thread(target=trabalho, daemon=True).start()

    def verificar_fila(self):
        try:
            funcao, resultado = self.fila.get_nowait()
        except queue.Empty:
            pass
        else:
            self.b_analisar.configure(state="normal")
            self.b_maiores.configure(state="normal")
            funcao(resultado)
        self.after(100, self.verificar_fila)

    def analisar(self):
        self.executar(lambda: core.analisar_temporarios(core.pastas_temporarias()), self.mostrar_analise)

    def mostrar_analise(self, lista):
        self.temporarios = lista
        total = sum(t for _, t in lista)
        pastas = "\n".join(str(p) for p in core.pastas_temporarias())
        self.escrever(f"Pastas analisadas:\n{pastas}\n\n{len(lista)} arquivos com mais de 24h\n"
                      f"Espaço recuperável: {core.formatar(total)}\n\n"
                      + "\n".join(c for c, _ in lista[:200]))
        self.b_limpar.configure(state="normal" if lista else "disabled")

    def limpar(self):
        if messagebox.askyesno("Confirmar", f"Apagar {len(self.temporarios)} arquivos temporários?\nEles não vão para a Lixeira."):
            lista, self.temporarios = self.temporarios, []
            self.executar(lambda: core.limpar(lista), self.mostrar_limpeza)

    def mostrar_limpeza(self, resultado):
        liberado, apagados, falhas = resultado
        self.escrever(f"Liberado: {core.formatar(liberado)}\nApagados: {apagados}\nIgnorados (em uso ou sem permissão): {falhas}")
        self.atualizar_disco()

    def maiores(self):
        pasta = filedialog.askdirectory(title="Escolha uma pasta")
        if pasta:
            self.b_limpar.configure(state="disabled")
            self.executar(lambda: core.maiores_arquivos(pasta), self.mostrar_maiores)

    def mostrar_maiores(self, lista):
        linhas = [f"{core.formatar(t):>10}  {c}" for t, c in lista]
        self.escrever("Clique duas vezes para abrir o local do arquivo.\n\n" + "\n".join(linhas))

    def abrir_local(self, evento):
        linha = self.saida.get(f"@{evento.x},{evento.y} linestart", f"@{evento.x},{evento.y} lineend")
        caminho = linha[12:].strip()
        if os.path.isfile(caminho):
            subprocess.Popen(f'explorer /select,"{os.path.normpath(caminho)}"')


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    App().mainloop()
