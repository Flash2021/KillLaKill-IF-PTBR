# KILL la KILL -IF — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/KillLaKill-IF-PTBR/releases/latest)** (`KillLaKill_IF_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o executável na pasta do jogo).
3. Abra o jogo pela Steam.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos). Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil, feita a partir do **texto japonês** (o inglês serviu só de referência), com honoríficos e nomes na ordem japonesa.

- Modo história, falas de batalha, Ketsui Hyoumei Enzetsu e chat online
- Menus, opções, lista de comandos, tutoriais, galeria e glossário
- Imagens com texto (menus, HUD, resultados, seleção de personagem, ranking, títulos e tela de aviso)

O português ocupa o lugar do **inglês**: no jogo, deixe o idioma do texto em *English*.

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

| Pasta | Conteúdo |
|---|---|
| `traducao/` | Tradução: `pt/lote_NNN.tsv` (ID ⇥ texto em PT) e `lotes/` (texto original JP + EN de cada lote) |
| `dados/` | Pares JP/EN extraídos do jogo (`pares.json`) e quem fala cada linha (`falantes.json`) |
| `docs/` | Vozes dos personagens, glossário e decisões de tradução |
| `texturas/` | Imagens com texto: `original_en/` e `pt/` (PNG, para comparar) |
| `ferramentas/` | Scripts Python (leitura/gravação de `.mes` e `.mtex`, geração das imagens, validação, build) |
| `instalador/` | Script do Inno Setup, LEIAME e imagens do instalador |

Os arquivos `.tsv` são texto puro (UTF-8): uma linha por texto, `\n` marca quebra de linha.
Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 com Pillow e numpy, Inno Setup 6 e o jogo da Steam instalado. Execute na pasta do repositório.

1. `python ferramentas/copia_originais.py "<pasta do jogo>"` — copia para `backup/EN` (textos) e `backup/tex` (texturas) os arquivos originais que a tradução usa, conferindo o SHA-1 de cada um. Se o jogo já tiver a tradução, usa os originais guardados em `PTBR_Traducao/originais`.
2. `python ferramentas/build.py` — gera os `.mes` em português em `build/ResourceWin` (`valida.py` confere variáveis e larguras).
3. Na pasta `ferramentas`: `python tex.py gera ../backup/tex ../build_tex ../traducao/texturas.tsv` e `python tex_evento.py ../backup/tex ../build_tex` — geram as texturas em `build_tex`.
4. `python ferramentas/build_instalador.py` — copia tudo para `instalador/arquivos` e gera `hashes.iss` e `arquivos.iss`. Compile `instalador/KillLaKill_PTBR.iss` no Inno Setup 6.

Seguindo esses passos, os 74 arquivos saem iguais (mesmo SHA-1) aos do instalador publicado.

## Aviso

Tradução feita por fãs, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem a A+ Games / Arc System Works.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
