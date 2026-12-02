"""Trabalho 3 - Visualizador de cenas 3D em OpenGL e Pygame."""

from argparse import ArgumentParser
from pathlib import Path

import pygame

from camera import Camera
from cena import Cena

pastaModelos = Path(__file__).resolve().parent / "assets"
tituloProjeto = "Projeto Três - Maquete de Bolso"


def abrirJanela(tamanho):
    pygame.display.init()
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
    pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
    modo = pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE
    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)
    try:
        pygame.display.set_mode(tamanho, modo, vsync=1)
    except pygame.error:
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 0)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 0)
        pygame.display.set_mode(tamanho, modo, vsync=1)


def executar(caminhos, descricao, animacao=None):
    abrirJanela((1100, 700))
    titulo = f"{tituloProjeto} · {descricao} | WASD / setas / arraste · roda do mouse · R"
    if animacao is not None:
        titulo += " · espaço pausa"
    pygame.display.set_caption(titulo)
    cena = None
    try:
        cena = Cena(caminhos, animacao)
        camera = Camera(cena.limiteInferior, cena.limiteSuperior)
        relogio = pygame.time.Clock()
        tempo = 0.0
        pausado = False

        while True:
            intervalo = min(relogio.tick(90) / 1000, .05)
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        return
                    if evento.key == pygame.K_r:
                        camera.reiniciar()
                        tempo = 0.0
                        pausado = False
                    elif evento.key == pygame.K_SPACE and animacao is not None:
                        pausado = not pausado
                elif evento.type == pygame.MOUSEWHEEL:
                    camera.aproximar(evento.y)
                elif evento.type == pygame.MOUSEMOTION and evento.buttons[0]:
                    camera.orbitar(-evento.rel[0] * .009, evento.rel[1] * .009)

            teclas = pygame.key.get_pressed()
            esquerda = teclas[pygame.K_a] or teclas[pygame.K_LEFT]
            direita = teclas[pygame.K_d] or teclas[pygame.K_RIGHT]
            cima = teclas[pygame.K_w] or teclas[pygame.K_UP]
            baixo = teclas[pygame.K_s] or teclas[pygame.K_DOWN]
            giroHorizontal = (direita - esquerda) * 1.8 * intervalo
            giroVertical = (cima - baixo) * intervalo
            camera.orbitar(giroHorizontal, giroVertical)
            camera.atualizar(intervalo)
            if animacao is not None and not pausado:
                tempo += intervalo

            largura, altura = pygame.display.get_window_size()
            if largura > 0 and altura > 0:
                cena.desenhar(camera, tempo, largura, altura)
                pygame.display.flip()
    finally:
        if cena is not None:
            cena.liberar()
        pygame.quit()


def principal():
    interpretador = ArgumentParser(description="Visualize uma cena exportada do Blender em OBJ.")
    interpretador.add_argument("modelos", nargs="*", type=Path, metavar="OBJ",
                               help="um ou mais OBJ exportados no mesmo sistema de coordenadas")
    arquivos = interpretador.parse_args().modelos

    if not arquivos:
        padrao = pastaModelos / "cena.obj"
        arquivos = [padrao] if padrao.is_file() else sorted(pastaModelos.glob("*.obj"))
        if len(arquivos) != 1:
            interpretador.error("informe o caminho do seu OBJ, como: python main.py assets/quarto.obj")

    for arquivo in arquivos:
        if arquivo.suffix.lower() != ".obj" or not arquivo.is_file():
            interpretador.error(f"arquivo OBJ inválido ou inexistente: {arquivo}")

    caminhos = {str(indice): arquivo for indice, arquivo in enumerate(arquivos)}
    descricao = arquivos[0].stem if len(arquivos) == 1 else f"Cena com {len(arquivos)} arquivos"
    try:
        executar(caminhos, descricao)
    except (OSError, ValueError, pygame.error) as erro:
        interpretador.exit(1, f"Erro ao abrir a cena: {erro}\n")


if __name__ == "__main__":
    principal()
