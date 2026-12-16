# Vídeo LinkedIn · Automação com IA

Vídeo de 34 s (1080×1350, 4:5) feito com **HyperFrames** (gancho) + **Remotion** (parte principal) + trilha sintetizada.

| Trecho | Ferramenta | O que acontece |
| --- | --- | --- |
| 0–6,5 s | HyperFrames (`hyperframes/hook`) | WhatsApp explodindo de mensagens às 23:47, tremida, pergunta "E se ele respondesse sozinho?", tudo implode num ponto ciano |
| 6,5–34 s | Remotion (`remotion/src`) | Onda de choque → ATENDE. AGENDA. VENDE. → demo do chat → como funciona → serviços → 24/7 + stack → CTA |

Transições (Remotion, CSS próprio): zoom-through, whip vertical com motion blur, íris, glitch RGB em fatias, push com light leak. O ponto ciano faz o corte invisível entre HyperFrames e Remotion.

## Gerar de novo

```bash
cd remotion && npm i && cd ../hyperframes && npm i && cd ..
./build.sh          # renderiza os dois, gera a trilha e junta tudo em out/linkedin-automacao.mp4
```

- Editar o Remotion ao vivo: `cd remotion && npm run studio`
- Editar o gancho: `cd hyperframes/hook && npx hyperframes preview`
- Trilha e efeitos: `audio/make_audio.py` (numpy), sincronizada com os quadros de cada cena; master em -14 LUFS.

Legenda do post: `POST_LINKEDIN.md`.
