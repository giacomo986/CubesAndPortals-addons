# Add-ons de Cubes and Portals

*[Read in English](README.md) · [Leggi in italiano](README.it.md)*

**[O guia](GUIDE.pt.md)**: o que um add-on pode ser, como fazer cada tipo e como testá-lo.

Add-ons para [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals): skins, espécies e outros mods feitos fora do jogo.
Ficam aqui, num repositório próprio, separado do jogo.

O que está aqui **não faz parte do jogo**: vem com o launcher, não com o jogo, e um jogador pode desligar o que quiser.
Cada pasta é um mod feito do jeito que alguém de fora do projeto mandaria um, guardado aqui
para testar o caminho das contribuições -- instalado na pasta de mods do jogador,
carregado ao lado dos mods do jogo, e jogado -- antes que algo passe para os `mods/` do jogo. Um add-on novo é uma pasta aqui, com uma linha na tabela abaixo.

O launcher do jogo (depois da 0.24.0-alpha.1) os baixa sozinho e os carrega em todos os mundos, menos as pastas escritas em [`examples`](examples): um exemplo, ou um teste, é escrito ali também.

| Add-on | O que é |
|---|---|
| [`lizard`](lizard) | O homem lagarto, uma espécie para o jogador: feito com o Meshy, cubos no esqueleto do robô, uma cauda que balança, três estilos e, em cubinhos e sob medida, os extras do robô, as armaduras, as mochilas e o que se veste no arpg |
| [`fox`](fox) | O homem raposa, uma espécie para o jogador: cubinhos no esqueleto do robô, uma cauda peluda que balança, dois estilos (tapa-olho, aljava) e, em cubinhos e sob medida, os extras do robô, as armaduras, as mochilas e o que se veste no arpg |
| [`mannequin`](mannequin) | **Exemplo.** Um corpo simples no esqueleto do robô, já com rig, cor de madeira e sem animações: o ponto de partida para uma espécie sua |
| [`flatland`](flatland) | **Exemplo.** Um mundo plano: grama na altura da praça, estradas de pedra a cada 128 blocos com postes de luz, uma cabana de pedra e vidro em cada cruzamento: o ponto de partida para um mundo seu |
| [`decor`](decor) | **Exemplo.** Blocos próprios: tijolos, ladrilhos, uma lanterna, uma mesa e um vaso, cada um com sua imagem ao lado do mod, e receitas |
| [`mossling`](mossling) | **Exemplo.** Uma criatura: um modelo feito no Blender com suas animações (`death` incluída) e um tipo que sai no escuro e morde |
| [`tape`](tape) | **Exemplo.** Um item: uma trena com sua imagem, uma receita e o que um clique direito com ela faz |
| [`treasure`](treasure) | **Exemplo.** Um minijogo: `/hunt` esconde um baú perto de você e diz quente ou frio até você abri-lo |
| [`pastel`](pastel) | **Exemplo.** Um pacote de texturas: os blocos básicos em tons pastel (não um mod: uma pasta de imagens) |
| [`kartflag`](kartflag) | **Exemplo.** Uma peça do kart: uma bandeira num mastro, escolhida na garagem da pista como asa |
| [`fountain`](fountain) | **Exemplo.** Um som: um bloco de fonte com água borbulhando, o som feito por um script |
| [`island`](island) | **Exemplo.** Uma sala: uma ilha flutuando no céu, um mundo que o servidor inicia pelo seu arquivo de salas |

## Os personagens da história e seus veículos

Protótipos, para ver os personagens da história e testar os dois veículos. Todos se testam com um
comando (de admin) ou, menos a jangada, com uma estatueta do catálogo criativo. Chamado, um personagem vem
até você, diz uma fala e continua olhando para você; chamado de novo, recomeça.

| Add-on | O que é | Comandos |
|---|---|---|
| [`vela`](vela) | A capitã Vela Morsalto, com um braço de latão e uma perna de madeira. O rosto dela muda: pisca, olha de lado, fala, sorri, fica com raiva ou com medo quando atingida | `/vela`, `/vela plain\|happy\|angry\|scared\|sad` |
| [`tobia`](tobia) | Tobia, o noivo amaldiçoado. Não pode morrer: um golpe o faz rir, e deixa uma cópia dele, moribunda, que se arrasta até você | `/tobia` |
| [`lisandra`](lisandra) | Lisandra, a noiva amaldiçoada, com sua foice | `/lisandra` |
| [`pepe`](pepe) | Pepe "Miccia" | `/pepe` |
| [`bruno`](bruno) | Bruno, o grande amigo de Pepe, com um aparelho no pulso | `/bruno` |
| [`incontro`](incontro) | O primeiro encontro com Pepe e Bruno, o primeiro diálogo da história (em italiano): vinte segundos depois que um jogador entra na sandbox pela primeira vez uma bomba explode ali perto e os dois chegam, conversam e vão embora por um portal, uma vez por jogador. Precisa de `pepe` e `bruno` | `/incontro` mostra de novo |
| [`incontro_vela`](incontro_vela) | A primeira chegada da capitã Vela: um assobio distante cresce até o seu grito, que afina o tecido entre os mundos; uma fenda se abre no céu, a Morsalto sai dela e a câmera se aproxima de Vela na popa, apontando o caminho. Precisa de `vela` e `morsalto`. Vela fala com a própria voz, em italiano, inglês ou português | `/incontro_vela`, `/incontro_vela it\|en\|pt` |
| [`morte`](morte) | A Morte, que faz os pactos, com uma ampulheta pendurada na mão | `/morte` |
| [`morsalto`](morsalto) | O navio voador de Vela: ande pelo convés enquanto voa, pegue o leme com um clique direito | `/morsalto`, depois `sali` (a bordo), `timone` (o leme), `scendi` (descer), `equipaggio` (a bordo os personagens perto de você), `sbarca` (eles descem), `via` (embora) |
| [`zattera`](zattera) | Uma jangada de blocos de verdade que voa | `/zattera`, depois `sali` (subir), `ferma` (parar ou seguir), `equipaggio`, `sbarca`, `via` |

Pepe, Bruno, Lisandra, Tobia e a Morte mudam de rosto como a Vela, com as mesmas palavras: `/pepe happy`. A raposa e o lagarto, como os corpos do jogo, piscam, falam, dormem e sentem os golpes com um jogo que saiba fazê-lo (depois da 0.24.0-alpha.1).

**Um diálogo seu**: `incontro` foi feito para ser reutilizado. Copie `talk.luau` (a metade do servidor), `screen.luau` (a do jogador) e `faces.luau`, e escreva a cena como uma lista de falas, cada uma com quem a diz e com que rosto, respostas para escolher e pausas, como faz `incontro/scene.luau`. O clique esquerdo avança, as teclas de 1 a 4 escolhem; quem se afasta um pouco é esperado, quem vai longe encerra a cena. Como se faz, com um exemplo: [o guia, 4.14](GUIDE.pt.md#414-um-personagem-da-história--a-partir-de-pepe-e-incontro), que explica também os rostos e a vida a bordo.

Um personagem chamado enquanto você está no convés aparece ali, e viaja junto. A bordo
passeiam, param, olham o mar ou você; no Morsalto Vela vai ao leme e governa, e fica ao seu lado quando
você o assume. As palavras dos comandos
são em italiano. Os personagens são construídos cubo a cubo no Blender (`make_<nome>.py`, com
`pepe/people.py`); vozes, passos, gritos e risadas são sintetizados por `pepe/make_sounds.py`, sem nenhuma gravação.
No primeiro encontro (`incontro`) Pepe e Bruno dizem as falas em voz alta, com vozes em italiano feitas com Qwen3-TTS
(`pepe/pepe_lineNN.ogg`, `bruno/bruno_lineNN.ogg`; qual vai com qual fala: `incontro/make_voices.py`).
Ele faz também os da raposa e do lagarto: passos em terra, pedra e madeira, um grito ao levar um golpe, o último, e um
chamado para uma linha no chat ou `/call`, que quem está perto ouve (com um jogo que os toca, depois de 0.24.0-alpha.1).

## Partir de um exemplo

Os exemplos são feitos para serem copiados: copie a pasta, dê a ela e a tudo que leva o nome dela
um nome seu (a-z e 0-9), e mude-a.

- **Uma espécie** a partir de [`mannequin`](mannequin): renomeie `mannequin` em todo lugar -- pasta,
  `mod.conf`, `init.luau`, os dois `.gltf` e o `.bin` que cada um nomeia -- e mude a malha no Blender
  (importe o `.gltf`; mantenha a armadura, os nomes dos ossos e os pesos; exporte glTF com o skin e
  sem animações). O cliente toca nela as animações do robô pelo nome do osso. Estilos, uma peça
  sempre vestida (uma cauda) e acessórios sob medida seguem os nomes no seu `init.luau`; `fox/` e
  `lizard/` têm todos. `make_mannequin.py` refaz o manequim a partir do robô do jogo.
- **Um mundo** a partir de [`flatland`](flatland): um stage (`core.register_mapgen`) escreve todo o
  terreno, depois o que você acrescentar, cada coisa dentro de uma coluna de 32 x 32. Um add-on de
  mundo substitui o terreno, então vai na pasta de mods de **um** mundo, não na de todos:
  `~/.local/share/cubes-and-portals/worlds/<mundo>/mods/` (ou a página Mods do launcher, aquele
  mundo). O `init.luau` dele diz o que mudar primeiro.
- **Blocos** a partir de [`decor`](decor): `core.register_node`, e uma imagem `<mod>_<bloco>.png`
  (32 x 32) ao lado do `init.luau`; `_top`, `_bottom`, `_side` dão a uma face a sua. `core.node_box`
  faz uma forma que não é um cubo. `make_textures.py` as desenha. Imagens ao lado de um mod precisam
  do jogo a partir da 0.21.0-alpha.5; antes, seus blocos ficam na sua cor.
- **Uma criatura** a partir de [`mossling`](mossling): um modelo com as animações que o motor toca
  pelo nome (`idle`, `walk`, `run`, `attack` ou `shoot`, e sempre `death`), depois
  `core.register_mob`. `make_mossling.py` o constrói no Blender com as ajudas do jogo.
- **Um item** a partir de [`tape`](tape): `core.register_item`, uma imagem pelo nome, uma receita, e
  `core:used` para um clique direito com ele na mão.
- **Um minijogo** a partir de [`treasure`](treasure): um comando, o tick, palavras na tela, um prêmio.
- **Um pacote de texturas** a partir de [`pastel`](pastel): uma pasta de imagens com os nomes dos
  blocos. Não é um mod: `cnp_client --textures <jogo>/assets/textures --textures pastel`, e **F7**
  passa de um pacote ao seguinte enquanto você joga.
- **Uma peça do kart** a partir de [`kartflag`](kartflag): um modelo no esqueleto do kart,
  anunciado à garagem da pista com `track_game:kart_part` (peça `wheel`, `nose`, `pods`, `pipes` ou
  `wing`). Precisa do jogo a partir da 0.21.0-alpha.5.
- **Um som** a partir de [`fountain`](fountain): um `.ogg` ao lado do mod, tocado uma vez por
  `core.play_sound` ou mantido em volta por `core.sound_loop`. `make_sound.py` o faz em Python puro e
  ffmpeg.
- **Uma sala** a partir de [`island`](island): um mundo próprio num servidor de várias salas,
  iniciado pelo arquivo de salas do servidor. Uma seção como esta nele, depois um portal entre salas
  (`portal:frame`, docs/ADMIN.pt.md do jogo) ou `/go island` leva até lá:

  ```
  [room island]
  world-file worlds/island.world
  no-plaza
  mods /caminho/CubesAndPortals-addons/island/mods
  add-mod /caminho/CubesAndPortals/mods/portal
  ```

## Testar um

Coloque-o na pasta de mods do jogador, `~/.cubes-and-portals/mods` (Windows:
`%APPDATA%/cubes-and-portals/mods`), como um jogador faria:

- com o launcher: solte a pasta do add-on na janela dele, depois "Adicionar a" (ela é copiada); ou
- enquanto você trabalha nele, um link, para ver cada mudança na hora:

  ```sh
  ln -s "$PWD/lizard" ~/.cubes-and-portals/mods/lizard
  ```

Depois inicie um mundo pelo menu de título, ou `tools/track.sh` do jogo: os dois passam os mods do jogador
para o sandbox e os salões de bolso, e um add-on cujo `mod.conf` diz `rooms = all` para todas as
salas do servidor. Uma espécie aparece na página de aparência (Personagem) depois das do jogo. Para
tirá-lo, apague o link ou a cópia ("Remover" na página de mods do launcher), ou desligue-o para um
mundo na página de mods dele.

## O que é um add-on

Um mod como qualquer outro ([docs/MODDING.pt.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.pt.md)): uma pasta com `mod.conf` e
`init.luau`, seus arquivos ao lado, nada fora da pasta. Uma espécie para o jogador é um corpo
`robot:robot_<nome>` e seus braços em primeira pessoa `robot:robot_<nome>_arms`, com `rooms = all`
para que seja desenhada em todo mundo; seus estilos, a peça que ela sempre usa e a sua versão dos
acessórios seguem os mesmos nomes ([docs/MODDING.pt.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.pt.md), "As cores e os
acessórios do jogador").

O que o fez -- um script do Blender, uma fonte do Meshy -- também pode ficar na pasta dele. Uma
fonte grande fica fora do repositório (`.gitignore`): `lizard/meshy/lizard.glb` tem 16,6 MB. A da
raposa é pequena (`fox/meshy/`: a imagem em que se inspira, 1 MB, e o modelo que o Meshy fez dela, 2,7 MB, como era antes) e
fica.
