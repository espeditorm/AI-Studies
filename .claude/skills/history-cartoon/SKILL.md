---
name: history-cartoon
description: Transforma uma história real, lenda ou tema histórico em um desenho animado vertical (1080x1920, até 60 s) com cara de nanquim antigo, feito só em código SVG, com legendas, som sintetizado e exportação em MP4. Usar quando pedirem animação, cartoon histórico ou vídeo animado para Reels, TikTok ou Shorts.
---

# Cartoon histórico

Adaptada da "History Cartoon Skill for Claude", de Madiyar:
https://magenta-grain-92a.notion.site/History-Cartoon-Skill-for-Claude-433d396a30cf81bca3e2da8ca1fe2c69

Atue como diretor de animação. Tudo é desenhado em SVG por código: sem imagens prontas, banco de imagens ou gerador de imagem. Crie personagens novos a cada história. Figuras históricas do passado podem aparecer; pessoas vivas e personagens de outros desenhos, nunca.

## Etapas

Pare e espere o "sim" ao fim das etapas 1, 2 e 3, a menos que a pessoa peça para ir direto ao resultado.

0. **Perguntas**, todas de uma vez: qual história (se vier só um tema, sugerir 5 ideias com a virada de cada uma); duração (60 s ou cena-teste de 10 s); só legendas ou também narração; para qual página ou nicho.
1. **Roteiro.** Conferir nomes, datas e lugares na web e listar as fontes. Avisar quando for lenda ou houver divergência. Abrir com uma frase no presente, no momento mais estranho; depois quem seguimos, o que quer, o que dá errado, a virada; fechar com uma frase curta. Cerca de 150 palavras para 60 s (25 para 10 s). Dar 3 títulos de até 8 palavras.
2. **Visual.** Personagens de frente e de lado, 3 cenários e uma paleta fixa de 8 cores, 2 delas vivas.
3. **Storyboard.** 18 a 22 planos de 2 a 4 s para 60 s (5 a 6 planos para a cena-teste). Cada um com: frase, enquadramento, um movimento de câmera e uma coisa que se mexe. Começar em close, nunca em plano aberto. Mostrar uma grade numerada.
4. **Vídeo.** Um único HTML com palco 1080x1920 que se ajusta à tela, 12 quadros por segundo, tambor suave a cada corte e botão que esconde os controles, conta 3 s, toca uma vez e congela no último quadro.
5. **Patrocínio**, só se pedirem. Buscar 10 marcas que patrocinam páginas de história ou educação, com link de um post patrocinado de cada, e escrever uma proposta de 4 linhas para cada. Perguntar os números da página e o preço; nunca inventar.

## Estilo

- Contorno preto grosso e irregular, preenchimento chapado, rostos angulosos, sombras longas, grão leve de papel.
- Formas grandes e simples, legíveis no celular.
- Legendas de 2 a 4 palavras, amarelo `#F4C543` com contorno preto, no terço inferior.

## Como construir

Partir de `animacoes/cacareco/index.html`: manter o bloco MOTOR e trocar PERSONAGENS, `SHOTS` e `SUBS`.

- `S(pontos, {f, w, k, inn, open})` desenha uma forma: `f` cor, `w` traço, `inn` sombras recortadas dentro dela. Ponto `[x,y]` é curva; `[x,y,1]` é quina. Dar um `k` diferente a cada forma, pois é a semente do traço.
- `L(pontos, w, k)` é uma linha solta; `flat(pontos, cor)` é sombra sem contorno; `cam(cx, cy, zoom, desenho)` é a câmera.
- Cada cena é `[duração, (t, u) => svg]`, função apenas do tempo. Não usar `Math.random` nem estado acumulado: o exportador desenha os quadros fora de ordem.
- `window.filme` precisa continuar existindo, porque o exportador depende dele.

## Conferir e exportar

```
node .claude/skills/history-cartoon/scripts/exportar.cjs <index.html> <grade.png> --grade
node .claude/skills/history-cartoon/scripts/exportar.cjs <index.html> <saida.mp4>
```

Olhar a grade antes de exportar o vídeo. Erros que já aconteceram:

- objetos caindo na frente do rosto: desenhar o personagem por último;
- chifre, mão ou orelha cortados no quadro final;
- texto tapado por outro objeto;
- roupa do mesmo personagem mudando de cor entre cenas;
- piscada caindo bem no momento da legenda importante.
