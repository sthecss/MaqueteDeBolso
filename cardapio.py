"""Escolha um modelo OBJ nas subpastas de assets."""

import subprocess
import sys
from pathlib import Path


pastaProjeto = Path(__file__).resolve().parent
pastaAssets = pastaProjeto / "assets"


def listarPastas():
    pastas = {}
    for pasta in sorted(pastaAssets.iterdir()):
        if pasta.is_dir():
            modelos = sorted(arquivo for arquivo in pasta.iterdir()
                             if arquivo.is_file() and arquivo.suffix.lower() == ".obj")
            if modelos:
                pastas[pasta.name] = modelos
    return pastas


def escolher(titulo, opcoes, voltar):
    print(f"\n{titulo}")
    for numero, opcao in enumerate(opcoes, start=1):
        print(f"{numero}. {opcao}")
    print(f"0. {voltar}")

    while True:
        try:
            numero = int(input("Digite o número: "))
        except ValueError:
            numero = -1
        if 0 <= numero <= len(opcoes):
            return numero
        print("Escolha um dos números da lista.")


def principal():
    while True:
        pastas = listarPastas() if pastaAssets.is_dir() else {}
        if not pastas:
            print("Nenhum modelo OBJ nas subpastas de assets.")
            return

        nomesPastas = list(pastas)
        numero = escolher("Escolha uma pasta", nomesPastas, "Sair")
        if numero == 0:
            return

        nomePasta = nomesPastas[numero - 1]
        modelos = pastas[nomePasta]
        if len(modelos) > 1:
            opcoes = [modelo.name for modelo in modelos] + ["Abrir todos na mesma cena"]
            numero = escolher(f"Escolha um modelo em {nomePasta}", opcoes, "Voltar")
            if numero == 0:
                continue
            if numero <= len(modelos):
                modelos = [modelos[numero - 1]]

        subprocess.run([sys.executable, str(pastaProjeto / "main.py"),
                        *(str(modelo) for modelo in modelos)], check=False)


if __name__ == "__main__":
    try:
        principal()
    except (EOFError, KeyboardInterrupt):
        print()
