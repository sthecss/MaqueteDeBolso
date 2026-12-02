# Trabalho 3 · Minhas anotações de computação gráfica

O visualizador pega uma malha exportada do Blender e a desenha em OpenGL. Para estudar, uso a bola como referência. Quando arrasto o mouse, a bola parece girar na tela, mas quem dá a volta é a câmera. A posição da malha e a geometria no arquivo continuam as mesmas.

```bash
.venv/bin/python main.py assets/bola.obj
```
<br>
<br>

## Mapa dos arquivos

| Arquivo | O que guardar na cabeça |
| --- | --- |
| [main.py](main.py) | Abre a janela, lê os arquivos escolhidos e coordena os controles e o laço de quadros. |
| [modelos.py](modelos.py) | Lê OBJ/MTL, monta os vértices e envia a malha à GPU. |
| [camera.py](camera.py) | Calcula onde a câmera está, para onde olha e como enquadra a cena. |
| [cena.py](cena.py) | Liga câmera e modelos ao OpenGL. Prepara os sombreadores e desenha cada quadro. |
| [assets/bola.blend](assets/testeBola/bola.blend) | Cena editável que abro no Blender para mudar a malha ou o material e exportar novamente. |
| [assets/bola.obj](assets/testeBola/bola.obj) | Geometria exportada. Guarda posições, normais e os índices que formam as faces. |
| [assets/bola.mtl](assets/testeBola/bola.mtl) | Material associado ao OBJ. Para a bola, `newmtl Azul` nomeia o material e `Kd 0.14 0.52 0.92` dá a cor difusa RGB. |
| [requirements.txt](requirements.txt) | Lista as dependências. NumPy cuida das matrizes e dos vetores, Pygame cuida da janela e dos controles, PyOpenGL expõe as chamadas do OpenGL ao Python. |
| [README.md](README.md) | Instruções de instalação, exportação do Blender, execução e controles. |

<br>
<br>

## `main.py` · Da linha de comando ao próximo quadro

| Função | O que faz e como | Para onde vai |
| --- | --- | --- |
| `principal()` | Lê zero ou mais caminhos de OBJ. Sem argumentos, tenta `assets/cena.obj` e, se esse nome não existir, usa o único OBJ da pasta quando há exatamente um. Valida a extensão e a existência de cada arquivo. Cria um dicionário com chaves como `"0"` e `"1"`. | Passa o dicionário e a descrição da janela para `executar()`. O bloco `if __name__ == "__main__"` chama essa função quando executo o arquivo. |
| `abrirJanela(tamanho)` | Inicializa o vídeo pelo Pygame e solicita OpenGL 3.3 Core, buffer de profundidade de 24 bits e uma janela redimensionável com dois buffers. Tenta suavizar as bordas com multiamostragem de quatro amostras. Se a criação falha, tenta novamente com a multiamostragem desativada. | Deixa pronto o contexto OpenGL usado por `Cena` e pelos modelos. |
| `executar(caminhos, descricao, animacao=None)` | Abre a janela com tamanho inicial de 1100 × 700, monta a cena e cria a câmera usando os limites da malha. A cada quadro, calcula o intervalo de tempo, lê eventos, atualiza a câmera e mede a janela. Usa `flip()` para apresentar o quadro. Ao sair, chama `Cena.liberar()` e encerra o Pygame no bloco `finally`. | Envia câmera, tempo, largura e altura para `Cena.desenhar()`. |

**Meu lembrete sobre os controles.** Tecla segurada é lida com `get_pressed()`: WASD e setas alteram os ângulos enquanto pressionadas. Arrastar com o botão esquerdo usa o deslocamento do mouse. A roda altera a distância. R volta para o enquadramento inicial e zera o tempo. Espaço só pausa o tempo quando `executar()` recebe uma função de animação. Esc ou fechar a janela encerra o laço.

O relógio usa `tick(90)` para limitar a frequência do laço e converte milissegundos em segundos. O intervalo usado na atualização tem teto de 0,05 s. Se um quadro demora muito, esse teto evita que a próxima atualização dê um salto grande.

```mermaid
sequenceDiagram
    participant E as executar
    participant P as Pygame
    participant C as Camera
    participant D as Cena
    participant G as OpenGL
    loop A cada quadro
        E->>P: Mede o intervalo e lê os controles
        E->>C: Atualiza a órbita e a distância
        E->>D: Passa câmera, tempo e tamanho da janela
        D->>C: Pede as matrizes de visão e projeção
        C-->>D: Entrega as duas matrizes
        D->>G: Limpa os buffers e desenha as malhas
        E->>P: Apresenta o quadro com flip
    end
```

<br>
<br>

## `modelos.py` · Do texto do OBJ aos vértices na GPU

| Função | O que faz e como | Para onde vai |
| --- | --- | --- |
| `carregarCores(caminho)` | Lê o MTL e associa cada nome encontrado em `newmtl` à cor RGB da linha `Kd`. | Devolve um dicionário que `carregarObj()` consulta quando encontra `usemtl`. |
| `indiceObj(valor, quantidade)` | Valida o índice. OBJ começa em 1, então converte índices positivos subtraindo 1. Índices negativos são relativos ao fim da lista que já foi lida e funcionam diretamente em Python. Zero ou posição fora dos limites gera erro. | `verticesFace()` usa esses índices para buscar posições e normais. |
| `vetorObj(valores)` | Verifica se há pelo menos três componentes e converte os três primeiros para números de ponto flutuante. | Entrega uma posição, uma normal ou uma cor, dependendo de quem chamou. |
| `verticesFace(valores, posicoes, normais, cor)` | Exige exatamente três referências por face. Separa os índices de cada referência e monta um vértice com posição, normal e cor. Para as referências sem normal, usa a normal da face. | Devolve três vértices para `carregarObj()` acrescentar à malha. |
| `carregarObj(caminho)` | Percorre o OBJ linha por linha. `v` adiciona posição, `vn` adiciona normal, `mtllib` carrega o MTL vizinho, `usemtl` seleciona a cor e `f` acrescenta os vértices de um triângulo. Sem material conhecido usa cinza. Valida se há faces e se os números são finitos. | Entrega para `Cena.__init__()` um array NumPy `float32` com uma linha por vértice a desenhar. Erros durante a leitura incluem o arquivo e a linha. |
| `Modelo.__init__(vertices)` | Cria um VBO e um VAO. O VBO recebe os números dos vértices. O VAO registra como ler esses números. Configura as posições 0, 1 e 2 para os atributos posição, normal e cor. | A malha fica na GPU e o objeto guarda os identificadores e a quantidade de vértices usados no desenho. |
| `Modelo.desenhar()` | Vincula o VAO e chama `glDrawArrays(GL_TRIANGLES, ...)`. O OpenGL agrupa os vértices de três em três. | Envia os triângulos ao programa de sombreadores ativo, a pedido de `Cena.desenhar()`. |
| `Modelo.liberar()` | Apaga o VBO e o VAO na GPU. | É chamado por `Cena.liberar()` no encerramento. |

**Normal da face.** Para um triângulo de pontos A, B e C, calculo o produto vetorial de **B − A** com **C − A** e divido pelo comprimento. O resultado fica perpendicular ao triângulo. A ordem dos pontos muda o sentido da normal. Se o produto der zero, o código usa `(0, 1, 0)` como direção padrão. Quando o Blender já exporta uma normal para o vértice, ela é preservada.

**Formato na GPU.** São nove números por vértice, na ordem `x, y, z, nx, ny, nz, r, g, b`. Como são `float32`, cada vértice ocupa 36 bytes. Posição começa no byte 0, normal no 12 e cor no 24. As referências das faces são expandidas na CPU. Por isso um ponto compartilhado entre triângulos pode aparecer várias vezes no VBO.

```mermaid
flowchart TD
    OBJ["OBJ: posições, normais e faces"] --> L["carregarObj"]
    MTL["MTL: cores Kd"] --> C["carregarCores"]
    C --> L
    L --> F["verticesFace"]
    F --> Q{"A referência traz normal?"}
    Q -->|Sim| N["Usa a normal exportada"]
    Q -->|Não| P["Usa o produto vetorial da face"]
    N --> V["Vértice com posição, normal e cor"]
    P --> V
    V --> B["Modelo: VBO com dados e VAO com o formato"]
```

<br>
<br>

## `camera.py` · De onde estou olhando

A câmera orbita um **alvo fixo**, que é o ponto médio entre os limites da cena. A órbita tem três valores: azimute (giro horizontal), elevação (giro vertical) e fator de zoom. `destino` guarda o que os controles pediram e `orbita` guarda o estado que vale para o quadro atual.

| Função | O que faz e como | Para onde vai |
| --- | --- | --- |
| `normalizar(vetor)` | Divide o vetor pelo comprimento, deixando a direção com comprimento 1. | `matrizVisao()` usa para construir o eixo que aponta para a direita da câmera. |
| `Camera.__init__(minimo, maximo)` | Calcula o alvo pelo ponto médio dos limites e toma metade da diagonal da caixa como raio de uma esfera que envolve a cena. Chama `reiniciar()`. | Alvo e raio alimentam o enquadramento e as duas matrizes. |
| `Camera.reiniciar()` | Restaura azimute 0,24 rad, elevação 0,52 rad e fator de zoom 1. Copia a órbita inicial para `destino`. | O próximo quadro volta imediatamente à visão inicial. |
| `Camera.orbitar(horizontal, vertical)` | Soma os deslocamentos à órbita desejada. Limita a elevação ao intervalo de 0,12 a 1,35 rad. | Modifica `destino` para `atualizar()` aplicar o movimento aos poucos. |
| `Camera.aproximar(passos)` | Multiplica o fator de zoom desejado por `0.88 ** passos` e limita o resultado entre 0,18 e 4. | Altera a distância calculada para a posição da câmera. |
| `Camera.atualizar(intervalo)` | Faz a órbita atual percorrer parte da diferença em relação ao destino. A fração é `1 - exp(-16 * intervalo)`, calculada a partir do tempo do quadro. | A órbita suavizada é lida por `distancia()` e `matrizVisao()`. |
| `Camera.distancia(aspecto)` | Parte do campo de visão vertical de 39°. Calcula a abertura horizontal usando largura/altura e usa a menor abertura para enquadrar a esfera. A distância usa o raio, uma margem de 10% e o fator de zoom. | `matrizVisao()` usa a distância para posicionar o olho. `matrizProjecao()` usa a mesma distância para definir os planos de recorte. |
| `Camera.matrizVisao(aspecto)` | Calcula a direção atrás da câmera com seno e cosseno, localiza o olho a partir do alvo e monta os eixos direita, cima e trás com produtos vetoriais. Usa a posição do olho na parte de translação da matriz. | Entrega a matriz **V** para `Cena.desenhar()`. Ela transforma coordenadas do mundo para o referencial da câmera. |
| `Camera.matrizProjecao(aspecto)` | Monta a matriz de perspectiva com campo de visão, proporção da janela e planos próximo e distante ajustados à cena. Depois da divisão por `w`, o que está mais longe aparece menor. | Entrega a matriz **P** para `Cena.desenhar()`. O sombreador usa P para produzir coordenadas de recorte. |

<br>
<br>

## `cena.py` · Onde o quadro é montado

| Função | O que faz e como | Para onde vai |
| --- | --- | --- |
| `Cena.__init__(caminhos, animacao=None)` | Carrega as malhas e pega o mínimo e o máximo de X, Y e Z entre todos os vértices. Compila e vincula os dois sombreadores, localiza as três matrizes no programa OpenGL, cria os objetos `Modelo` e habilita o teste de profundidade. Para a cena estática, prepara uma matriz identidade para cada modelo. | Os limites vão para `Camera`. Modelos e matrizes ficam disponíveis para `Cena.desenhar()`. |
| `Cena.enviarMatriz(nome, matriz)` | Procura o endereço da variável uniforme pelo nome e passa os valores para `glUniformMatrix4fv()`. Envia uma cópia contígua da matriz transposta para fornecer a ordem de colunas esperada pelo OpenGL. | Atualiza `matrizModelo`, `matrizVisao` ou `matrizProjecao` no programa GLSL ativo. |
| `Cena.desenhar(camera, tempo, largura, altura)` | Ajusta a área de desenho ao tamanho da janela, limpa cor e profundidade, seleciona o programa e envia visão e projeção uma vez por quadro. Para cada objeto visível, envia sua matriz de modelo e chama `Modelo.desenhar()`. | Preenche o buffer que o Pygame apresenta com `flip()`. |
| `Cena.liberar()` | Libera cada modelo e depois apaga o programa de sombreadores. | Volta ao encerramento em `executar()`, que fecha o Pygame. |
| `main()` do sombreador de vértices | Aplica **P × V × M** à posição homogênea `(x, y, z, 1)`. Transforma a normal com a inversa transposta da parte 3 × 3 da matriz de modelo e repassa a cor. | Escreve `gl_Position` para o recorte e a rasterização. A normal e a cor seguem interpoladas até o sombreador de fragmentos. |
| `main()` do sombreador de fragmentos | Normaliza a normal interpolada e usa seu produto escalar com uma direção fixa de luz. Limita o termo difuso a zero quando a face aponta para longe da luz. Multiplica a cor do material pela soma do termo ambiente com o difuso. | Escreve a cor do fragmento. O teste de profundidade decide quais fragmentos podem aparecer no quadro quando se sobrepõem. |

**M × posição** coloca o objeto no mundo. Aqui M é a identidade por padrão, porque as posições já vieram da exportação. **V** muda o referencial para o da câmera. **P** prepara a perspectiva. A expressão no GLSL é `P * V * M * posição`, então a transformação mais à direita atua primeiro sobre o vértice.

```mermaid
flowchart TD
    A["Posição no modelo"] -->|M| B["Posição no mundo"]
    B -->|V| C["Posição no referencial da câmera"]
    C -->|P| D["Coordenadas de recorte"]
    D -->|"Recorte e divisão por w"| E["Coordenadas normalizadas"]
    E -->|"Viewport e rasterização"| F["Fragmentos do triângulo"]
    F --> G["Iluminação e teste de profundidade"]
    G --> H["Cor armazenada no quadro"]
```

<br>
<br>

## Coisas que eu quero lembrar na hora de explicar

- **O que faz a bola parecer redonda?** A geometria dá o contorno. As normais exportadas e interpoladas fazem a luz variar de forma suave na superfície. O termo ambiente mantém a superfície visível onde a iluminação difusa é baixa.
- **Por que limpar a profundidade a cada quadro?** A câmera pode mudar de posição, então os valores de profundidade do quadro anterior já não descrevem as novas sobreposições. Cada quadro parte do buffer limpo.
- **O que acontece quando eu redimensiono a janela?** `executar()` lê o novo tamanho, `Cena.desenhar()` muda o viewport e a câmera recalcula as matrizes com a nova proporção.
- **Onde eu colocaria uma animação?** Passaria para `executar()` uma função que recebe tempo em segundos e produz pares `(nomeDoObjeto, matrizModelo)`. O nome tem que ser uma chave de `caminhos`. A cena usa a matriz de cada par no quadro para mover o objeto e desenha apenas os objetos listados.
- **O que vem do Blender?** Posições, faces trianguladas, normais e cores difusas dos materiais. O visualizador OBJ atual ignora texturas e usa a iluminação definida em `cena.py`. A animação, quando usada, vem da função Python.
