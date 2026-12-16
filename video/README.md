# Vídeo LinkedIn · Automação com IA

Duas versões com o mesmo roteiro e os mesmos tempos:

| Versão | Arquivo | Visual |
| --- | --- | --- |
| **Pro / editorial** | `out/linkedin-automacao-pro.mp4` | Fundo papel claro, Inter + Instrument Serif itálico, um verde só, mockup de celular realista, animação em cada elemento. Projetos: `hyperframes/hook-pro` + `remotion/src/pro` (composição `MainPro`), trilha `audio/trilhasonora.py` |
| Synthwave neon | `out/linkedin-automacao.mp4` | Identidade do perfil (neon, Orbitron). Detalhes abaixo |

### Versão pro: tempo, animação e som

`remotion/src/pro/cues.json` é a fonte única dos tempos: as cenas do Remotion leem os quadros de lá e `audio/trilhasonora.py` também, então cada animação tem o seu som no quadro exato (tecla digitada, mensagem enviada, bolha recebida, chip tocado, slot da agenda preenchendo, check, sino, contador, clique). Os tempos do gancho estão espelhados à mão em `hyperframes/hook-pro/index.html`.

`trilhasonora.py` é só numpy: piano elétrico FM, cordas Karplus-Strong, supersaw, bateria estilo 808, filtros com varredura, reverb estéreo por convolução, delay ping-pong, sidechain do bumbo, ducking sob os sons de interface, compressor e limitador. A bateria abre no gancho, fica filtrada durante a demo do chat (espaço para os sons do celular), volta cheia e sai no fechamento.

**Narração (Fish Audio):** voz NARRADOR (`d0a1020822f64d07905bd4f4cb37fba9`, modelo s3-pro), 8 falas em `audio/narracao/fala*.mp3`, com o texto e o tempo de cada uma em `cues.json → voice`. As cenas foram reajustadas para a narração (o vídeo passou a 40,8 s) e `audio/narracao.py` mixa a voz por cima de `trilhasonora.wav` sem cortar nada: a trilha só abaixa enquanto o narrador fala (sidechain de até −7,5 dB) e volta nas pausas. Para trocar uma fala, gere um novo mp3 no Fish Audio, substitua o arquivo e ajuste o `at` dela em `cues.json`.

Transições da versão pro: cortina (o quadro verde sobe), push-in, slide horizontal com desfoque, cover (a cena seguinte sobe por cima) e abertura em círculo para o fechamento escuro. O disco verde que fecha o gancho no HyperFrames é o mesmo quadro que abre o Remotion.


Vídeo de 34 s (1080×1350, 4:5) feito com **HyperFrames** (gancho) + **Remotion** (parte principal) + trilha sintetizada.

| Trecho | Ferramenta | O que acontece |
| --- | --- | --- |
| 0–6,5 s | HyperFrames (`hyperframes/hook`) | WhatsApp explodindo de mensagens às 23:47, tremida, pergunta "E se ele respondesse sozinho?", tudo implode num ponto ciano |
| 6,5–34 s | Remotion (`remotion/src`) | Onda de choque → ATENDE. AGENDA. VENDE. → demo do chat → como funciona → serviços → 24/7 + stack → CTA |

Transições (Remotion, CSS próprio): zoom-through, whip vertical com motion blur, íris, glitch RGB em fatias, push com light leak. O ponto ciano faz o corte invisível entre HyperFrames e Remotion.

## Gerar de novo

```bash
cd remotion && npm i && cd ../hyperframes && npm i && cd ..
./build.sh          # as duas versões (ou ./build.sh pro / ./build.sh neon)
```

- Editar o Remotion ao vivo: `cd remotion && npm run studio`
- Editar o gancho: `cd hyperframes/hook && npx hyperframes preview`
- Trilha e efeitos: `audio/make_audio.py` (numpy), sincronizada com os quadros de cada cena; master em -14 LUFS.

Legenda do post: `POST_LINKEDIN.md`.
