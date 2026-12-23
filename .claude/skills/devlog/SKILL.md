---
name: devlog
description: Use quando o dono pedir para atualizar o diário (devlog) do Moonbound Village no site binario.dev.br, ou para montar a entrada da semana.
---

# Entrada semanal do diário

Fontes: site em `C:/Repos/AndersonBinario.github.io`, jogo em `C:/Repos/Cozy` (só leitura).

1. Ache a data da última entrada em `_src/devlog/`.
2. No Cozy, leia o que mudou desde essa data: `git log --since`, `docs/decisions.md` e `docs/design/milestones.md`. Só entra o que já está no jogo; plano entra apenas na linha "A seguir".
3. Escolha de uma a quatro capturas do estado atual em `builds/`. Recuse captura com botão de depuração, magenta de teste ou arte de referência. Se não houver captura boa, peça ao dono em vez de usar uma antiga.
4. Converta: ampliação de 2x por vizinho mais próximo e WebP sem perda, em `assets/img/moonbound/`, com nome novo.
5. Escreva `_src/devlog/AAAA-MM-DD.json` em inglês e português, no formato das entradas existentes. Título que diz o que mudou, frases curtas, primeira pessoa, sem termo interno (E9, M7, P-08) e sem data de lançamento.
6. Rode `python _src/build.py`, confira a página nos dois idiomas em desktop e celular e mostre ao dono o texto e as imagens.
7. Faça commit e push só depois do ok dele.
8. Registre em `LOG.md`, nesta pasta: custo previsto e real, retrabalho e motivo, verificações que falharam e reação do dono. Proponha melhorias; o texto desta skill só muda com o diff aprovado.
