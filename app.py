"""
JJ/Flexões — client-side desktop automator for Discord.

Same engine as JJFlexoes.lua (modes JJ / FLEXOES / ALTERNAR, começar de, parar em ->
auto-pause). v3: automatic window activation is now OPT-IN and only ever attempted
once per run (not per message) -- repeatedly calling SetForegroundWindow on an
already-focused window was dropping focus to nothing on some Windows setups. Default
behavior trusts the manual click from the countdown and never touches focus itself.

Requires: pyautogui, pyperclip  (pygetwindow only actually used on Windows, optional)
Run:      python app.py
"""

import subprocess
import sys
import threading
import time
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Optional

import pyautogui
import pyperclip

from numeros import MODOS, format_numero

SISTEMA = sys.platform  # 'win32', 'darwin', or something linux-like

MIN_DELAY = 1.0
MAX_DELAY = 30.0
CONTAGEM_INICIAL = 3  # seconds given to manually click into Discord before the first send


# ===================== WINDOW ACTIVATION (opt-in, attempted at most once per run) =====================
def ativar_discord() -> bool:
    """Best-effort, one-shot attempt to bring Discord to the front. Only ever called
    once per INICIAR press now, never per-message -- see the note above about why
    repeating this call was the actual bug."""
    try:
        if SISTEMA == "win32":
            import pygetwindow as gw
            candidatos = [w for w in gw.getAllWindows() if w.title.strip() and "discord" in w.title.lower()]
            if not candidatos:
                print("[JJ] Nenhuma janela com 'discord' no título foi encontrada.")
                return False
            janela = candidatos[0]
            print(f"[JJ] Janela encontrada: '{janela.title}' — a tentar ativar...")
            if janela.isMinimized:
                janela.restore()
            janela.activate()
            return True
        elif SISTEMA == "darwin":
            resultado = subprocess.run(
                ["osascript", "-e", 'tell application "Discord" to activate'],
                capture_output=True,
            )
            return resultado.returncode == 0
        else:
            resultado = subprocess.run(["wmctrl", "-a", "Discord"], capture_output=True)
            return resultado.returncode == 0
    except FileNotFoundError:
        return False
    except Exception as e:
        print(f"[JJ] Erro ao tentar ativar a janela: {e}")
        return False


def enviar_para_discord(texto: str) -> None:
    """Pastes into whatever currently has focus and presses Enter. Does NOT touch
    window focus itself -- that's entirely the countdown-click's job now."""
    anterior = None
    try:
        anterior = pyperclip.paste()
    except Exception:
        pass
    pyperclip.copy(texto)
    tecla_mod = "command" if SISTEMA == "darwin" else "ctrl"
    pyautogui.hotkey(tecla_mod, "v")
    time.sleep(0.08)
    pyautogui.press("enter")
    time.sleep(0.05)
    print(f"[JJ] Enviado: {texto}")
    if anterior is not None:
        try:
            pyperclip.copy(anterior)
        except Exception:
            pass


@dataclass
class Estado:
    rodando: bool = False
    pausado: bool = False
    modo: str = "JJ"
    numero_inicio: int = 1
    numero_parar: Optional[int] = None
    numero_atual: int = 1
    seq_index: int = 1
    delay: float = 2.0
    focar_automaticamente: bool = False


estado = Estado()
parar_thread = threading.Event()
thread_atual: Optional[threading.Thread] = None


def loop_envio(root: tk.Tk, ui_update):
    while estado.rodando and not parar_thread.is_set():
        if not estado.pausado:
            numero_enviado = estado.numero_atual
            texto = format_numero(numero_enviado, estado.modo, estado.seq_index)
            enviar_para_discord(texto)  # no window activation here, ever
            estado.numero_atual += 1
            estado.seq_index += 1
            if estado.numero_parar is not None and numero_enviado >= estado.numero_parar:
                estado.pausado = True
            root.after(0, ui_update, texto)
            time.sleep(estado.delay)
        else:
            time.sleep(0.2)


def construir_ui():
    root = tk.Tk()
    root.title("JJ/Flexões — Discord")
    root.geometry("260x450")
    root.configure(bg="#1e1e1e")
    root.attributes("-topmost", True)

    estilo_label = {"bg": "#1e1e1e", "fg": "#ffffff", "font": ("Segoe UI", 10, "bold")}

    tk.Label(root, text="Metodo JJ do SKO — Discord", **estilo_label).pack(pady=(10, 6))

    status_var = tk.StringVar(value="Parado.")
    tk.Label(root, textvariable=status_var, bg="#1e1e1e", fg="#bbbbbb", font=("Segoe UI", 9), wraplength=230, justify="left").pack(pady=(0, 8))

    def ui_update(texto_enviado):
        status_var.set(f"Último: {texto_enviado}\nPróximo: {estado.numero_atual}")

    botao_iniciar = tk.Button(root, text="INICIAR", bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"))
    botao_iniciar.pack(fill="x", padx=14, pady=4)

    botao_pausar = tk.Button(root, text="PAUSAR", bg="#f1c40f", fg="white", font=("Segoe UI", 10, "bold"))
    botao_pausar.pack(fill="x", padx=14, pady=4)

    botao_modo = tk.Button(root, text="MODO: JJ", bg="#3498db", fg="white", font=("Segoe UI", 10, "bold"))
    botao_modo.pack(fill="x", padx=14, pady=4)

    cores_modo = {"JJ": "#3498db", "FLEXOES": "#9b59b6", "ALTERNAR": "#e67e22"}
    rotulos_modo = {"JJ": "MODO: JJ", "FLEXOES": "MODO: FLEXÕES", "ALTERNAR": "MODO: ALTERNAR"}

    def alternar_modo():
        i = MODOS.index(estado.modo)
        estado.modo = MODOS[(i + 1) % len(MODOS)]
        botao_modo.config(text=rotulos_modo[estado.modo], bg=cores_modo[estado.modo])

    botao_modo.config(command=alternar_modo)

    tk.Label(root, text="Começar de:", **estilo_label).pack(anchor="w", padx=14, pady=(10, 0))
    entrada_inicio = tk.Entry(root, bg="#323232", fg="white", insertbackground="white")
    entrada_inicio.insert(0, "1")
    entrada_inicio.pack(fill="x", padx=14, pady=(2, 0))

    def ao_sair_inicio(_evento=None):
        texto = "".join(c for c in entrada_inicio.get() if c.isdigit())
        n = int(texto) if texto else 1
        estado.numero_inicio = max(1, n)
        entrada_inicio.delete(0, tk.END)
        entrada_inicio.insert(0, str(estado.numero_inicio))

    entrada_inicio.bind("<FocusOut>", ao_sair_inicio)
    entrada_inicio.bind("<Return>", ao_sair_inicio)

    tk.Label(root, text="Parar em: (vazio = sem limite)", **estilo_label).pack(anchor="w", padx=14, pady=(10, 0))
    entrada_parar = tk.Entry(root, bg="#323232", fg="white", insertbackground="white")
    entrada_parar.pack(fill="x", padx=14, pady=(2, 0))

    def ao_sair_parar(_evento=None):
        texto = "".join(c for c in entrada_parar.get() if c.isdigit())
        estado.numero_parar = int(texto) if texto else None
        entrada_parar.delete(0, tk.END)
        if estado.numero_parar is not None:
            entrada_parar.insert(0, str(estado.numero_parar))

    entrada_parar.bind("<FocusOut>", ao_sair_parar)
    entrada_parar.bind("<Return>", ao_sair_parar)

    tk.Label(root, text="Delay (segundos):", **estilo_label).pack(anchor="w", padx=14, pady=(10, 0))
    delay_var = tk.DoubleVar(value=estado.delay)

    def ao_mudar_delay(valor):
        estado.delay = round(float(valor), 1)
        delay_rotulo.config(text=f"Delay: {estado.delay}s")

    delay_rotulo = tk.Label(root, text=f"Delay: {estado.delay}s", **estilo_label)
    delay_rotulo.pack(anchor="w", padx=14)
    escala_delay = tk.Scale(
        root, from_=MIN_DELAY, to=MAX_DELAY, resolution=0.1, orient="horizontal",
        variable=delay_var, command=ao_mudar_delay, bg="#1e1e1e", fg="white",
        troughcolor="#323232", highlightthickness=0,
    )
    escala_delay.pack(fill="x", padx=14, pady=(0, 6))

    foco_auto_var = tk.BooleanVar(value=False)
    foco_auto_check = tk.Checkbutton(
        root, text="Tentar focar Discord automaticamente (experimental)",
        variable=foco_auto_var, bg="#1e1e1e", fg="#bbbbbb", selectcolor="#323232",
        activebackground="#1e1e1e", activeforeground="#ffffff", font=("Segoe UI", 8),
        wraplength=230, justify="left",
        command=lambda: setattr(estado, "focar_automaticamente", foco_auto_var.get()),
    )
    foco_auto_check.pack(anchor="w", padx=12, pady=(0, 8))

    def reiniciar_estado():
        estado.rodando = False
        estado.pausado = False
        estado.numero_atual = estado.numero_inicio
        estado.seq_index = 1
        botao_iniciar.config(text="INICIAR", bg="#2ecc71")
        botao_pausar.config(text="PAUSAR", bg="#f1c40f")
        status_var.set("Parado.")

    contagem_cancelada = {"valor": False}

    def comecar_de_verdade():
        global thread_atual
        if contagem_cancelada["valor"]:
            return
        status_var.set("A correr…")
        thread_atual = threading.Thread(target=loop_envio, args=(root, ui_update), daemon=True)
        thread_atual.start()

    def contagem_decrescente(segundos_restantes):
        if contagem_cancelada["valor"]:
            return
        if segundos_restantes > 0:
            status_var.set(f"Clica no Discord agora! A começar em {segundos_restantes}…")
            root.after(1000, contagem_decrescente, segundos_restantes - 1)
        else:
            comecar_de_verdade()

    def ao_clicar_iniciar():
        if not estado.rodando:
            ao_sair_inicio()
            ao_sair_parar()
            estado.rodando = True
            estado.pausado = False
            estado.numero_atual = estado.numero_inicio
            estado.seq_index = 1
            parar_thread.clear()
            contagem_cancelada["valor"] = False
            botao_iniciar.config(text="PARAR", bg="#e74c3c")
            if estado.focar_automaticamente:
                ativar_discord()  # at most once per run, right here, never again until next INICIAR
            contagem_decrescente(CONTAGEM_INICIAL)
        else:
            contagem_cancelada["valor"] = True
            parar_thread.set()
            reiniciar_estado()

    def ao_clicar_pausar():
        if not estado.rodando:
            return
        estado.pausado = not estado.pausado
        if estado.pausado:
            botao_pausar.config(text="DESPAUSAR", bg="#2ecc71")
            status_var.set(f"Pausado em {estado.numero_atual}.")
        else:
            botao_pausar.config(text="PAUSAR", bg="#f1c40f")
            status_var.set("A correr…")

    botao_iniciar.config(command=ao_clicar_iniciar)
    botao_pausar.config(command=ao_clicar_pausar)

    def ao_fechar():
        parar_thread.set()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", ao_fechar)
    return root


def main():
    pyautogui.FAILSAFE = True
    root = construir_ui()
    root.mainloop()


if __name__ == "__main__":
    main()