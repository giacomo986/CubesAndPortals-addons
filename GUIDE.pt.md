# Fazer um add-on: o guia

*[Read in English](GUIDE.md) · [Leggi in italiano](GUIDE.it.md)*

O que um add-on para [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals) pode ser,
como fazer cada tipo e como testá-lo antes de enviar. Os exemplos deste repositório são os pontos de
partida: cada seção diz qual copiar.

A referência completa é a do jogo: [docs/MODDING.pt.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.pt.md)
explica cada parte da interface de mods, e [docs/API.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/API.md)
lista todas as 300 funções com seus argumentos. Este guia é o mapa; aqueles são o território.

**Índice**

1. [O que é preciso](#1-o-que-é-preciso)
2. [O que é um add-on](#2-o-que-é-um-add-on)
3. [O que dá para fazer](#3-o-que-dá-para-fazer)
4. [Como fazer cada tipo](#4-como-fazer-cada-tipo)
5. [Testar](#5-testar)
6. [Enviar](#6-enviar)

---

## 1. O que é preciso

- **O jogo.** Uma versão lançada (launcher, `.tar.gz`, AppImage ou flatpak: veja o README do jogo)
  ou uma build do código-fonte. Um `.tar.gz` descompactado, e cada versão que o launcher instala
  (`~/.local/share/cubes-and-portals/versions/<versão>/`), têm `cnp_client`, `cnp_server`,
  `cnp_modpack` e as `mods/`, `games/` e `assets/` do jogo. Este guia chama essa pasta, ou um
  checkout do código do jogo, de **`$GAME`**.
- **Um editor de texto.** Add-ons são escritos em [Luau](https://luau.org), um Lua tipado. Para
  verificar enquanto digita: o Luau Language Server (luau-lsp, entre outros uma extensão do VS
  Code) apontado para o `docs/api.d.luau` do jogo, que descreve cada função `core.*`.
- **Para modelos:** Blender (4.x; os scripts daqui o rodam em segundo plano). **Para imagens:**
  qualquer editor, ou Python com Pillow. **Para sons:** um `.ogg` de qualquer lugar, ou Python e
  ffmpeg.
- **Uma cópia deste repositório**, ao lado da do jogo se usar os scripts dos exemplos:

  ```sh
  git clone https://github.com/giacomo986/CubesAndPortals-addons.git
  export CNP_GAME=/caminho/do/jogo    # o que os scripts daqui leem; veja 5.6
  ```

### 1.1 As pastas que o jogo lê

| Onde | O quê |
|---|---|
| `~/.cubes-and-portals/mods/` (Windows `%APPDATA%/cubes-and-portals/mods/`) | seus mods, carregados em todo mundo iniciado pelo menu de título (o sandbox e as salas de bolso; toda sala para um mod que diz `rooms = all`) |
| `~/.local/share/cubes-and-portals/worlds/<mundo>/mods/` | mods só daquele mundo |
| `~/.cubes-and-portals/mods.conf`, `<mundo>/mods.conf` | `off = nome, outro` desliga mods em todo lugar, ou num mundo |
| `~/.local/share/cubes-and-portals/game.log` | o que o jogo disse da última vez que rodou |
| `~/.local/share/cubes-and-portals/worlds/<mundo>/server.log` | o que o servidor daquele mundo disse: as mensagens e os erros de cada mod |

A página **Mods** do launcher faz o mesmo com cliques: acrescenta uma pasta ou um `.cnpmod` solto na
janela (copiado, ou **ligado** para que cada salvamento seja visto), diz do que cada mod precisa, liga
e desliga, em todo lugar ou num mundo. A página **Caminhos** abre essas pastas e o log, e mantém **mais
pastas de mods** carregadas em todo mundo (`~/.cubes-and-portals/mod_paths`): solte nela este
repositório inteiro e todo add-on daqui carrega -- menos `flatland`, desligado como vem
(`enabled = false`) para não aplainar todo mundo. (O jogo a partir da 0.21.0-alpha.5.)

---

## 2. O que é um add-on

Uma **pasta** com um `mod.conf`, um `init.luau` e os arquivos que eles nomeiam, ao lado:

```
meuaddon/
  mod.conf             o que é
  init.luau            o que faz
  meuaddon_coisa.png   imagens, modelos (.gltf + .bin), sons (.ogg) que usa
```

Dois tipos não são mods: um **pacote de texturas** é só uma pasta de imagens (seção 4.9), e uma
**sala** é uma pasta de mods que um servidor inicia como um mundo próprio (4.12).

### 2.1 mod.conf

```
# comentários começam com #
name = meuaddon         # obrigatório: a-z, 0-9 e _; também o espaço de nomes de tudo que registra
version = 0.1.0
api = 1                 # a interface de mods para a qual foi escrito
description = Uma linha dizendo o que é.
entry = init.luau       # o arquivo carregado (o padrão)
depends =               # mods que devem carregar antes: depends = decor, timber
capabilities =          # vazio quase sempre; veja abaixo
```

E, quando preciso:

| chave | quando |
|---|---|
| `rooms = all` | o mod tem que estar em toda sala de um servidor, não só onde foi dado: uma espécie, uma peça de kart, qualquer coisa que o jogador leva de um mundo a outro |
| `side = both` | o mod roda também na máquina do jogador, para desenhar na tela (`core.hud`), ouvir teclas (`core:input`) ou desenhar no mundo (`core.render`); `client` roda só lá |
| `capabilities = os` | `os.clock`, `os.date`, `os.time`: um mod que lê o relógio. `debug` dá a tabela `debug`. Nada mais é concedido: sem arquivos, sem rede, sem programas |
| `memory_kb`, `interrupt_budget` | um mod que precisa de mais de 32 MB ou de chamadas muito longas |

**Uma chave desconhecida, ou uma capacidade que ninguém concede, impede o mod de carregar**, com o
motivo no log: um erro de digitação nunca é lido como "nada".

### 2.2 Nomes

- Tudo que um mod registra se chama `<mod>:<nome>`: `decor:brick_red`, `mossling:mossling`. Os do
  jogo se procuram com `core.node_id("core:stone")`, `core.model_id("track_core:kart")`.
- Um arquivo leva o nome de quem o usa, os dois-pontos um sublinhado: `decor:brick_red` veste
  `decor_brick_red.png`. Um modelo e um som são nomeados na chamada que os registra ou toca.
- As frases que o jogador lê passam por `core.notice` e `core.chat`. O jogo traduz as suas
  (assets/lang); um add-on escreve as suas numa língua, inglês para os enviados aqui.

### 2.3 Onde o código roda

Um mod roda **no servidor** a menos que diga outra coisa: registra blocos, itens, criaturas e
modelos, escreve o mundo, responde a eventos. O servidor é a autoridade: o que a máquina de um
jogador afirma, o servidor confere. `side = both` acrescenta uma metade na máquina do jogador, que só
desenha e escuta (não registra nem escreve nada) e fala com a metade do servidor no canal do mod
(`core.net`). `core.side()` diz qual metade está rodando.

### 2.4 Eventos

Um mod reage ao que acontece com `core.event.on(nome, function(ev) ... end)`. Os que quase todo
add-on usa:

| evento | campos | quando |
|---|---|---|
| `core:world_ready` | -- | o arquivo do mundo foi lido: inicie o que precisa do mundo (e `core.storage_get`) |
| `core:tick` | `dt` | vinte vezes por segundo: temporizadores, coisas que andam sozinhas |
| `core:used` | `x, y, z, id, player, held` | um clique direito num bloco; `ev.cancel = true` diz que você respondeu |
| `core:pre_place`, `core:placed` | `x, y, z, id, player` | antes (cancelável) e depois de um bloco ser posto |
| `core:pre_break`, `core:broken` | `x, y, z, id, player` | antes (cancelável) e depois de um ser cavado |
| `core:command` | `player, name, args` | um `/comando` que o mod declarou com `core.command` |
| `core:hit`, `core:hurt`, `core:died` | ... | lutas |
| `core:ui_click` | `panel, id, player, text` | um botão de um painel |

Um mod pode definir os seus com `core.event.define` e emiti-los para os outros: é assim que
`kartflag` anuncia sua peça à garagem da pista. A tabela inteira está em MODDING.pt.md, "Barramento
de eventos tipado".

### 2.5 O que ele lembra

- `core.storage_set(chave, valor)` / `core.storage_get(chave)`: strings, do próprio mod, guardadas
  no arquivo do mundo. Leia a partir de `core:world_ready`.
- `core.shared_storage_*`: o mesmo, um para todas as salas de um servidor (o que é do jogador onde
  quer que esteja).
- `core.meta_set(x, y, z, chave, valor)`: o que uma célula lembra; vai embora quando a célula é
  cavada.
- O resto vive enquanto o servidor roda, e através de uma recarga a quente só com `on_save` e
  `on_load` (MODDING.pt.md, "Estado que sobrevive à recarga").

---

## 3. O que dá para fazer

Tudo abaixo é possível hoje a partir de um add-on, com a função por onde começar e o exemplo a
copiar.

| Você quer | Comece por | Exemplo |
|---|---|---|
| **Blocos**: coloridos ou com imagens, lâmpadas, vidro, líquidos, formas que não são cubos, portas, escadas de mão, esteiras, blocos que caem, blocos que giram | `core.register_node`, `node_box`, `node_glass`, `node_liquid`, `node_door`, `node_climbable`, `node_conveyor`, `node_falls`, `node_model` | [`decor`](decor) |
| **Itens e ferramentas**: coisas para segurar, ferramentas que cavam mais rápido ou blocos mais duros, se gastam, põem um bloco | `core.register_item`, `core:used` | [`tape`](tape) |
| **Receitas** para a grade de criação | `core.recipe_shaped`, `recipe_shapeless` | [`decor`](decor), [`tape`](tape) |
| **Criaturas**: monstros (corpo a corpo, arqueiros), animais que se domam, tosam, criam, trabalhadores guiados por um mod | `core.register_mob`, `spawn_mob`, `mob_tame`, `mob_drop`, `mob_goto`, `mob_act` | [`mossling`](mossling) |
| **Uma espécie**: quem o jogador é, com estilos, acessórios sob medida, rostos e sons | `core.register_model("robot:robot_<nome>")` | [`mannequin`](mannequin), [`fox`](fox), [`lizard`](lizard) |
| **Um personagem da história**: um rosto que muda, um diálogo com respostas, uma vida a bordo de uma máquina | `faces.luau`, `talk.luau`, `crew.luau` (4.14) | [`pepe`](pepe), [`incontro`](incontro), [`morsalto`](morsalto) |
| **Coisas que o jogador veste**: chapéus, armaduras, uma mochila, desenhados no esqueleto | `core.player_wear`, `mob_wear` | API.md, `core.player_wear` |
| **Geração do mundo**: mundos planos, estruturas, minérios, cavernas, mundos inteiros novos | `core.register_mapgen`, `mapgen_core`, `terrain_height`, `biome`, `world_sky`, `cloud_sea` | [`flatland`](flatland), [`island`](island) |
| **Uma sala**: um mundo próprio num servidor, alcançado por um portal | uma pasta de mods e um arquivo de salas | [`island`](island) |
| **Jogos e regras**: comandos, temporizadores, pontos, prêmios, áreas | `core.command`, `core:tick`, `notice`, `chat`, `give_item`, `storage_*` | [`treasure`](treasure) |
| **Janelas e painéis**: botões, rótulos, itens, modelos num quadro | `core.ui_define`, `ui_button`, `ui_label`, `ui_item`, `ui_model`, `ui_show`; `core.page_register` para uma página de texto | MODDING.pt.md, `mods/console` do jogo |
| **Contêineres**: baús, máquinas com espaços | `core.container_make`, `container_show` | `mods/chest`, `mods/furnace` do jogo |
| **Na tela**: um HUD, teclas próprias | `side = both`, `core.hud.*`, `core:input`, `core.register_key` | MODDING.pt.md, "Na tela e pelas teclas" |
| **No mundo, desenhado**: caixas, modelos, efeitos de luz, palavras, telas de câmeras | `side = both`, `core.render.pass`, `render.box`, `render.model`, `render.fx`, `render.text` | MODDING.pt.md, "Desenhar" |
| **Sons e música** | um `.ogg`, `core.play_sound`, `core.sound_loop` | [`fountain`](fountain) |
| **Movimento**: velocidade, pulo, planar, voar, nadar, tamanho, como um corpo se move | `core.movement`, `body_movement`, `body_glide`, `body_scale`, `player_launch` | MODDING.pt.md, "Como um corpo se move" |
| **Veículos**: karts, barcos, carrinhos, montarias, máquinas com sua própria física | `core.body_drive`, `body_boat`, `body_cart`, `body_mount`, `core.craft.*` | `games/track`, `mods/boats`, `games/front` do jogo |
| **Peças do kart** para a garagem da pista | um modelo no esqueleto do kart, `track_game:kart_part` | [`kartflag`](kartflag) |
| **Portais**: abrir, ligar, mover, girar, portais que escalam, janelas de mão única | `core.portal_open`, `portal_link`, `portal_move`, `portal_scale`, `portal_window` | MODDING.pt.md, a lista da API |
| **Um pacote de texturas**: a aparência de cada bloco | uma pasta de imagens | [`pastel`](pastel) |
| **Falar entre as duas metades** de um mod, ou com outro servidor | `core.net.open`, `net.send`, `core:net_message`; `core.fed_send` | MODDING.pt.md, "Um canal por mod" |

### 3.1 O que um add-on não pode fazer (ainda)

Estas precisam de uma mudança no próprio jogo, que é uma contribuição bem-vinda lá:

- **Ler ou escrever arquivos, abrir conexões de rede, rodar programas**: recusado de propósito (as
  capacidades `fs`, `net:http`, `exec`, `native`). Um mod guarda o que precisa em `core.storage`.
- **Rodar na máquina do jogador sem uma metade no servidor** com quem falar: um mod só cliente
  desenha e escuta, nada mais (TODO.md OPEN-49 no jogo).
- **Listar os modelos, blocos ou itens que outros mods registraram** por padrão: um mod pergunta pelo
  nome (`core.model_id`, `core.node_id`, `core.item_id`).
- **Mudar as regras do motor**: constantes da física, o renderizador, o protocolo de rede, os
  limites de tamanho do mundo.
- **Acrescentar variantes a uma lista que um mod do jogo mantém fixa**, a menos que esse mod ofereça
  um evento para isso (como `track_game:kart_part` faz para a garagem).

Quando faltar algo, abra uma issue no repositório do jogo dizendo o que o add-on faria com aquilo.

---

## 4. Como fazer cada tipo

Todo tipo começa do mesmo jeito: **copie a pasta do exemplo, renomeie-a e cada nome dentro com o nome
do seu add-on (a-z, 0-9), depois mude-a.** Abaixo, o que mudar e com o que tomar cuidado.

### 4.1 Blocos — a partir de [`decor`](decor)

```luau
local BRICK = core.register_node("meuaddon:brick", 150, 60, 50)          -- r, g, b
local LAMP  = core.register_node("meuaddon:lamp", 250, 210, 120, true, 14) -- sólido, luz 0..15
core.node_box(LAMP, 0.3, 0.0, 0.3, 0.7, 0.5, 0.7)                         -- não é cubo: caixas, 0..1
```

- A **imagem** é `meuaddon_brick.png`, 32 x 32, ao lado do `init.luau`; `meuaddon_brick_top.png`,
  `_bottom`, `_side` dão às faces a sua. Sem ela, o bloco fica na sua cor. (Imagens ao lado de um
  mod: o jogo a partir da 0.21.0-alpha.5.)
- Os argumentos seguintes de `register_node`: `turn` (como um bloco posto gira: `"upright"`,
  `"facing"`, `"wallmounted"`...), `dig_level` (que ferramenta pede), `hardness` (quanto demora).
- Um bloco já é um item: pode ser segurado, posto, dado e criado.
- Um bloco que é um **modelo**: `core.node_model(id, modelo)`. Um líquido: `core.node_liquid`. Um
  vidro que tinge a luz: `core.node_glass`.

### 4.2 Itens e ferramentas — a partir de [`tape`](tape)

```luau
core.register_item("meuaddon:wand", 1)   -- nome, quantos num espaço (1 para uma ferramenta)
core.event.on("core:used", function(ev)
    if ev.held ~= "meuaddon:wand" then return end
    ev.cancel = true
    core.notice(ev.player, `Você apontou para {ev.x} {ev.y} {ev.z}`)
end)
```

- Imagem: `meuaddon_wand.png`, 32 x 32, transparente onde não há nada.
- `register_item(nome, max_stack, places, dig_level, dig_speed, ...)`: uma ferramenta cava blocos até
  o seu `dig_level`, `dig_speed` vezes mais rápido que a mão; os outros argumentos (durabilidade, no
  que se gasta) estão em API.md, `core.register_item`.
- Na mão como modelo: registre `<mod>:<item>_held` (um `.gltf`), como faz o `mods/archery` do jogo.

### 4.3 Receitas

```luau
core.recipe_shaped("meuaddon:lamp", 1,         -- o que faz, quantos
    "-          core:glass  -",                -- até três linhas; "-" é um quadrado vazio
    "core:glass torches:torch core:glass")
core.recipe_shapeless("meuaddon:dust", 4, "core:sand core:stone")
```

Uma forma que outro mod já usa é **recusada** e dita no log (`the same shape is already made by
...`): escolha outra. Escreva os nomes dos itens do jogo exatos; `core.item_count()` e o catálogo
criativo (C, para o dono do mundo) os listam.

### 4.4 Criaturas — a partir de [`mossling`](mossling)

```luau
local MODEL = core.register_model("meuaddon:beast", "beast.gltf")
--                nome              modelo vida vel. luta     dano alcance cada
core.register_mob("meuaddon:beast", MODEL,  12,  2.4, "melee", 2,   1.6,    1.0)
```

- O **modelo**: frente +Y, pés em 0 (os eixos do Blender; a exportação os gira), um esqueleto, e
  animações com os nomes que o motor toca: `idle`, `walk`, `run`, `jump_loop`, `swim`, `attack`
  (corpo a corpo) ou `shoot` (arqueiro), `sit` (um animal), e **sempre `death`** -- uma animação que
  toca uma vez e mantém a última pose, cerca de um segundo. O servidor escreve um aviso para uma
  criatura sem ela.
- `make_mossling.py` constrói uma com caixas usando `tools/make_pet_models.py` do jogo: uma lista de
  caixas presas cada uma a um osso, uma lista de ossos, animações como chaves de rotações e
  posições, e `tip_over` para a morte. Mude as caixas, os ossos e as chaves.
- **Tipos**: `"melee"` e `"archer"` saem no escuro perto dos jogadores; `"pet"` sai de dia, é domado
  com `core.mob_tame` (um item, e um modelo com coleira -- que precisa da sua própria `death`);
  `"worker"` nunca sai sozinho: o mod o cria e o guia (`mob_goto`, `mob_act`).
- `core.mob_drop(tipo, item, quantos)` para o que deixa. `core.spawn_mob(tipo, x, y, z)` põe um agora
  (o comando `/mossling` do exemplo faz isso, para olhá-lo de dia).
- **Os sons**: `<tipo>_say.ogg`, `_hurt`, `_death`, `_attack`, `_shoot` ao lado do `init.luau` e (um jogo depois da
  0.24.0-alpha.1) os passos com o nome do modelo: `<modelo>_step_dirt.ogg`, `_step_stone`, `_step_wood`.

### 4.5 Uma espécie — a partir de [`mannequin`](mannequin)

- Dois modelos com o nome do robô: `robot:robot_<nome>` (o corpo) e `robot:robot_<nome>_arms` (os
  braços vistos em primeira pessoa), e `rooms = all`.
- **Mantenha o esqueleto do robô**: os ossos, seus nomes e os pesos. O jogo toca as animações do robô
  numa espécie pelo nome do osso, então os arquivos não levam animações.
- No Blender: importe `robot_mannequin.gltf`, mude a malha (esculpa, substitua, acrescente peças
  presas aos ossos), mantenha a armadura, exporte **glTF Separate** com skinning e **sem animações**.
- Opcionais, pelo nome: `_worn` (sempre vestido, uma cauda em ossos próprios), `_style_<s>` e
  `_hat_<s>` (até três estilos), `_<extra>` para os seis extras do robô ajustados ao corpo. `fox` e
  `lizard` têm todos.
- **Um rosto que muda** (um jogo depois da 0.24.0-alpha.1): as peças `robot:robot_<nome>_eyes_<expressão>` (`shut`,
  `left`, `right`, `hurt`, `scared`, `sad`, `angry`, `happy`) e `robot:robot_<nome>_mouth_<expressão>` (`open`, e as que
  você quiser das últimas cinco), cada uma uma camada fina sobre a cabeça. O cliente as veste sozinho; uma que falta não
  aparece. O `tools/make_faces.py` do jogo, com a pasta deste repositório, faz as da raposa e do lagarto.
- **Os sons** (o mesmo jogo): `<nome>_step_dirt.ogg`, `_step_stone`, `_step_wood`, `_hurt`, `_death` e `_say` (o chat e
  `/call`) ao lado do `init.luau`, num mod que tem o nome da espécie. Não há nada a registrar; no lugar de um passo ou
  golpe que falta se ouve o comum do jogo. `python3 pepe/make_sounds.py fox lizard` faz os dessas duas.

### 4.6 Um mundo — a partir de [`flatland`](flatland)

```luau
core.mapgen_core(false)                       -- sem as colinas do motor
core.register_mapgen("meuaddon:ground", function(ctx)
    for x = ctx.min_x, ctx.max_x do
        for z = ctx.min_z, ctx.max_z do
            core.set_block(x, 19, z, GRASS)   -- um corpo fica em y 20, a altura da praça
        end
    end
end)
```

Quatro regras, de MODDING.pt.md "Gerar uma parte do mundo":

1. Um stage roda **uma vez por coluna** de 32 x 32, a altura toda, quando alguém chega perto pela
   primeira vez. Escreve só dentro da sua coluna: uma estrutura entre duas colunas é escrita pelas
   duas, cada uma a sua metade. Mais simples: mantenha cada coisa dentro de uma coluna.
2. **Determinístico**: a mesma semente dá o mesmo mundo em toda máquina. Sem relógio, sem
   `math.random` sem semente: trabalhe a partir de `x`, `z` e `ctx.seed`.
3. Registre os stages **enquanto o mod carrega**, não depois.
4. Os stages rodam na ordem dos mods, e veem o que os anteriores escreveram. Com
   `mapgen_core(false)` os outros mods do jogo ainda rodam os seus: desligue os que não quer
   (`off = trees, villages` no `mods.conf` do mundo) ou inicie o mundo só com seus mods (4.12).

Um add-on de mundo substitui o terreno, então vai na pasta de mods de **um** mundo, não na de todos;
`flatland` vem com `enabled = false` -- ponha `true` nessa cópia.

### 4.7 Um jogo, um comando, um temporizador — a partir de [`treasure`](treasure)

```luau
core.command("score", "-- seus pontos", "player")   -- nome, ajuda, quem pode (guest .. owner)
core.event.on("core:command", function(ev)
    if ev.name ~= "score" then return end
    core.notice(ev.player, `Pontos: {core.storage_get("score:" .. core.player_name(ev.player))}`)
end)
```

- Algo a cada poucos segundos: some `ev.dt` em `core:tick`, como faz o quente/frio do exemplo.
- Palavras: `core.notice` (na tela, alguns segundos), `core.chat` (uma linha no chat; o jogador 0 é
  todo mundo).
- Prêmios: `core.give_item(jogador, item, quantos)` diz quantos couberam.
- Permissões: o terceiro argumento de `core.command`, `core.has_perm`, `core.role`.

### 4.8 Painéis, páginas, HUD

- Um **painel** (lado do servidor): `core.ui_define(nome, w, h)`, depois `ui_label`, `ui_button`,
  `ui_item`, `ui_model`, `ui_field`, e `core.ui_show(painel, true, jogador)`; um clique chega como
  `core:ui_click`.
- Uma **página** de texto: `core.page_register(nome, título)` e `core.page_show(jogador, nome,
  markup)` (`# título`, `## subtítulo`, linhas simples).
- Um **HUD** desenhado a cada quadro precisa de `side = both`: na metade cliente,
  `core.hud.pass(nome, ordem, function() core.hud.text(...) end)`; a metade servidor manda o que
  mostrar com `core.net.send`.

### 4.9 Um pacote de texturas — a partir de [`pastel`](pastel)

- Uma pasta de imagens 32 x 32 com os nomes dos blocos: `core_stone.png`, `core_grass_top.png`. O
  que o pacote não tem vem do pacote seguinte, depois da cor do bloco.
- Não é um mod e não se instala na pasta de mods: o cliente o veste com
  `cnp_client --textures $GAME/assets/textures --textures pastel` e **F7** passa de um pacote ao
  seguinte enquanto você joga. Um servidor pode vesti-lo para todos (`cnp_server --textures`).
- Mais (uma folha que liga os nomes, pacotes pela rede): docs/TEXTURE_PACKS.pt.md do jogo.

### 4.10 Uma peça do kart — a partir de [`kartflag`](kartflag)

- Um modelo feito **no esqueleto do kart** (`make_kartflag.py` importa o kart do jogo e usa
  `tools/make_kart_parts.py`): uma peça chamada `wheel`, `nose`, `pods` ou `pipes` substitui os ossos
  do kart com esse nome; `wing` só acrescenta.
- Os materiais `tint_1`, `tint_2`, `tint_3` pegam as cores que o jogador pinta na garagem.
- Anunciada a partir de `core:world_ready` com
  `pcall(core.event.emit, "track_game:kart_part", { part = "wing", variant = "flag", model = "kartflag:wing" })`,
  e `rooms = all` para a sala da pista carregá-la. (O jogo a partir da 0.21.0-alpha.5.)

### 4.11 Sons — a partir de [`fountain`](fountain)

- Um `.ogg` ao lado do mod (melhor mono; 44,1 ou 48 kHz), chamado `<mod>:<arquivo>` na chamada:
  `water.ogg` é `"fountain:water"`.
- Uma vez, num lugar: `core.play_sound("meuaddon:ding", x, y, z)`. Em volta:
  `core.sound_loop(nome, x, y, z, alcance, volume)` até `core.sound_loop_stop(id)`. Um loop não é
  salvo: inicie de novo a partir de `core:world_ready`.
- Mantenha o nível abaixo do máximo (o exemplo chega a -6 dBFS): os sons se somam.

### 4.12 Uma sala — a partir de [`island`](island)

- Uma pasta com uma pasta `mods/` dentro (como as `games/<mundo>/mods` do jogo), dada a uma sala de
  um servidor pelo seu **arquivo de salas** -- o arquivo que `--rooms-file` nomeia, o `rooms.conf` ao
  lado dos mundos de um mundo iniciado pelo menu de título:

  ```
  [room island]
  world-file worlds/island.world
  no-plaza
  mods /caminho/CubesAndPortals-addons/island/mods
  add-mod /caminho/do/jogo/mods/portal
  ```

- A sala inicia quando algo leva a ela: um portal entre salas (`portal:frame`, configurado como diz
  o docs/ADMIN.pt.md do jogo), `/go island` para um admin, ou `/room start island`. Ela para um
  minuto depois que o último jogador sai.
- Carregue só os mods de que a sala precisa: os mods do jogo esperam o terreno de sempre, e num outro
  constroem no ar.

### 4.13 Modelos em geral

- glTF 2.0, **Separate** (`.gltf` + `.bin`, e suas imagens ao lado), metros. Desenha-se a cor de um
  material ou a sua imagem de base; materiais chamados `tint_1..3` pegam as cores que o jogo pinta (a
  aparência de um jogador, a pintura de um kart).
- Animado: um esqueleto, animações como trilhas NLA com os nomes acima, exportado com "Always sample
  animations".
- Um item na mão `<mod>:<item>_held`; um bloco modelo com `core.node_model`; uma criatura com
  `core.register_mob`; qualquer outra coisa é desenhada por um mod `side = both` com
  `core.render.model`.

### 4.14 Um personagem da história — a partir de [`pepe`](pepe) e [`incontro`](incontro)

Uma criatura do tipo `"worker"`, com três coisas feitas para serem copiadas. São Luau simples: no motor não há nada dos
personagens.

**Um rosto.** O corpo é feito sem olhos, sobrancelhas e boca; veste um modelo para os olhos e um para a boca
(`core.mob_wear`, lugares 1 e 2), feitos no seu esqueleto: `<quem>_eyes_<expressão>.gltf` para `plain`, `happy`, `angry`, `scared`,
`sad`, `shut`, `left` e `right`, `<quem>_mouth_<expressão>.gltf` para as cinco primeiras e `open`.

- `pepe/make_faces.py` faz todos a partir de um desenho em letras, uma por cubo. Para um personagem novo, o `make_<quem>.py` dele chama
  `faces.take`, que tira os traços da cabeça e deixa `<quem>_face.json`, e acrescenta-se uma linha a `WHO` em `make_faces.py`. Ele também
  copia `pepe/faces.luau`, o que se modifica, para a pasta de cada personagem.
- No mod: `F.setup("<quem>", { "angry", "scared" })` uma vez (que rosto lhe faz o primeiro golpe, depois os outros), um
  `F.new(id)` para cada um posto no chão e `F.tick(rostos)` a cada tick. Daí ele pisca, olha de lado e sente os golpes sozinho.
  `F.feel(rosto, "happy", ticks)` lhe dá uma expressão (0 ticks: para sempre), `F.talk(rosto, ticks)` mexe a boca.

**Um diálogo.** Copie `talk.luau`, `screen.luau` e `faces.luau` de `incontro`:

```luau
-- mod.conf: api = 2, side = both, depends = pepe
if core.side() == "client" then
    require("@self/screen")
    return
end
core.net.open()
local F, T = require("@self/faces"), require("@self/talk")
F.borrow("pepe", { "angry", "scared" })          -- um rosto registrado por outro mod

local faces: { F.Face } = {}
local function meet(player: number, id: number)  -- id: um pepe:pepe, de core.spawn_mob
    local face = F.new(id, "pepe")
    table.insert(faces, face)
    local actors = { pepe = { id = id, name = "Pepe", colour = "255,150,70",
                              voice = "pepe:pepe_talk", beat = 20, up = 1.1, face = face } }
    T.start(player, actors, {
        { who = "pepe", look = "happy", say = "Para trás!" },
        { ask = {
            { "É uma bomba?", { { who = "pepe", look = "happy", say = "Quase!" } } },
            { "Não.", { { who = "pepe", look = "sad", say = "Que pena." } } },
        } },
        { who = "pepe", look = "plain", wait = 30 },
    }, function(scene, whole) end)                -- acabou; whole: chegou à última fala
end
core.event.on("core:net_message", function(ev) T.heard(ev.player, ev.text) end)
core.event.on("core:tick", function() F.tick(faces); T.tick() end)
```

- Um passo é uma fala (`who`, `look`, `say`; `to` outro ator, ou `"away"` para olhar para o lado), um `ask` com quatro
  respostas no máximo, cada uma com os passos que a seguem, um `wait` em ticks, ou um `run` seu.
- Ouve-a também quem está a menos de 9 nós, e vê de quem é a vez de responder. O que a cena traz vai para todos:
  `for _, q in T.with(scene) do core.give_item(q, ...) end`, no `run` de um passo ou no fim; não só para o `player` com quem começou.
- `voice` é o murmúrio que toca enquanto a fala é dita, `beat` quantos ticks ele dura, `up` a altura da boca.
- O clique esquerdo mostra a fala inteira, depois a próxima; as teclas de 1 a 4 escolhem. Além de 7 nós a próxima fala
  espera, além de 24 a cena acaba; depois de um minuto sem resposta vale a primeira, ou, se o `ask` tem `silent = { passos }`, esses passos são ditos e a cena continua. As letras do jogo não têm "…": escreva três pontos.
- Quando começa é você que decide. `incontro/init.luau` a começa dois minutos depois que um jogador entra na sandbox, uma
  vez para cada um (`core.storage_set` sob a chave dele), e com um comando.

**Um lugar a bordo.** `crew.luau` (o mesmo arquivo em [`morsalto`](morsalto) e [`zattera`](zattera)) faz os personagens viverem
num convés que se move. Diga onde cabe um corpo (`free(r, a)`, metros à direita e à frente no convés) e para que lado fica o
mar visto dali (`sea(r, a)`); `C.tick` então os faz passear, mantém a distância entre eles e os vira para um jogador que chega perto.
Depois, dê o lugar de cada um a `core.mob_ride(id, coisa, direita, cima, frente)`, a cada tick: o motor os leva, e a animação de
andar toca sozinha. Um `post` é um lugar só dele: o de Vela é o leme, onde `core.mob_act` toca a animação `helm` dela. Os
mods dos personagens também os viram, então vire os seus num tratador de `core:tick` de prioridade 100, depois deles.

---

## 5. Testar

### 5.1 O mais rápido: no jogo que você usa

1. Ligue o add-on na sua pasta de mods, para que cada salvamento seja visto:

   ```sh
   ln -s "$PWD/meuaddon" ~/.cubes-and-portals/mods/meuaddon                                    # todo mundo
   ln -s "$PWD/meuaddon" "$HOME/.local/share/cubes-and-portals/worlds/Teste/mods/meuaddon"     # um mundo
   ```

   (Ou o launcher: solte a pasta em Mods, "Ligar a"; ou solte uma vez em Caminhos a pasta que tem
   seus add-ons, e cada um carrega.)
2. Inicie um mundo **novo** pelo menu de título (um add-on de mundo só forma colunas ainda não
   feitas). Você é o dono: o catálogo criativo (C) tem todo bloco e item, e os comandos de admin
   funcionam.
3. Olhe no log: `mod 'meuaddon' 0.1.0 (api 1) loaded`, depois suas linhas de `print` e `core.log`
   como `[mod] meuaddon: ...`. Um mod que não carregou diz por quê na linha anterior.
4. Mude um arquivo e salve: em meio segundo o mod é **recarregado** sem reiniciar (F5 recarrega
   todos os mods). Uma versão que não compila deixa a última rodando e põe o erro no log. Blocos,
   stages e receitas novos pedem reiniciar o mundo.

### 5.2 Um servidor e um cliente pela linha de comando

Mais rápido de repetir, e o log no terminal. Com uma versão lançada os programas estão em `$GAME`;
pelo código, em `build/src/server/` e `build/src/client/`.

```sh
# um servidor: os mods do jogo, mais o seu add-on, um mundo jogado fora a cada vez
rm -f /tmp/teste.world*
$GAME/cnp_server --listen 26000 --ticks 0 --portals --owner tester \
    --mods $GAME/mods --add-mod "$PWD/meuaddon" --world-file /tmp/teste.world

# em outro terminal: um jogador, o dono (um arquivo de chave faz o nome ser dele)
$GAME/cnp_client --connect 127.0.0.1 --port 26000 --name tester --player-key /tmp/tester.key
```

- `--ticks 0` o mantém rodando (sem isso o servidor para depois de 50 s). `--seed N` escolhe o mundo.
- `--add-mod DIR` acrescenta um mod; `--user-mods DIR` uma pasta de mods, como faz o menu de título.
- No chat (T): `/mossling`, `/hunt`, seus comandos; `/tp`, `/go` para um admin.

Variantes para cada tipo:

| Para testar | Opções do servidor |
|---|---|
| um add-on de mundo | acrescente `--add-mod "$PWD/flatland"` (antes o seu `enabled = true`); um `--world-file` novo a cada vez |
| um mundo só com seus mods | `--no-plaza --mods "$PWD/island/mods" --add-mod $GAME/mods/portal` |
| uma peça do kart | `--mods $GAME/games/track/mods --textures $GAME/games/track/textures --add-mod "$PWD/kartflag"`, depois `/garage` num kart |
| uma espécie | o servidor como acima com `--add-mod "$PWD/mannequin"`; o cliente com `--addon-species mannequin` (ou escolha-a na página da aparência) |
| um pacote de texturas | nada no servidor; o cliente com `--textures $GAME/assets/textures --textures "$PWD/pastel"`, F7 |
| uma sala | um servidor de duas salas e um arquivo de salas: o docs/ADMIN.pt.md do jogo, "Salas iniciadas com o servidor rodando", e a seção 4.12 |

### 5.3 Um mod de teste: pôr as coisas na sua frente

Para ver um add-on funcionando sem andar até ele, um segundo mod descartável pode arrumar a cena
quando o mundo estiver pronto -- como os exemplos deste repositório foram conferidos:

```luau
-- probe/init.luau  (mod.conf: name = probe, depends = meuaddon)
local n = 0
core.event.on("core:tick", function()
    n += 1
    if n == 40 then                                  -- depois de dois segundos
        core.set_block(40, 20, 42, core.node_id("meuaddon:brick"))
        print("mob", core.spawn_mob("meuaddon:beast", 40.5, 20, 40.5))
    end
    if n > 60 and n % 20 == 0 then                   -- mantenha os jogadores olhando para ele
        for _, p in core.players() do core.player_place(p, 40.5, 20, 35.5, 0, -0.25, 1) end
    end
end)
```

Acrescente-o com um segundo `--add-mod`, e nunca o envie.

### 5.4 Sem olhar: rodadas com roteiro e capturas de tela

O cliente pode jogar sozinho por um tempo e tirar uma foto, que é o jeito de conferir uma mudança
várias vezes, ou numa máquina que você não está olhando:

```sh
$GAME/cnp_client --connect 127.0.0.1 --port 26000 --name tester --player-key /tmp/tester.key \
    --play-seconds 30 --shot 25 --walk-path "40.5,52;40.5,44"
```

| opção | o quê |
|---|---|
| `--play-seconds S` | joga S segundos e sai (teclado e mouse ignorados: uma rodada com roteiro) |
| `--shot T` | uma captura aos T segundos em `bench/play.png` na pasta de onde você iniciou |
| `--walk-path "x,z;x,z"` | anda (ou dirige) por esses pontos |
| `--use-at x,y,z` | vai até aquele bloco e dá um clique direito nele (entrar num kart) |
| `--click-at x,y,z` | vai até ele e segura o botão esquerdo (cava) |
| `--first-person` | mantém a câmera no olho |

No Linux um servidor X aninhado mantém a janela fora da sua área de trabalho:
`Xephyr :5 -screen 1920x1080 -ac -br -noreset &` e `DISPLAY=:5` antes do cliente.

E um servidor sozinho, só para os erros: rode com `timeout 30`, depois procure na saída as linhas do
seu mod e `refused`, `error`, `register_mob(...)`.

### 5.5 Conferir o código

- No editor: luau-lsp com o `docs/api.d.luau` do jogo marca um nome ou argumento errado enquanto você
  digita; comece cada arquivo com `--!strict`.
- Pelo código do jogo: `tools/typecheck.sh /caminho/meuaddon/init.luau` confere os tipos e compila o
  arquivo como o jogo faz.

### 5.6 Modelos, imagens e sons feitos por scripts

Os scripts dos exemplos precisam de `CNP_GAME` apontado para o jogo (um checkout do código para os do
Blender, que usam os seus `tools/`):

```sh
flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/mossling/make_mossling.py"
CNP_GAME=... python3 mannequin/make_mannequin.py      # sem Blender
python3 decor/make_textures.py                         # Pillow
python3 fountain/make_sound.py                         # ffmpeg
```

(`blender --background --python ...` para um Blender que não é flatpak.) Para olhar um modelo sem o
jogo, renderize-o no Blender, ou abra o `.gltf` em qualquer visualizador de glTF.

### 5.7 Antes de enviar, uma lista

- [ ] Carrega num mundo novo sem mais nada seu: nenhum erro, nenhuma linha `refused`.
- [ ] Todo nome é `<seu mod>:...` e todo arquivo que nomeia está na sua pasta.
- [ ] Uma criatura tem sua animação `death`; uma espécie mantém os ossos do robô.
- [ ] As receitas não batem com as do jogo (o log diz quando batem).
- [ ] Faz o que diz depois de reiniciar o mundo (storage lido em `core:world_ready`).
- [ ] Os sons não saturam; as imagens são 32 x 32.
- [ ] Nenhum nome de jogo comercial, marca ou personagem, nem nos nomes, nem nas palavras, nem na
  aparência.

---

## 6. Enviar

1. Faça um fork deste repositório, acrescente sua pasta, e uma linha para ela na tabela de
   `README.md`, `README.it.md` e `README.pt.md` (uma linha em cada; escreva a inglesa, e as outras se
   puder).
2. Diga no pull request o que faz, como você testou (5.2-5.4) e, para tudo feito por uma ferramenta,
   como foi feito. Um script que faz um modelo, uma imagem ou um som é bem-vindo ao lado.
3. Os add-ons daqui são MIT, como o jogo: envie só o que você fez ou pode compartilhar assim, e diga
   de onde vem cada parte (um modelo do Meshy, uma biblioteca de sons).

Um arquivo acima de uns 5 MB que o jogo não carrega (uma escultura, um modelo fonte) fica fora do
repositório: ponha no `.gitignore` e diga de onde veio, como faz `lizard/meshy/`.
