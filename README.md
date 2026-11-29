# mint-win11-cinnamon

Visual **Windows 11** no **Linux Mint Cinnamon**. O instalador coloca **tudo**: ícones bloom, Papirus, cursor, tema, pastas, tamanhos do painel, menu, wallpaper e tela de login.

Feito para quem não manja de Linux — pede a senha uma vez e resolve o resto.

## Como fica

Desktop depois de instalar:

![Desktop Linux Mint com visual Windows 11](github/visual_1.png)

Tela para escolher os programas. Marque o que deseja instalar — o sistema baixa, instala e já deixa o ícone na barra:

![Janela Escolher programas](github/visual_2.png)

## Instalar

### Pelo GitHub (mais fácil)

1. Abra https://github.com/neves-douglas/mint-win11-cinnamon
2. Botão verde **Code** → **Download ZIP**
3. Extraia o ZIP
4. Abra a pasta e dê dois cliques em **Instalar.desktop**
5. Escolha **Executar no terminal**
6. Digite a senha do computador (não mostra asterisco, é normal)
7. No final o instalador tenta recarregar o Cinnamon sozinho. Se a tela não mudar: **Alt+F2**, digite `r`, Enter
8. Abre a janela **Escolher programas**. Marque o que quiser e clique **Instalar e fixar na barra** (pede a senha de novo se precisar baixar algo)

### Pelo terminal

```bash
git clone https://github.com/neves-douglas/mint-win11-cinnamon.git
cd mint-win11-cinnamon
chmod +x install.sh
./install.sh
```

Na primeira vez precisa de **internet**. O script instala sozinho o pacote `deepin-icon-theme` (ícones **bloom**, ~31 MB) mais Papirus, cursor Yaru e fontes Ubuntu.

## O que o `./install.sh` instala

| Item | Como entra |
| --- | --- |
| Ícones **bloom** (Chrome, Steam, apps Deepin) | `sudo apt install deepin-icon-theme` (se o apt falhar, baixa o .deb) |
| Papirus (base dos ícones) | `papirus-icon-theme` |
| Cursor | `yaru-theme-icon` |
| Fonte Ubuntu 10 | `fonts-ubuntu` (já vem no Mint) |
| Tema das janelas `Win11-round-Dark` | copiado para `~/.themes` |
| Pastas amarelas Win11, lixeira, Explorer | overlay em `~/.local/share/icons` |
| Painel (barra) 60px, ícones 38px, applets iguais | gsettings + config do Cinnamon |
| Menu Iniciar (ícone Windows 38px) | config do Cinnamon + SVG incluso |
| Som da barra (saídas HDMI/fone, volume por app) | applet **Modern Sound** (no lugar do volume padrão) |
| Janelas novas no **centro** da tela | `org.cinnamon.muffin placement-mode center` |
| **Win+L** trava a tela (e Ctrl+Alt+L) | atalho do Cinnamon |
| Sidebar do Nemo escura | `~/.config/gtk-3.0/gtk.css` |
| Wallpaper Win11 dark | `~/Imagens/wallpapper/` |
| Tela de login | slick-greeter (use `--no-greeter` se não quiser) |
| Programas (Chrome, Steam, OBS, etc.) | janela **Escolher programas** no final (`Programas.desktop`) |

A **barra** (tamanho, posição, menu, relógio, som moderno, rede) vai igual. No final cada um marca os programas que quer; o instalador baixa, instala e já pinna na barra. Nemo, Terminal e Configurações ficam sempre.

```bash
./install.sh --douglas-pins   # mesma barra de apps da máquina original
./install.sh --no-greeter     # não mexe na tela de login
./install.sh --no-apps        # não abre a janela de programas
```

## Tamanhos

| Peça | Valor |
| --- | --- |
| Altura do painel | 60 px |
| Ícones da lista de janelas (centro) | 38 px |
| Ícones da bandeja (direita) | 22 px |
| Ícone do menu Iniciar | 38 px |
| Fonte | Ubuntu 10 |
| Sidebar do Nemo | 220 px |

## Se algo não mudou

1. Alt+F2 → `r` → Enter (ou saia da sessão)
2. Temas: Aplicativos / Desktop / Janelas = `Win11-round-Dark`, ícones = `bloom`, cursor = `Yaru`
3. Ícone velho na barra: tira o app e pinna de novo

Arquivos GTK antigos ficam como `*.bak-mint-win11`.

## Créditos

[ATTRIBUTIONS.md](ATTRIBUTIONS.md) — vinceliuice (GTK), yeyushengfan258 (pastas), Deepin bloom, Papirus, hus201 (Modern Sound). Wallpaper stock da Microsoft; podem trocar a imagem depois.
