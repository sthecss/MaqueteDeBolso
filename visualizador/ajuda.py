"""Tela de comandos desenhada na janela OpenGL."""

import pygame
from OpenGL import GL
from OpenGL.GL.shaders import compileProgram, compileShader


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
        titulo = pygame.font.Font(None, 53)
        secao = pygame.font.Font(None, 31)
        texto = pygame.font.Font(None, 27)
        grupos = [
            ("Geral", [
                ("F", "Alternar entre órbita e voo livre"),
                ("L", "Ligar ou desligar a lanterna"),
                ("R", "Voltar à órbita e ao enquadramento inicial"),
            ]),
            ("Órbita", [
                ("WASD / setas / arraste", "Girar ao redor da cena"),
                ("Roda do mouse", "Aproximar ou afastar"),
            ]),
            ("Voo livre", [
                ("WASD / setas", "Deslocar-se"),
                ("Mouse", "Olhar em volta"),
                ("Espaço / Ctrl", "Subir / descer"),
                ("Shift", "Acelerar"),
            ]),
        ]
        if temAnimacao:
            grupos[1][1].append(("Espaço", "Pausar ou retomar a animação"))

        self.largura = 640
        self.altura = 578 if temAnimacao else 548
        superficie = pygame.Surface((self.largura, self.altura))
        superficie.fill("#172a34")
        superficie.blit(titulo.render("Comandos", True, "#f2f8f6"), (34, 26))
        y = 88
        for nome, atalhos in grupos:
            superficie.blit(secao.render(nome, True, "#8cdfcc"), (36, y))
            y += 33
            for teclas, acao in atalhos:
                superficie.blit(texto.render(teclas, True, "#f2f8f6"), (36, y))
                superficie.blit(texto.render(acao, True, "#cfdee5"), (266, y))
                y += 30
            y += 14
        pygame.draw.line(superficie, "#39515e", (36, y), (604, y))
        superficie.blit(texto.render("H ou Esc para voltar à cena", True, "#cfdee5"), (36, y + 17))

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
        GL.glClearBufferfv(GL.GL_COLOR, 0, (.045, .083, .10, 1))
        GL.glClear(GL.GL_DEPTH_BUFFER_BIT)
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
