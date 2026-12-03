"""Tela de comandos desenhada na janela OpenGL."""

import pygame
from OpenGL import GL
from OpenGL.GL.shaders import compileProgram, compileShader


fundo = 28
fundoNormalizado = fundo / 255

codigoVertices = """
#version 330 core
uniform vec2 escala;
out vec2 uv;

void main() {
    uv = vec2(gl_VertexID & 1, gl_VertexID >> 1);
    gl_Position = vec4((uv * 2.0 - 1.0) * escala, 0.0, 1.0);
}
"""

codigoFragmentos = """
#version 330 core
in vec2 uv;
uniform sampler2D painel;
out vec4 pixel;

void main() {
    pixel = texture(painel, uv);
}
"""


class Ajuda:
    def __init__(self, temAnimacao):
        pygame.font.init()
        titulo = pygame.font.Font(None, 32)
        texto = pygame.font.Font(None, 25)
        orbita = [
            "Órbita",
            "WASD, setas ou arrastar com botão esquerdo — girar",
            "Roda do mouse — aproximar ou afastar",
        ]
        if temAnimacao:
            orbita.append("Espaço — pausar ou retomar a animação")
        linhas = [
            "F — alternar entre órbita e voo livre",
            "L — ligar ou desligar a lanterna",
            "R — voltar ao enquadramento inicial",
            "",
            *orbita,
            "",
            "Voo livre",
            "WASD ou setas — deslocar-se",
            "Mouse — olhar em volta",
            "Espaço / Ctrl — subir / descer",
            "Shift — acelerar",
            "",
            "H ou Esc — voltar à cena",
        ]

        margem = 12
        alturaLinha = texto.get_linesize() + 3
        corTexto = (232, 232, 232)
        larguraTexto = max(texto.size(linha)[0] for linha in linhas)
        self.largura = max(titulo.size("Comandos")[0], larguraTexto) + 2 * margem
        self.altura = 2 * margem + titulo.get_linesize() + 8 + alturaLinha * len(linhas)
        superficie = pygame.Surface((self.largura, self.altura))
        superficie.fill((fundo, fundo, fundo))
        superficie.blit(titulo.render("Comandos", True, corTexto), (margem, margem))
        y = margem + titulo.get_linesize() + 8
        for linha in linhas:
            if linha:
                superficie.blit(texto.render(linha, True, corTexto), (margem, y))
            y += alturaLinha

        vertice = compileShader(codigoVertices, GL.GL_VERTEX_SHADER)
        fragmento = compileShader(codigoFragmentos, GL.GL_FRAGMENT_SHADER)
        self.programa = compileProgram(vertice, fragmento)
        self.escala = GL.glGetUniformLocation(self.programa, "escala")
        self.arranjo = GL.glGenVertexArrays(1)
        self.textura = GL.glGenTextures(1)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.textura)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_S, GL.GL_CLAMP_TO_EDGE)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_T, GL.GL_CLAMP_TO_EDGE)
        GL.glTexImage2D(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA8, self.largura, self.altura,
                        0, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE,
                        pygame.image.tobytes(superficie, "RGBA", True))

    def desenhar(self, largura, altura):
        ajuste = min(1, .92 * largura / self.largura, .92 * altura / self.altura)
        GL.glViewport(0, 0, largura, altura)
        GL.glClearColor(fundoNormalizado, fundoNormalizado, fundoNormalizado, 1)
        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
        GL.glUseProgram(self.programa)
        GL.glUniform2f(self.escala, ajuste * self.largura / largura, ajuste * self.altura / altura)
        GL.glActiveTexture(GL.GL_TEXTURE0)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.textura)
        GL.glBindVertexArray(self.arranjo)
        GL.glDrawArrays(GL.GL_TRIANGLE_STRIP, 0, 4)

    def liberar(self):
        GL.glDeleteTextures(1, [self.textura])
        GL.glDeleteVertexArrays(1, [self.arranjo])
        GL.glDeleteProgram(self.programa)
