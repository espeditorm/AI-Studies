---
name: filme-3d
description: Cria um filme curto em 3D (vertical 1080x1920, 24 qps, com som sintetizado) modelado, iluminado e animado por código no Blender (bpy + Cycles), sem precisar de placa de vídeo. Usar quando pedirem animação, cena ou personagem 3D. Para desenho 2D de história, usar history-cartoon.
---

# Filme 3D no Blender

Método de direção aprendido com a skill Movie Director, de Zoey (https://gavana.ai/zoey/director/). O motor e o código daqui são outros. Em computador com placa de vídeo, a original também serve; sem placa, ela levaria dias, por isso esta versão usa o Blender.

## Preparar

```
uv venv -p 3.13 b3d && uv pip install -p b3d/bin/python bpy numpy
```

O `bpy` exige a versão exata do Python (3.13 para o Blender 5.x). Instalar fora do repositório.

## Ordem

1. **Decidir a história antes do código:** uma frase com uma pequena virada; um herói com um detalhe estranho só dele; UMA luz quente com motivo na cena, contra um mundo frio. Descartar a primeira ideia, que é a de todo mundo.
2. **Planos:** 3 ou mais, 7 a 10 s, com tamanho e altura diferentes. O primeiro quadro já é uma imagem pronta. O último é o mais quente e fica parado por cerca de 1 s.
3. **Escrever** `filme.py` partindo de `animacoes/boa-noite/filme.py` e das peças de `scripts/kit.py`.
4. **Olhar, apontar o pior defeito, corrigir, repetir.** Quadros soltos a 50% e 12 amostras (uns 7 s cada em 4 núcleos); depois uma tira a 25% e 5 amostras para julgar o movimento.
5. **Render completo em segundo plano.** Se cair, rodar de novo: quadros prontos são pulados. Se o filme mudou, usar outra pasta, senão os quadros antigos ficam.
6. **Som e finalização**, e olhar o MP4 pronto antes de entregar.

```
b3d/bin/python filme.py PASTA 24,98,200 50 12      # quadros, escala %, amostras
b3d/bin/python filme.py PASTA tudo 75 14
bash .claude/skills/filme-3d/scripts/finalizar.sh PASTA som.wav saida.mp4 24 legendas.ass   # as duas últimas são opcionais
```

Para o som, usar as peças de `scripts/trilha.py`. Cada filme leva um `roteiro.md` com planos, texto na tela, som, narração opcional e legenda. Modelos: `so-mais-uma-luz`, `nivel-do-mar`, `plantou-o-que-tinha`.

## Regras

- `pose(t)` é função só do tempo: nada de sorteio solto nem estado guardado. Usar `rnd(i)`.
- Antes de subir vem uma descida. Nada se mexe sozinho: a cabeça puxa, tecido e ponta de gorro chegam depois (avaliar a pose em `t - atraso`).
- Olhos piscam, nunca no corte. A câmera já entra andando e não para seca.
- Pelo menos três materiais que reagem diferente à luz: áspero, macio, brilhante.
- Pele de neve, lã e galho pedem relevo; superfície lisa parece plástico.

## Erros que já aconteceram

- Luz visível forte demais fica branca: manter a emissão baixa e deixar a cor saturada; quem ilumina é uma lâmpada invisível ao lado.
- Lâmpada apagada continuou clara por refletir a luz vizinha: zerar `Specular IOR Level`.
- Mão que acena e estrela cortadas na borda: conferir os extremos do movimento, não só o meio.
- Árvore perto demais da câmera; neve do pinheiro pequeno parecendo garra (`snowy` baixo).
- Boca escondida pelo cachecol quando a cabeça abaixa.
- `body.children` não devolve as peças em ordem fixa: localizar cada uma pelo nome.
- Água lisa parece papel: precisa de ondinhas no relevo e de uma luz larga, visível só no reflexo, do lado oposto à câmera. Forte demais, o reflexo tapa o que boia.

## Derreter (ver `sag`, `melt_v` e `headM4` em `boa-noite/filme.py`)

O corpo achata e alarga embaixo, a cabeça gira até o rosto ficar para cima e se achata junto com ele, e o chão afunda de leve para a água encontrar a própria margem. O que não é neve fica boiando.

## Fogo, vidro e água (ver `apocalipse.py` e `nivel-do-mar/filme.py`)

- Fogo: cartões com ruído que sobe, misturados por transparência. Somar luz empilhada estoura para bege.
- Vidro fino: transparente com reflexo pela borda (`Facing`). Com `Fresnel`, a face de trás reflete tudo e fica preta.
- O que aparece no reflexo pode ser um objeto invisível para a câmera, posto na posição espelhada.
