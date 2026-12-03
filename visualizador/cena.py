"""Renderização OpenGL de uma cena com um ou mais modelos OBJ."""
import numpy as np
from OpenGL import GL
from OpenGL.GL.shaders import compileProgram, compileShader

from .modelos import Modelo, carregarObj

codigoSombreadorVertices = """
#version 330 core
layout (location = 0) in vec3 posicao;
layout (location = 1) in vec3 normal;
layout (location = 2) in vec3 cor;
uniform mat4 matrizModelo;
uniform mat4 matrizVisao;
uniform mat4 matrizProjecao;
out vec3 normalMundo;
out vec3 corMaterial;
out vec3 posicaoMundo;

void main() {
    vec4 mundo = matrizModelo * vec4(posicao, 1.0);
    posicaoMundo = mundo.xyz;
    normalMundo = transpose(inverse(mat3(matrizModelo))) * normal;
    corMaterial = cor;
    gl_Position = matrizProjecao * matrizVisao * mundo;
}
"""

codigoSombreadorFragmentos = """
#version 330 core
in vec3 normalMundo;
in vec3 corMaterial;
in vec3 posicaoMundo;
uniform vec3 posicaoLanterna;
uniform vec3 frenteLanterna;
uniform float alcanceLanterna;
uniform bool lanternaLigada;
out vec4 pixel;

void main() {
    vec3 normal = normalize(normalMundo);
    vec3 luz = normalize(vec3(-0.55, 0.95, 0.70));
    float difusa = max(dot(normal, luz), 0.0);
    vec3 ambiente = vec3(0.29, 0.32, 0.37);
    vec3 iluminacao = ambiente + 0.71 * difusa;
    if (lanternaLigada) {
        vec3 ateLanterna = (posicaoLanterna - posicaoMundo) / alcanceLanterna;
        float distancia = length(ateLanterna);
        vec3 direcao = ateLanterna / max(distancia, 0.0001);
        float cone = smoothstep(0.89, 0.97, dot(-direcao, frenteLanterna));
        float incidencia = max(dot(normal, direcao), 0.0);
        float atenuacao = 1.0 / (1.0 + distancia * distancia);
        iluminacao += vec3(1.0, 0.94, 0.82) * (0.9 * cone * incidencia * atenuacao);
    }
    pixel = vec4(corMaterial * iluminacao, 1.0);
}
"""


class Cena:
    def __init__(self, caminhos, animacao=None):
        malhas = {nome: carregarObj(caminho) for nome, caminho in caminhos.items()}
        self.limiteInferior = np.min([vertices[:, :3].min(axis=0) for vertices in malhas.values()], axis=0)
        self.limiteSuperior = np.max([vertices[:, :3].max(axis=0) for vertices in malhas.values()], axis=0)
        self.animacao = animacao
        matrizIdentidade = np.eye(4, dtype=np.float32)
        self.posesEstaticas = [(nome, matrizIdentidade) for nome in malhas]

        sombreadorVertices = compileShader(codigoSombreadorVertices, GL.GL_VERTEX_SHADER)
        sombreadorFragmentos = compileShader(codigoSombreadorFragmentos, GL.GL_FRAGMENT_SHADER)
        self.programa = compileProgram(sombreadorVertices, sombreadorFragmentos)
        self.uniformes = {
            nome: GL.glGetUniformLocation(self.programa, nome)
            for nome in ("matrizModelo", "matrizVisao", "matrizProjecao",
                         "posicaoLanterna", "frenteLanterna", "alcanceLanterna", "lanternaLigada")
        }
        self.modelos = {nome: Modelo(vertices) for nome, vertices in malhas.items()}
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glClearColor(.075, .128, .155, 1)

    def enviarMatriz(self, nome, matriz):    # NumPy armazena em linhas e o OpenGL interpreta a sequência em colunas.
        GL.glUniformMatrix4fv(self.uniformes[nome], 1, GL.GL_FALSE,
                              np.ascontiguousarray(matriz.T))

    def desenhar(self, camera, tempo, largura, altura, lanternaLigada=False):
        aspecto = largura / altura
        GL.glViewport(0, 0, largura, altura)
        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
        GL.glUseProgram(self.programa)
        self.enviarMatriz("matrizVisao", camera.matrizVisao(aspecto))
        self.enviarMatriz("matrizProjecao", camera.matrizProjecao(aspecto))
        GL.glUniform1i(self.uniformes["lanternaLigada"], lanternaLigada)
        if lanternaLigada:
            olho, tras = camera.pose(aspecto)
            GL.glUniform3f(self.uniformes["posicaoLanterna"], *olho)
            GL.glUniform3f(self.uniformes["frenteLanterna"], *(-tras))
            GL.glUniform1f(self.uniformes["alcanceLanterna"], 2.5 * camera.raio)

        poses = self.posesEstaticas if self.animacao is None else self.animacao(tempo)
        for nome, matrizModelo in poses:
            self.enviarMatriz("matrizModelo", matrizModelo)
            self.modelos[nome].desenhar()

    def liberar(self):
        for modelo in self.modelos.values():
            modelo.liberar()
        GL.glDeleteProgram(self.programa)
