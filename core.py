"""Lógica do APEX SSD Cleaner (sem interface)."""
import heapq
import os
import shutil
import stat
import time
from pathlib import Path

REPARSE = 0x400  # atalhos/junções do Windows


def formatar(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"


def pastas_temporarias():
    pastas = []
    for var, sub in (("LOCALAPPDATA", "Temp"), ("SystemRoot", "Temp")):
        base = os.environ.get(var)
        if base and (Path(base) / sub).is_dir():
            pastas.append(Path(base) / sub)
    return pastas


def disco(caminho=None):
    caminho = caminho or os.environ.get("SystemDrive", "") + os.sep
    return shutil.disk_usage(caminho)


def arquivos(raiz):
    """Percorre a pasta sem seguir links nem junções. Gera (caminho, stat)."""
    pilha = [str(raiz)]
    while pilha:
        try:
            with os.scandir(pilha.pop()) as itens:
                for item in itens:
                    try:
                        info = item.stat(follow_symlinks=False)
                        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & REPARSE:
                            continue
                        if stat.S_ISDIR(info.st_mode):
                            pilha.append(item.path)
                        elif stat.S_ISREG(info.st_mode):
                            yield item.path, info
                    except OSError:
                        continue
        except OSError:
            continue  # sem permissão


def analisar_temporarios(pastas, horas=24):
    """Lista arquivos não modificados há mais de `horas`."""
    limite = time.time() - horas * 3600
    return [(c, i.st_size) for p in pastas for c, i in arquivos(p) if i.st_mtime < limite]


def limpar(lista):
    """Apaga os arquivos listados. Arquivos em uso são ignorados."""
    liberado = apagados = falhas = 0
    for caminho, tamanho in lista:
        try:
            os.remove(caminho)
            liberado += tamanho
            apagados += 1
        except OSError:
            falhas += 1
    return liberado, apagados, falhas


def maiores_arquivos(raiz, n=30):
    return heapq.nlargest(n, ((i.st_size, c) for c, i in arquivos(raiz)))
