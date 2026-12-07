# Projeto Três · Visualizador 3D

Abra cenas do Blender em uma janela OpenGL. A câmera enquadra as malhas pela extensão do conjunto, inclusive se a cena estiver longe da origem. O aplicativo preserva as posições relativas, a escala e as cores difusas dos materiais.

<br><br>

## Autores

| Nome | Matrícula | Fotinha | GitHub |
| :--- | :---: | :---: | :---: |
| Sthephanny Caroline da Silva Santos | 12211BCC044 | [![Sthephanny](https://github.com/sthecss.png?size=80)](https://github.com/sthecss) | [@sthecss](https://github.com/sthecss)
| Victor Bertolini de Sousa | 12211BCC050 | [![Victor](https://github.com/VictorBertolini.png?size=80)](https://github.com/VictorBertolini) |  [@VictorBertolini](https://github.com/VictorBertolini)|

<br><br>

## Instalar e rodar

Você precisa de **Git**, **Python 3** (recomendado: 3.12) e suporte a **OpenGL 3.3 Core** no driver de vídeo. Os modelos de exemplo já vêm no repositório. O Blender é necessário para editar ou exportar modelos.

<br>

### Linux

No terminal, execute:

```bash
git clone https://github.com/sthecss/MaqueteDeBolso.git
cd MaqueteDeBolso
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python cardapio.py
```

<br>

### Windows

Abra o **PowerShell** e execute:

```powershell
git clone https://github.com/sthecss/MaqueteDeBolso.git
cd MaqueteDeBolso
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe cardapio.py
```

Se `py` não estiver disponível, mas `python --version` mostrar Python 3, use `python -m venv .venv` para criar o ambiente.

<br><br> 

Nos dois sistemas, escolha a pasta pelo número no terminal. Por exemplo, escolha `quarto` para abrir a maquete. Ao fechar o visualizador, o cardápio volta. Nas próximas vezes, entre na pasta do projeto e repita apenas o comando que executa `cardapio.py`.

<br><br> 

## Adicionar uma cena do Blender

1. Modele e posicione os objetos no Blender. Para um quarto, deixe a face voltada para a câmera aberta, como numa maquete, para enxergar os móveis de fora.
2. Use **Arquivo → Exportar → Wavefront (.obj)**. Ative **Faces trianguladas**, **Normais** e **Materiais**. Escolha **-Z** para o eixo frontal e **Y** para cima. Exporte a cena inteira ou selecione só as malhas que quiser mostrar.
3. Coloque o `.obj` e o `.mtl` juntos em uma subpasta de `assets` e abra o cardápio. Se a pasta tiver vários OBJ, você pode abrir um deles ou todos na mesma cena.

<br><br> 

## Controles

| Controle | Ação |
| --- | --- |
| H | Abrir ou fechar a tela de comandos |
| F | Alternar entre órbita e voo livre |
| L | Ligar ou desligar a lanterna da câmera |
| WASD, setas ou arrastar com o botão esquerdo | Girar em torno da cena no modo órbita |
| Roda do mouse | Aproximar ou afastar no modo órbita |
| WASD ou setas | Deslocar-se no voo livre |
| Mouse | Olhar em volta no voo livre |
| Espaço / Ctrl | Subir / descer no voo livre |
| Shift | Acelerar no voo livre |
| R | Voltar à órbita e ao enquadramento inicial |
| Esc | Fechar a tela de comandos ou sair quando a cena estiver visível |

<br><br> 

## Código

| Arquivo | Responsabilidade |
| --- | --- |
| `cardapio.py` | Lista as subpastas com modelos OBJ e abre a seleção no visualizador |
| `main.py` | Entrada, janela e controles |
| `visualizador/ajuda.py` | Tela de comandos |
| `visualizador/cena.py` | Renderização, matrizes de modelo, visão e projeção (MVP), sombreadores e teste de profundidade |
| `visualizador/camera.py` | Órbita suave, voo livre e enquadramento com base nos limites da cena |
| `visualizador/modelos.py` | Leitura de OBJ e MTL e envio das malhas à GPU |
| [doc/_resumoTeorico.md](doc/_resumoTeorico.md) | Anotações sobre o pipeline gráfico, a câmera e a iluminação |

O programa abre a cena com os objetos nas posições exportadas. A lanterna acompanha a direção da câmera nos dois modos e soma uma luz difusa com atenuação pela distância à iluminação da cena. O voo livre permite atravessar paredes e móveis.

Para animar objetos por código, a classe `Cena` aceita uma função que recebe o tempo em segundos e retorna pares `(nomeDoObjeto, matrizModelo)`. A função `executar` aceita essa mesma função e habilita a tecla Espaço para pausar a animação no modo órbita.
