# Projeto Três · Visualizador 3D

Abra cenas do Blender em uma janela OpenGL. A câmera enquadra as malhas pela extensão do conjunto, inclusive se a cena estiver longe da origem. O aplicativo preserva as posições relativas, a escala e as cores difusas dos materiais.

<br><br>

## Rodar no Linux

No terminal, na pasta do projeto:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Se o ambiente virtual já existe e tem as dependências instaladas, vá direto para a execução.

<br><br> 

## Abrir uma cena

1. Modele e posicione os objetos no Blender. Para um quarto, deixe a face voltada para a câmera aberta, como numa maquete, para enxergar os móveis de fora.
2. Use **Arquivo → Exportar → Wavefront (.obj)**. Ative **Faces trianguladas**, **Normais** e **Materiais**. Escolha **-Z** para o eixo frontal e **Y** para cima. Exporte a cena inteira ou selecione só as malhas que quiser mostrar.
3. Mantenha o arquivo `.mtl` gerado ao lado do `.obj` e rode um destes comandos:

```bash
.venv/bin/python main.py assets/testeBola/bola.obj
```

<br><br> 

## Controles

| Controle | Ação |
| --- | --- |
| WASD, setas ou arrastar com o botão esquerdo | Orbitar em torno da cena |
| Roda do mouse | Aproximar ou afastar |
| R | Voltar ao enquadramento inicial |
| Esc | Sair |

<br><br> 

## Código

| Arquivo | Responsabilidade |
| --- | --- |
| `main.py` | Entrada, janela e controles |
| `cena.py` | Renderização, matrizes de modelo, visão e projeção (MVP), sombreadores e teste de profundidade |
| `camera.py` | Órbita suave e enquadramento com base nos limites da cena |
| `modelos.py` | Leitura de OBJ e MTL e envio das malhas à GPU |

O programa abre a cena com os objetos nas posições exportadas. Para animar objetos por código, a classe `Cena` aceita uma função que recebe o tempo em segundos e retorna pares `(nomeDoObjeto, matrizModelo)`. A função `executar` aceita essa mesma função e habilita a tecla Espaço para pausar a animação.
