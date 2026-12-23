# binario.dev.br

Site da Nuclear², publicado pelo GitHub Pages a partir da `main`. O inglês fica na raiz e o português em `/pt-br/`.

As páginas são geradas. Não edite os `index.html` à mão: mude a fonte e gere de novo.

| O que mudar | Onde |
|---|---|
| Textos, links de loja e capturas | `_src/content.json` |
| Diário do Moonbound Village | um arquivo por entrada em `_src/devlog/AAAA-MM-DD.json` |
| Estrutura das páginas, menu, rodapé e dados para buscadores | `_src/build.py` |
| Visual | `assets/css/site.css` |
| Imagens de compartilhamento | `_src/og.html?g=<jogo>`, capturada em 1200×630 para `assets/img/og/` |
| Texto das políticas de privacidade | o próprio `<jogo>/privacy.html`, dentro do `<main>` |
| Página do QR code | `sliderbomb/jogar/index.html`, feita à mão |

```
python _src/build.py            # grava as páginas
python _src/build.py --check    # confere se as páginas batem com as fontes
python -m http.server 8123      # abre em http://127.0.0.1:8123
```
