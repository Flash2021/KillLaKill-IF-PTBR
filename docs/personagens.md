# KILL la KILL -IF — Tradução PT-BR: vozes dos personagens, glossário e regras

Base: **texto japonês, sempre e ao máximo** (dados\pares.json, campo `jp`). O inglês praticamente não conta (pedido do usuário): só serve para conferir largura de caixa ou entender termo técnico de jogo. Motivo: a localização em inglês
reescreve muito (inventa piadas e palavrões, corta honoríficos, e a parte `A_98_*` é praticamente tradução automática).
Quando JP e EN divergirem, vale o JP.

## Regras gerais (as mesmas do Akiba's Trip)
- **Honoríficos ficam** exatamente onde o JP usa: -sama, -chan, -kun, -san, senpai. Ex.: 皐月様 = "Satsuki-sama" (nunca "Lady Satsuki"),
  流子ちゃん = "Ryuko-chan", 流子くん = "Ryuko-kun". Apelidos também: さっちゃん = "Sat-chan".
- **Ordem japonesa dos nomes**: sobrenome primeiro — Matoi Ryuko, Kiryuin Satsuki, Gamagori Ira, Sanageyama Uzu, Jakuzure Nonon,
  Inumuta Houka, Kiryuin Ragyo, Harime Nui, Mankanshoku Mako, Mikisugi Aikuro, Kinagase Tsumugu, Iori Shiro, Hououmaru Rei.
  Quando o JP usa só um nome (纏 / 蟇郡), use só esse nome ("Matoi", "Gamagori").
- **Gritos de golpe e termos de fã ficam em japonês** (o público é fã do anime): Sen'i Soushitsu, Jinni Ittai, Kamui Senketsu...
- Preservar **marcas técnicas**: `\n` (quebra de linha), `{GD}` `{JU}` etc. (ícones de botão), `%d` `%ls` `%s` (variáveis), ★, 『』「」.
- Tamanho: pode passar um pouco do inglês redistribuindo as quebras de linha; evitar linhas muito maiores que o EN da mesma caixa.
- Nunca mover fala de uma entrada para outra (cada rótulo tem voz própria).
- Créditos: "Tradução PT-BR: Flash21".

## Vozes (registro de fala em PT-BR)
O JP não tem dialetos regionais neste jogo (ninguém fala Kansai-ben); as diferenças são de **registro**: pronome de si mesmo,
como trata os outros e terminações. A adaptação reproduz isso com níveis de formalidade e gírias, sem caricatura regional.

| Personagem | JP (marcas) | Voz em PT-BR |
|---|---|---|
| **Matoi Ryuko** (RYU) | 私, お前/てめぇ, 〜ねぇ, 〜ぜ, やがる — delinquente "sukeban" | Valentona de rua: "cê", "tá", "pra", "num", "tu" só pra xingar; gíria ("mano", "se liga", "vaza"), palavrão leve ("droga", "desgraçado", "maldito"). Frases curtas, explosivas. Chama o pai de "meu pai"/"o pai". |
| **Senketsu** (SEN) | calmo, protetor, chama "流子" | Parceiro sério e calmo, português correto mas próximo ("Ryuko, calma. Não sabemos quantos são."). Sem gíria. |
| **Kiryuin Satsuki** (SAT) | 私, 貴様, 〜だ/〜せよ, chama a massa de 豚 | Soberana, solene, norma culta impecável. Português do **Brasil** formal: "você" (nunca "tu" conjugado, que soa Portugal), imperativo culto BR ("Curve-se!", "Faça como quiser", "Me dê"), vocabulário nobre e frases de efeito; a solenidade vem das palavras, não da gramática lusitana. 豚 = "porcos"; 服を着た豚 = "porcos vestindo roupas". Nunca contrações. |
| **Gamagori Ira** (GAM) | 俺, 貴様, 皐月様 — chefe do Comitê Disciplinar, gritão | Voz de sargento/inspetor: berros, regulamento, "INFRAÇÃO!", "Pelo regulamento...", lealdade total a "Satsuki-sama". Formal e pomposo ("Eu, Gamagori Ira, Presidente do Comitê Disciplinar!"). "Você" de cima para baixo, em português do Brasil formal ("Espere aí!", "Me adicione"). |
| **Sanageyama Uzu** (SAN) | 俺, 貴様/お前 — espadachim esquentado, competitivo | Marrento de clube esportivo: desafiador, "moleque", "vou te mostrar", fala de treino/duelo, honra de lutador. Coloquial mas sem a rua da Ryuko. |
| **Jakuzure Nonon** (JYA) | 私, アンタ, 〜わよ/〜かしら/〜ですわ, chama a Ryuko de 劣等生 | Patricinha mimada e debochada: "querida", "ai, que preguiça", "ó"; termos musicais; 劣等生 = "repetente"/"aluna nota zero"; chama Sanageyama de "Macaco" (猿), Satsuki de "Sat-chan". |
| **Inumuta Houka** (INU) | 俺, 君, "データ" — analista frio | Nerd calmo e irônico: "interessante", "dados", "probabilidade", tom de laboratório, "você" polido. |
| **Kiryuin Ragyo** (RAG) | 我/私, 貴様, 〜のよ — megalômana, mãe da Satsuki | Diva-imperatriz: grandiloquente e sensual, "minha querida", plural majestático ocasional, desprezo elegante ("Que encantador... e inútil."). |
| **Harime Nui** (NUI) | ボク, キミ, 流子ちゃん, ♪ — fofinha sádica | Voz infantil e cantada: "Ryuko-chan~", "♪", diminutivos ("rapidinho", "bonitinho"), crueldade dita com doçura. No JP ela fala francês só em katakana e pouco: モン ミニョン プレタポルテ！ = "Mon mignon prêt-à-porter!" (manter em francês, é bordão dela no anime); プレタポルテ sozinho = os clones/servos dela → "prêt-à-porter"; グランクチュリエ = "Grand Couturier". Fora isso, fala japonês: não inventar francês onde o JP não tem. |
| **Mankanshoku Mako** (MAK) | 私, 流子ちゃん — tagarela hiperativa | Fala sem fôlego, lógica absurda, exagero ("É tipo...!", "Ryuko-chan!!"), monólogos que mudam de assunto. Muito expressiva, "nossa!", "gente!". |
| **Mikisugi Aikuro** (DTR/MIK) | 僕, 君, 流子くん — professor da Nudist Beach, exibido | Galã teatral e brincalhão: "Ryuko-kun", poses, piadas de tirar a roupa ("brilhar"), fala polida e cheia de charme. |
| **Kinagase Tsumugu** (DTR/KIN) | 俺, 貴様 — soldado durão da Nudist Beach | Seco, militar, frases curtas e objetivas, "Matoi". |
| **Iori Shiro** (IOR) | 私, はい皐月様 — costureiro-chefe | Técnico educado e contido, "Sim, Satsuki-sama", vocabulário de costura. |
| **Hououmaru Rei** (HOU) | secretária da Ragyo | Formal, impessoal, "Ragyo-sama". |

Observação: cada arquivo de falas de batalha (MES_0xx_<COD>_ACT) tem o lutador **e** o parceiro dele (ex.: Ryuko + Senketsu;
DTR = Mikisugi + Kinagase). Ver a voz pela fala, não só pelo arquivo. Na história, o falante vem de dados\falantes.json
(extraído das referências de voz dos scripts de cena).

## Glossário
| JP | PT-BR | Obs. |
|---|---|---|
| 神衣 | Kamui | Kamui Senketsu, Kamui Junketsu |
| 鮮血 / 純潔 | Senketsu / Junketsu | nomes próprios |
| 極制服 | Uniforme Goku | 一つ星/二つ星/三つ星 = Uma Estrela/Duas Estrelas/Três Estrelas; 無星 = Sem Estrela |
| 生命戦維 | Fibras Vitais (sing. Fibra Vital) | 原初生命戦維 = Fibra Vital Primordial |
| 戦維喪失 | Sen'i Soushitsu | grito de golpe, fica em JP |
| 人衣一体 | Jinni Ittai | "humano e roupa como um só" — fica em JP |
| 片太刀バサミ | Lâmina-Tesoura | 武滾流猛怒 = Modo Decapitação |
| 縛斬 | Bakuzan | espada da Satsuki |
| 神羅纐纈 | Shinra-Koketsu | |
| 本能字学園 / 本能町 | Academia Honnouji / Cidade Honnou | |
| 生徒会 / 生徒会長 | Conselho Estudantil / Presidente do Conselho | |
| 四天王 | Elite dos Quatro | (como no Pokémon BR) |
| 風紀部委員長 | Presidente do Comitê Disciplinar | |
| 喧嘩部 | Clube da Briga | da Mako |
| ヌーディストビーチ | Nudist Beach | nome próprio |
| REVOCS / グランクチュリエ | REVOCS / Grand Couturier | |
| COVERS / カバーズ | COVERS | |
| 壊惨総戦挙 / 決戦闘兵 | Eleição Geral da Destruição / Segundo Turno de Combate | trocadilho com eleição (解散総選挙/決選投票) |
| 豚 (da Satsuki/Ragyo) | porcos | 服を着た豚 = porcos vestindo roupas |
| 異布 (IF) | -IF- | título |
| 血威 (けつい) / 血威表明縁絶 / 血威レベル / 血威バースト | Ketsui / Ketsui Hyoumei Enzetsu / Nível de Ketsui / Ketsui Burst | decisão do usuário: romaji (furigana oficial no tutorial). 血威圧倒状態 = estado Ketsui Avassalador; 反撃バースト = Burst de Contra-ataque; 血威強化 = Reforço de Ketsui |
| 罵倒・挑発・愚弄 / 主張・反論 | Ofensa, Provocação, Deboche / Argumentar, Rebater | duelo de palavras do Ketsui Hyoumei Enzetsu |
| 必殺技 / 超必殺技 / 戦維喪失奥義 | Especial / Superespecial / Técnica Secreta Sen'i Soushitsu | |
| 追尾ダッシュ / 追撃ダッシュ | Investida Teleguiada / Investida de Perseguição | |
| 断ち斬りバサミ | Tesoura Retalhadora | (tachikiri basami: 断つ "separar/decepar" + 斬る "cortar com lâmina"; EN "Snippity-Snips") o par completo de lâminas da Ryuko; decisão do usuário 2026-12-10: "Retalhadora" (retalhar + retalho de tecido; 断ち soa como 裁ち); 弩血盛武滾流猛怒 = Modo Decapitação Duplo |
| **Nomes de golpe** | **romaji da leitura japonesa** (decisão do usuário, 2026-12-07) | Arma/forma fica em PT como prefixo (Lâmina-Tesoura, Tesoura Retalhadora, Bakuzan, Modo Decapitação [Duplo]); a técnica vai em romaji sem mácron (ou/aa/uu): Appaa Katto, Honruida, Hidari Sutoreeto, Doroppu Kikku, Kamaitachi, Ichimou Dajin; Satsuki: Kyoufu, Mujun, Kunrin, Kuppuku, Koudou; prefixos dela Koryuu (虎龍), Kouryuu (蛟龍), Shousen (翔閃), Itou (威刀). Leitura = a furigana quando houver. Termos de sistema (Investida de Perseguição/Teleguiada — usuário quer manter 'Investida', Ketsui Burst) seguem a regra deles. Uniformes (oficial, wiki): 縛の装 Shibari no Sou, 死縛の装 Shibaki no Sou, 剣の装 Tsurugi no Sou, 探の装 Saguru no Sou, 奏の装 Kanade no Sou. Golpes em katakana de inglês (Inumuta) ficam em inglês escrito; golpes da Nui são FRANCÊS em katakana → grafia francesa correta, sem tradução (a fonte tem é è â œ). |

## Fluxo de trabalho
- `ferramentas\extrai.py` → dados\pares.json (JP/EN por rótulo); `ferramentas\falantes.py` → falante da história.
- Traduções em `traducao\pt\<lote>.tsv` (`rotulo<TAB>PT`, `\n` escrito como `\n`).
- `ferramentas\valida.py` confere variáveis/tags e tamanho; `ferramentas\build.py` grava os _EN.mes (base: backup\EN).

## Notas de formatação
- Frases de chat (MES_CHAT, CHAT_Cnn_*): balão estreito, quebrar à mão com até ~21 caracteres por linha, no máximo 4 linhas. O valida.py avisa quando passa.
- **Tudo em português do Brasil.** Proibido "tu" conjugado (tu és, faze, quiseres), ênclise lusitana (dá-me, perdoa-me, decepcionaste-me) e vocabulário de Portugal. Próclise BR ("me dê", "te enfrento").
- Formalidade por personagem: Satsuki/Gamagori/Ragyo/Iori/Hououmaru = "você" culto; Inumuta = "você" polido; Sanageyama = "você" de atleta marrento; Jakuzure = "você" debochado ("querido", "-zinho"); Ryuko = "cê/tá/pra"; Mako = tagarela informal; Nui = infantil com "~" e "♪".
- Leituras sem fonte oficial (nem no jogo, nem nos áudios, nem na web; conferido também com o Gemini pelo usuário em 2026-12-08): 揃斬 Soroegiri, 翔揃 Shouzoroi, 刻斬 Kokuzan, 昇斬 Shouzan, 鎌刃 Renjin, 双衝 Soushou, 隠刃 Injin, 禍裁ち Magatachi, 面打ち・跳 Men-uchi: Chou, 絡糸 Rakushi, 円舞曲 Enbukyoku.
- Golpes da Nui (francês) e da Nudist Beach (inglês com trocadilho): manter o original e pôr a tradução PT entre parênteses (decisão do usuário 2026-12-08), ex.: 'Je suis là! (Estou aqui!)', 'No Nude No Life (Sem Nudez, Sem Vida)'. Golpes da Mako são frases: traduzir em PT com a voz dela.
- Glossário extra: 糸宮殿 = Palácio dos Fios; 精神仮縫い = Alinhavo Mental; 真剣点 = Pontos de Seriedade; 戦闘強化型COVERS = COVERS Reforçados para Combate; 鮮血更衣 = Senketsu Kisaragi; テンション (Mako) = Empolgação.
- Modos: フリー対戦 = Batalha Livre; プレイヤーマッチ = Partida de Jogadores; ランクマッチ = Partida Ranqueada; 段位 = Graduação; トレーニング = Treino; 勝ち抜きチャレンジ = Desafio de Vitórias Seguidas; カバーズチャレンジ = Desafio COVERS; ギャラリー = Modo Galeria; デジタルフィギュア = Figura Digital; ボイスライブラリー = Biblioteca de Vozes; 人衣圧倒 = Jinni Attou; 二刀流 = Duas Lâminas; 戦維腕 = Braços de Fibra.
- 天種繭星 (あまつだねのまゆぼし, Amatsudane no Mayuboshi — confirmado na Pixiv/Weblio) = "Amatsudane no Mayuboshi (Planeta-Casulo da Semente Celeste)": romaji + tradução entre parênteses (decisão do usuário 2026-12-08; 星 = planeta aqui). Em balão de chat sem espaço, só o romaji.; 襲学旅行 = Excursão de Conquista; 京都/神戸襲学旅団 = Brigada de Kyoto/Kobe; 天眼通 = Tengantsu; 真剣点 = Pontos de Seriedade; leituras de nome (GLOSSARY_CHARACTER_READING) ficam vazias, como no EN.
- Uniformes: 改 = Aratame (leitura oficial do jogo: あらため), 更改 = Sara ni Aratame; 誂の装 = Atsurae no Sou; sufixos 最終楽章 Saishuu Gakushou, 真理究明 Shinri Kyuumei, 我心解放 Gashin Kaihou, 奥義開眼 Ougi Kaigan. Título de uniforme: 'Uniforme Goku 3 Estrelas:' (cabe na caixa). 繭星降誕 = Mayuboshi Koutan. 断ち斬りバサミ = Tesoura Retalhadora. 安倍賀茂 = Abegamo. うさきち = Usakichi. Fichas longas: reflow.py na largura do EN, sem passar o nº de linhas.
