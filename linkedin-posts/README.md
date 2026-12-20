# Posts do LinkedIn (rascunhos feitos na nuvem)

A tarefa agendada `linkedin-post-diario` roda no Mac (pasta `~/.claude/linkedin-posts` e Claude in Chrome).
Quando ela é executada numa sessão da nuvem, não dá para ler o histórico do Mac nem agendar no LinkedIn,
então o post do dia fica aqui pronto para agendar:

- `posts/AAAA-MM-DD-tema.png`: a imagem (1080×1350)
- `posts/AAAA-MM-DD-tema.html`: o HTML que gera a imagem (fontes locais em `posts/fonts`)
- `posts/AAAA-MM-DD-tema.txt`: o texto do post (PT + EN)
- `historico.json`: o registro no mesmo formato do histórico do Mac, com status "rascunho"

Para agendar: copie o PNG e o texto para o Mac e agende pelo LinkedIn (ou rode a tarefa no Mac),
e mescle o item do `historico.json` no histórico de lá com o status "agendado".
