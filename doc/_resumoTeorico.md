# Trabalho 3 · Minhas anotações de computação gráfica

O visualizador pega uma malha exportada do Blender e a desenha em OpenGL. Uso a bola para observar as normais e o efeito da luz. No quarto, consigo demonstrar a profundidade passando a câmera entre os móveis e ver a lanterna clarear a superfície para a qual estou olhando.

Na raiz do projeto, abra o cardápio com:
```bash
.venv/bin/python cardapio.py
```

Forma de chamar a main e rodar um objeto isolado:
```bash
.venv/bin/python main.py assets/quarto/quartoLowPoly.obj
.venv/bin/python main.py assets/testeBola/bola.obj
```
<br>
<br>

## Mapa dos arquivos

| Arquivo | O que guardar na cabeça |
| --- | --- |
| [cardapio.py](../cardapio.py) | Lista as subpastas de `assets` que têm OBJ e abre o visualizador com a escolha do terminal. |
| [main.py](../main.py) | Abre a janela, lê os arquivos escolhidos e coordena os controles e o laço de quadros. |
| [ajuda.py](../visualizador/ajuda.py) | Prepara a tela de comandos com Pygame e a desenha como uma textura em OpenGL. |
| [modelos.py](../visualizador/modelos.py) | Lê OBJ/MTL, monta os vértices e envia a malha à GPU. |
| [camera.py](../visualizador/camera.py) | Calcula onde a câmera está, para onde olha e como enquadra a cena. |
| [cena.py](../visualizador/cena.py) | Liga câmera e modelos ao OpenGL. Prepara os sombreadores e desenha cada quadro. |
| [quartoLowPoly.blend](../assets/quarto/quartoLowPoly.blend), [quartoLowPoly.obj](../assets/quarto/quartoLowPoly.obj) e [quartoLowPoly.mtl](../assets/quarto/quartoLowPoly.mtl) | Arquivo editável, geometria exportada e materiais do quarto. |
| [bola.blend](../assets/testeBola/bola.blend), [bola.obj](../assets/testeBola/bola.obj) e [bola.mtl](../assets/testeBola/bola.mtl) | Versão editável, malha e material de teste. `newmtl Azul` nomeia o material e `Kd 0.14 0.52 0.92` dá a cor difusa RGB. |
| [requirements.txt](../requirements.txt) | Lista as dependências. NumPy cuida das matrizes e dos vetores, Pygame cuida da janela e dos controles, PyOpenGL expõe as chamadas do OpenGL ao Python. |
| [README.md](../README.md) | Instruções de instalação, exportação do Blender, execução e controles. |

<br>
<br>

## `cardapio.py` · Escolher uma cena

`listarPastas()` procura arquivos `.obj` diretamente nas subpastas de `assets`. Com um único modelo, escolher a pasta já abre a cena. Com vários modelos, `principal()` deixa escolher um deles ou abrir todos juntos. A chamada usa `sys.executable` para rodar `main.py` com o mesmo Python do cardápio. Ao fechar o visualizador, o laço volta à seleção.

```python
subprocess.run([sys.executable, str(pastaProjeto / "main.py"),
                *(str(modelo) for modelo in modelos)], check=False)
```

<br>
<br>

## `main.py` · Da linha de comando ao próximo quadro

| Função | O que faz e como | Para onde vai |
| --- | --- | --- |
| `principal()` | Lê zero ou mais caminhos de OBJ. Sem argumentos, tenta `assets/cena.obj` e, se esse nome não existir, usa o único OBJ da pasta quando há exatamente um. Valida a extensão e a existência de cada arquivo. Cria um dicionário com chaves como `"0"` e `"1"`. | Passa o dicionário e a descrição da janela para `executar()`. O bloco `if __name__ == "__main__"` chama essa função quando executo o arquivo. |
| `abrirJanela(tamanho)` | Inicializa o vídeo pelo Pygame e solicita OpenGL 3.3 Core, buffer de profundidade de 24 bits e uma janela redimensionável com dois buffers. Tenta suavizar as bordas com multiamostragem de quatro amostras. Se a criação falha, tenta novamente com a multiamostragem desativada. | Deixa pronto o contexto OpenGL usado por `Cena` e pelos modelos. |
| `capturarMouse(capturar)` | Usa `set_grab()` e `set_visible()` para prender e esconder o cursor durante o voo. A ajuda libera o cursor e o modo de voo volta a capturá-lo quando a tela fecha. | É chamada ao alternar o modo, abrir ou fechar a ajuda e reiniciar a câmera. |
| `executar(caminhos, descricao, animacao=None)` | Abre a janela em 1100 × 700, monta a cena e cria a câmera pelos limites da malha. A cada quadro lê os eventos e escolhe entre desenhar a ajuda ou atualizar e desenhar a cena. Usa `flip()` para apresentar o quadro. No `finally`, libera os recursos da ajuda e da cena antes de fechar o Pygame. | Chama `Ajuda.desenhar()` ou `Cena.desenhar()`, que recebe também o estado da lanterna. |

<br>

| Controle | Efeito |
| --- | --- |
| **F** | Alterna entre órbita e voo livre. |
| **L** | Liga ou desliga a lanterna, que começa desligada. |
| **H** / **Esc** | H abre ou fecha a ajuda. Esc fecha a ajuda quando aberta e sai quando a cena está visível. |
| **WASD**, **setas**, **arraste com botão esquerdo** | Giram a vista no modo órbita. A roda aproxima ou afasta. |
| **WASD**, **setas**, **mouse** | No voo livre, teclado desloca no plano horizontal e mouse controla para onde olho. |
| **Espaço**, **Ctrl**, **Shift** | No voo, sobem, descem e aceleram, respectivamente. Na órbita, Espaço pausa ou retoma a animação quando há uma função de animação. |
| **R** | Restaura a órbita inicial e reinicia o tempo da animação. |

WASD e setas usam `get_pressed()` para repetir o movimento enquanto a tecla estiver segurada. O relógio usa `tick(90)` e converte milissegundos em segundos. O intervalo tem teto de 0,05 s para evitar saltos depois de um quadro demorado.

```mermaid
sequenceDiagram
    participant E as executar
    participant P as Pygame
    participant D as Cena
    participant A as Ajuda
    loop A cada quadro
        E->>P: Mede o intervalo e lê os controles
        alt Tela de comandos aberta
            E->>A: Desenha o painel de atalhos
        else Visualização da cena
            E->>E: Atualiza a câmera e o tempo da cena
            E->>D: Desenha a cena com o estado da lanterna
        end
        E->>P: Apresenta o quadro com flip
    end
```

<br>
<br>

## `ajuda.py` · A tela que abre com H

Enquanto a ajuda está aberta, o laço ignora os controles da cena e deixa a câmera e o tempo da animação parados. H ou Esc volta à visualização. No voo livre, isso retoma a captura do mouse na mesma posição da câmera.

```python
if evento.type == pygame.KEYDOWN and (
    evento.key == pygame.K_h or (ajudaAberta and evento.key == pygame.K_ESCAPE)
):
    ajudaAberta = not ajudaAberta
    capturarMouse(camera.vooLivre and not ajudaAberta)
    continue
```

`Ajuda.__init__()` monta o painel em uma superfície do Pygame com as fontes e os atalhos, depois envia a imagem RGBA como textura. `Ajuda.desenhar()` limpa a janela e desenha a textura em um retângulo central com `GL_TRIANGLE_STRIP`. O sombreador de vértices usa `gl_VertexID` para obter os quatro cantos, e o de fragmentos consulta a textura. A escala diminui se a janela ficar pequena. `Ajuda.liberar()` apaga a textura, o VAO e o programa.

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

A câmera começa em **órbita** ao redor de um alvo fixo, o ponto médio entre os limites da cena. A órbita guarda azimute (giro horizontal), elevação (giro vertical) e fator de zoom. `destino` guarda o que os controles pediram e `orbita` guarda o estado suavizado do quadro atual. No **voo livre**, os ângulos em `angulosLivres` controlam para onde olho e `posicaoLivre` guarda onde estou. O voo permite atravessar paredes e móveis.

| Função | O que faz e como | Para onde vai |
| --- | --- | --- |
| `normalizar(vetor)` | Divide o vetor pelo comprimento, deixando a direção com comprimento 1. | `matrizVisao()` usa para construir o eixo que aponta para a direita da câmera. |
| `Camera.__init__(minimo, maximo)` | Calcula o alvo pelo ponto médio dos limites e toma metade da diagonal da caixa como raio de uma esfera que envolve a cena. Chama `reiniciar()`. | Alvo e raio alimentam o enquadramento e as duas matrizes. |
| `Camera.reiniciar()` | Restaura azimute 0,24 rad, elevação 0,52 rad e fator de zoom 1. Copia a órbita inicial para `destino` e desativa o voo livre. | O próximo quadro volta imediatamente à visão inicial. |
| `Camera.alternarModo(aspecto)` | Ao entrar em voo, copia a posição e os ângulos da órbita atual. Ao sair, volta à última órbita guardada. | É chamada pela tecla F. |
| `Camera.olhar(horizontal, vertical)` | Soma o deslocamento do mouse aos ângulos de voo e limita a elevação a ±1,55 rad. | Atualiza a direção que `pose()` devolve. |
| `Camera.voar(lateral, vertical, frente, intervalo, rapido=False)` | Combina os eixos horizontais definidos pelo azimute com o movimento vertical no eixo Y. Limita o comprimento do movimento para evitar que a diagonal seja mais rápida. | Atualiza `posicaoLivre` usando o tempo do quadro e uma velocidade proporcional ao tamanho da cena. |
| `Camera.orbitar(horizontal, vertical)` | Soma os deslocamentos à órbita desejada. Limita a elevação ao intervalo de 0,12 a 1,35 rad. | Modifica `destino` para `atualizar()` aplicar o movimento aos poucos. |
| `Camera.aproximar(passos)` | Multiplica o fator de zoom desejado por `0.88 ** passos` e limita o resultado entre 0,18 e 4. | Altera a distância calculada para a posição da câmera. |
| `Camera.atualizar(intervalo)` | Faz a órbita atual percorrer parte da diferença em relação ao destino. A fração é `1 - exp(-16 * intervalo)`, calculada a partir do tempo do quadro. | A órbita suavizada é lida por `distancia()` e `matrizVisao()`. |
| `Camera.distancia(aspecto)` | Parte do campo de visão vertical de 39°. Calcula a abertura horizontal usando largura/altura e usa a menor abertura para enquadrar a esfera. A distância usa o raio, uma margem de 10% e o fator de zoom. | É usada para posicionar o olho e calcular a projeção na órbita. |
| `Camera.pose(aspecto)` | Devolve a posição do olho e o vetor `tras` calculado com seno e cosseno. Na órbita posiciona o olho a partir do alvo. No voo usa `posicaoLivre`. | Alimenta a visão, o cálculo da projeção no voo e a posição e direção da lanterna. |
| `Camera.matrizVisao(aspecto)` | Pega o olho e o vetor `tras` de `pose()`. Monta os eixos da câmera com produtos vetoriais e usa a posição do olho na parte de translação. | Entrega a matriz **V**, que transforma coordenadas do mundo para o referencial da câmera. |
| `Camera.matrizProjecao(aspecto)` | Monta a perspectiva com o campo de visão, a proporção da janela e os planos de recorte. No voo, projeta a distância do centro da cena no eixo de visão antes de ajustar os planos. | Entrega a matriz **P** para produzir coordenadas de recorte. Depois da divisão por `w`, o que está mais longe aparece menor. |

Este é o cálculo que atualiza a posição no voo livre. O mouse pode apontar para baixo enquanto **W** continua movendo a câmera no plano horizontal. Espaço e Ctrl controlam a altura.

```python
azimute, _ = self.angulosLivres
direita = np.array((cos(azimute), 0, -sin(azimute)))
avanco = np.array((-sin(azimute), 0, -cos(azimute)))
movimento = lateral * direita + frente * avanco + np.array((0, vertical, 0))
velocidade = self.raio * (2.4 if rapido else 0.9)
self.posicaoLivre += movimento * velocidade * intervalo / max(1, np.linalg.norm(movimento))
```

<br>
<br>

## `cena.py` · Onde o quadro é montado

| Função | O que faz e como | Para onde vai |
| --- | --- | --- |
| `Cena.__init__(caminhos, animacao=None)` | Carrega as malhas e pega o mínimo e o máximo de X, Y e Z entre todos os vértices. Compila os sombreadores, localiza as variáveis uniformes de matrizes e lanterna, cria os objetos `Modelo` e habilita o teste de profundidade. Para a cena estática, prepara uma matriz identidade por modelo. | Os limites vão para `Camera`. Os modelos e os identificadores das variáveis uniformes ficam disponíveis para `Cena.desenhar()`. |
| `Cena.enviarMatriz(nome, matriz)` | Procura o endereço da variável uniforme pelo nome e passa os valores para `glUniformMatrix4fv()`. Envia uma cópia contígua da matriz transposta para fornecer a ordem de colunas esperada pelo OpenGL. | Atualiza `matrizModelo`, `matrizVisao` ou `matrizProjecao` no programa GLSL ativo. |
| `Cena.desenhar(camera, tempo, largura, altura, lanternaLigada=False)` | Ajusta o viewport, limpa cor e profundidade e envia visão, projeção e estado da lanterna uma vez por quadro. Com a lanterna ligada, envia posição, direção e escala de distância da luz. Depois envia a matriz de modelo de cada objeto a desenhar. | Preenche o buffer que o Pygame apresenta com `flip()`. |
| `Cena.liberar()` | Libera cada modelo e depois apaga o programa de sombreadores. | Volta ao encerramento em `executar()`, que fecha o Pygame. |
| `main()` do sombreador de vértices | Aplica **M** para obter `mundo` e depois **P × V** para obter `gl_Position`. Transforma a normal com a inversa transposta da parte 3 × 3 de M e repassa a cor. | Posição no mundo, normal e cor seguem interpoladas até o sombreador de fragmentos. |
| `main()` do sombreador de fragmentos | Soma a luz ambiente à contribuição difusa da luz direcional. Com a lanterna ligada, soma uma contribuição baseada no cone, na incidência sobre a superfície e na distância. | Multiplica a cor do material pela iluminação. O teste de profundidade resolve as sobreposições. |

**M × posição** coloca o objeto no mundo. Aqui M é a identidade por padrão, porque as posições já vieram da exportação. **V** muda o referencial para o da câmera. **P** prepara a perspectiva. O código separa o cálculo de `mundo` para aproveitar essa posição na iluminação.

```glsl
vec4 mundo = matrizModelo * vec4(posicao, 1.0);
posicaoMundo = mundo.xyz;
normalMundo = transpose(inverse(mat3(matrizModelo))) * normal;
corMaterial = cor;
gl_Position = matrizProjecao * matrizVisao * mundo;
```

**Lanterna.** Em Python, `Cena.desenhar()` usa o olho como posição da luz e `-tras` como direção do feixe. A distância é medida em unidades de `2.5 * camera.raio`. Essa escala controla a atenuação ao redor da câmera. No GLSL, `smoothstep` suaviza a borda do cone, o produto escalar com a normal dá a incidência na superfície e a atenuação diminui o brilho à medida que ela se afasta.

```glsl
float cone = smoothstep(0.89, 0.97, dot(-direcao, frenteLanterna));
float incidencia = max(dot(normal, direcao), 0.0);
float atenuacao = 1.0 / (1.0 + distancia * distancia);
iluminacao += vec3(1.0, 0.94, 0.82) * (0.9 * cone * incidencia * atenuacao);
```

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
- **O que acontece quando eu redimensiono a janela?** `executar()` lê o novo tamanho. Na cena, muda o viewport e a câmera recalcula as matrizes. Na ajuda, o painel se ajusta ao espaço disponível.
- **Como eu mostro a lanterna na apresentação?** Abro o quarto, entro em voo livre com F, aponto para um móvel e alterno L. O brilho muda conforme a câmera se aproxima ou desvia o feixe.
- **Onde eu colocaria uma animação?** Passaria para `executar()` uma função que recebe tempo em segundos e produz pares `(nomeDoObjeto, matrizModelo)`. O nome tem que ser uma chave de `caminhos`. A cena usa a matriz de cada par no quadro para mover o objeto e desenha apenas os objetos listados.
- **O que vem do Blender?** Posições, faces trianguladas, normais e cores difusas dos materiais. O visualizador OBJ atual ignora texturas e usa a iluminação definida em `cena.py`. A animação, quando usada, vem da função Python.
