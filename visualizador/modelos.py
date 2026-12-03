"""Carregamento de malhas OBJ trianguladas e envio dos vértices à GPU."""
from ctypes import c_void_p

import numpy as np
from OpenGL import GL


def carregarCores(caminho):
    cores = {}
    nome = None
    with caminho.open(encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            partes = linha.partition("#")[0].split()
            if partes[:1] == ["newmtl"]:
                nome = " ".join(partes[1:])
            elif partes[:1] == ["Kd"] and nome:
                cores[nome] = vetorObj(partes[1:])
    return cores


def indiceObj(valor, quantidade):
    indice = int(valor)
    if indice == 0 or indice > quantidade or indice < -quantidade:
        raise ValueError(f"índice OBJ fora dos limites: {indice}")
    return indice - 1 if indice > 0 else indice


def vetorObj(valores):
    if len(valores) < 3:
        raise ValueError("eram esperados três componentes.")
    return tuple(map(float, valores[:3]))


def verticesFace(valores, posicoes, normais, cor):
    if len(valores) != 3:
        raise ValueError("exporte o OBJ com faces trianguladas.")
    pontos, direcoes = [], []
    for referencia in valores:
        indices = referencia.split("/")
        pontos.append(posicoes[indiceObj(indices[0], len(posicoes))])
        indiceNormal = indices[2] if len(indices) == 3 else ""
        direcoes.append(normais[indiceObj(indiceNormal, len(normais))] if indiceNormal else None)

    normalFace = None
    if any(normal is None for normal in direcoes):
        a, b, c = np.asarray(pontos)
        normal = np.cross(b - a, c - a)
        comprimento = np.linalg.norm(normal)
        normalFace = normal / comprimento if comprimento else (0, 1, 0)
    return [(*ponto, *(normalFace if normal is None else normal), *cor)
            for ponto, normal in zip(pontos, direcoes)]


def carregarObj(caminho):
    posicoes, normais, vertices = [], [], []
    materiais = {}
    cor = (.8, .8, .8)

    with caminho.open(encoding="utf-8-sig") as arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            partes = linha.partition("#")[0].split()
            if not partes:
                continue
            comando, *valores = partes
            try:
                if comando == "mtllib":
                    materiais.update(carregarCores(caminho.parent / " ".join(valores)))
                elif comando == "usemtl":
                    cor = materiais.get(" ".join(valores), (.8, .8, .8))
                elif comando == "v":
                    posicoes.append(vetorObj(valores))
                elif comando == "vn":
                    normais.append(vetorObj(valores))
                elif comando == "f":
                    vertices.extend(verticesFace(valores, posicoes, normais, cor))
            except (OSError, ValueError) as erro:
                raise ValueError(f"{caminho.name}, linha {numero}: {erro}") from erro

    if not vertices:
        raise ValueError(f"{caminho.name}: nenhuma face encontrada.")
    malha = np.array(vertices, dtype=np.float32)
    if not np.isfinite(malha).all():
        raise ValueError(f"{caminho.name}: a malha tem valores inválidos.")
    return malha


class Modelo:
    def __init__(self, vertices):
        self.quantidadeVertices = len(vertices)
        self.arranjoVertices = GL.glGenVertexArrays(1)
        self.bufferVertices = GL.glGenBuffers(1)
        GL.glBindVertexArray(self.arranjoVertices)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, self.bufferVertices)
        GL.glBufferData(GL.GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL.GL_STATIC_DRAW)
        bytesPorComponente = vertices.itemsize
        # Três componentes para cada atributo: posição, normal e cor.
        bytesPorVertice = 9 * bytesPorComponente
        for local in range(3):
            GL.glEnableVertexAttribArray(local)
            GL.glVertexAttribPointer(local, 3, GL.GL_FLOAT, GL.GL_FALSE,
                                     bytesPorVertice, c_void_p(local * 3 * bytesPorComponente))
        GL.glBindVertexArray(0)

    def desenhar(self):
        GL.glBindVertexArray(self.arranjoVertices)
        GL.glDrawArrays(GL.GL_TRIANGLES, 0, self.quantidadeVertices)

    def liberar(self):
        GL.glDeleteBuffers(1, [self.bufferVertices])
        GL.glDeleteVertexArrays(1, [self.arranjoVertices])
