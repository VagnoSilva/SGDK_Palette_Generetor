#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gerador_paleta_rgba4444_perfeito.py
Carrega um arquivo .hex (16 linhas, RRGGBB) e gera um .h/.c com array u16 no
formato exato usado (A B G R), usando os 4 bits mais significativos de cada canal.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import os

def sanitize_line(s: str) -> str:
    s = s.strip()
    if s.startswith("#"):
        s = s[1:]
    return s.lower()

def rgb_to_rgba4444_perfeito(hex_rgb: str) -> str:
    """
    Conversão *exata*:
      - pega os 4 bits mais significativos de cada canal (component >> 4)
      - armaze na ordem A (0xF) | B4 << 8 | G4 << 4 | R4
    """
    if len(hex_rgb) != 6:
        raise ValueError("Cada linha deve ter 6 hex digits: RRGGBB")
    r = int(hex_rgb[0:2], 16)
    g = int(hex_rgb[2:4], 16)
    b = int(hex_rgb[4:6], 16)

    R4 = r >> 4   # top 4 bits
    G4 = g >> 4
    B4 = b >> 4

    A = 0xF
    value = (A << 12) | (B4 << 8) | (G4 << 4) | (R4)
    return f"0x{value:04X}"

def carregar_paleta():
    global cores_hex
    caminho = filedialog.askopenfilename(
        title="Selecione arquivo .hex",
        filetypes=[("Paleta .hex", "*.hex"), ("Todos os arquivos", "*.*")]
    )
    if not caminho:
        return
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            linhas_raw = [line for line in f.readlines() if line.strip()]
        linhas = [sanitize_line(l) for l in linhas_raw]
        if len(linhas) != 16:
            raise ValueError(f"O arquivo precisa conter EXATAMENTE 16 linhas (encontradas {len(linhas)}).")
        for l in linhas:
            if len(l) != 6 or any(c not in "0123456789abcdef" for c in l):
                raise ValueError(f"Linha com formato inválido: '{l}' (deve ser RRGGBB).")
        cores_hex = linhas
        lista.delete(0, tk.END)
        for i, c in enumerate(cores_hex):
            lista.insert(tk.END, f"{i:02d}  #{c.upper()}")
        lbl_status.config(text=f"Paleta carregada: {os.path.basename(caminho)}")
    except Exception as e:
        messagebox.showerror("Erro ao carregar", str(e))
        cores_hex = None
        lista.delete(0, tk.END)
        lbl_status.config(text="Nenhuma paleta carregada")

# --------------------------------------------------------
# Gerar arquivos .h e .c
# --------------------------------------------------------
def gerar_saida():
    if not cores_hex:
        messagebox.showerror("Erro", "Nenhuma paleta carregada.")
        return

    nome_array = entrada_array.get().strip()
    nome_arquivo = entrada_arquivo.get().strip()

    if not nome_array.isidentifier():
        messagebox.showerror("Erro", "Nome do array inválido. Deve ser um identificador C.")
        return

    if not nome_arquivo:
        messagebox.showerror("Erro", "Digite um nome válido para o arquivo.")
        return

    pasta = filedialog.askdirectory(title="Selecione a pasta para salvar")
    if not pasta:
        return

    caminho_h = os.path.join(pasta, nome_arquivo + ".h")
    caminho_c = os.path.join(pasta, nome_arquivo + ".c")

    # ------- Conteúdo do .h -------
    guard = (nome_arquivo + "_H").upper()
    linhas_h = [
        f"#ifndef {guard}",
        f"#define {guard}",
        "",
        "#include <genesis.h>",
        "",
        f"extern const u16 {nome_array}[16];",
        "",
        f"#endif // {guard}"
    ]

    # ------- Conteúdo do .c -------
    linhas_c = [
        f'#include "{nome_arquivo}.h"',
        "",
        f"const u16 {nome_array}[16] = {{"
    ]
    for i, cor in enumerate(cores_hex):
        conv = rgb_to_rgba4444_perfeito(cor)
        linhas_c.append(f"    {conv}, // {i:02}: #{cor.upper()}")
    linhas_c.append("};")
    linhas_c.append("")

    try:
        with open(caminho_h, "w", encoding="utf-8") as fh:
            fh.write("\n".join(linhas_h))
        with open(caminho_c, "w", encoding="utf-8") as fc:
            fc.write("\n".join(linhas_c))

        messagebox.showinfo(
            "Sucesso",
            f"Arquivos gerados:\n{caminho_h}\n{caminho_c}"
        )
    except Exception as e:
        messagebox.showerror("Erro ao salvar", str(e))



# --------------------------------------------------------
# Interface gráfica
# --------------------------------------------------------
root = tk.Tk()
root.title("Gerador de paleta SGDK RGBA4444 — ABGR")
root.geometry("540x560")
root.resizable(False, False)

tk.Label(root, text="Gerador de paleta RGBA4444 (A B G R) para SGDK", font=("Arial", 11, "bold")).pack(pady=(10,0))

frame_top = tk.Frame(root)
frame_top.pack(pady=8)

btn_carregar = tk.Button(frame_top, text="📂 Carregar .hex (16 cores RRGGBB)", width=45, command=carregar_paleta)
btn_carregar.grid(row=0, column=0, padx=6, pady=4)

lbl_status = tk.Label(frame_top, text="Nenhuma paleta carregada", fg="gray")
lbl_status.grid(row=1, column=0, padx=6, sticky="w")

lista = tk.Listbox(root, width=50, height=14, font=("Consolas", 10))
lista.pack(pady=8)

# Nome do array
frame_array = tk.Frame(root)
frame_array.pack(pady=4)
tk.Label(frame_array, text="Nome do array (C):").grid(row=0, column=0, sticky="w")
entrada_array = tk.Entry(frame_array, width=30)
entrada_array.grid(row=0, column=1, padx=8)
entrada_array.insert(0, "PAL_MINHA_PALETA")

# Nome do arquivo
frame_file = tk.Frame(root)
frame_file.pack(pady=4)
tk.Label(frame_file, text="Nome do arquivo de saída (sem extensão):").grid(row=0, column=0, sticky="w")
entrada_arquivo = tk.Entry(frame_file, width=30)
entrada_arquivo.grid(row=0, column=1, padx=8)
entrada_arquivo.insert(0, "minha_paleta")

frame_gerar = tk.Frame(root)
frame_gerar.pack(pady=16)
btn_gerar = tk.Button(frame_gerar, text="💾 Gerar .h + .c", width=40, command=gerar_saida)
btn_gerar.grid(row=0, column=0)

tk.Label(root, text="Entrada aceita: RRGGBB / #RRGGBB — 16 linhas exatas", font=("Arial", 9)).pack(pady=(6,10))

root.mainloop()