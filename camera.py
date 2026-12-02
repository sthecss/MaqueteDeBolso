"""Câmera orbital e matrizes de visualização e projeção."""
from math import atan, cos, radians, sin, tan

import numpy as np


def normalizar(vetor):
    return vetor / np.linalg.norm(vetor)


class Camera:
    campoDeVisao = 39.0
    orbitaInicial = (0.24, 0.52, 1.0)

    def __init__(self, minimo, maximo):
        minimo = np.asarray(minimo, dtype=np.float64)
        maximo = np.asarray(maximo, dtype=np.float64)
        self.alvo = (minimo + maximo) / 2
        self.raio = max(float(np.linalg.norm(maximo - minimo)) / 2, 1e-8)
        self.reiniciar()

    def reiniciar(self):
        self.orbita = np.array(self.orbitaInicial)
        self.destino = self.orbita.copy()

    def orbitar(self, horizontal, vertical):
        self.destino[0] += horizontal
        self.destino[1] = np.clip(self.destino[1] + vertical, .12, 1.35)

    def aproximar(self, passos):
        self.destino[2] = np.clip(self.destino[2] * .88 ** passos, .18, 4)

    def atualizar(self, intervalo):
        suavizacao = 1 - np.exp(-16 * intervalo)
        self.orbita += (self.destino - self.orbita) * suavizacao

    def distancia(self, aspecto):
        meiaAberturaVertical = radians(self.campoDeVisao) / 2
        meiaAberturaHorizontal = atan(tan(meiaAberturaVertical) * aspecto)
        # Enquadra a esfera da cena mesmo com a janela estreita.
        abertura = min(meiaAberturaHorizontal, meiaAberturaVertical)
        return 1.1 * self.raio * self.orbita[2] / sin(abertura)

    def matrizVisao(self, aspecto):
        azimute, elevacao, _ = self.orbita
        tras = np.array((
            sin(azimute) * cos(elevacao), sin(elevacao), cos(azimute) * cos(elevacao)
        ))
        olho = self.alvo + self.distancia(aspecto) * tras
        direita = normalizar(np.cross((0, 1, 0), tras))
        cima = np.cross(tras, direita)

        matriz = np.eye(4, dtype=np.float32)
        matriz[:3, :3] = (direita, cima, tras)
        matriz[:3, 3] = -matriz[:3, :3] @ olho
        return matriz

    def matrizProjecao(self, aspecto):
        fator = 1 / tan(radians(self.campoDeVisao) / 2)
        distancia = self.distancia(aspecto)
        planoProximo = max(self.raio * .002, distancia - 1.1 * self.raio)
        planoDistante = distancia + 1.1 * self.raio
        intervalo = planoProximo - planoDistante
        return np.array([
            [fator / aspecto, 0, 0, 0],
            [0, fator, 0, 0],
            [0, 0, (planoDistante + planoProximo) / intervalo,
             2 * planoDistante * planoProximo / intervalo],
            [0, 0, -1, 0],
        ], dtype=np.float32)
