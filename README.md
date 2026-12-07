# Raycast Glass

Launcher desktop em Python + PySide6, pensado para KDE Plasma/Kubuntu. Inclui busca de aplicativos instalados via arquivos `.desktop`, comandos rápidos, calculadora segura, busca Google e abertura de pastas.

## Plataforma principal

- Linux com KDE Plasma (recomendado).
- Também pode ser executado no macOS para desenvolvimento, mas a detecção de aplicativos Linux e o blur KWin são específicos do Linux/KDE.

## Instalar no Kubuntu

Abra o terminal na pasta extraída e execute:

```bash
chmod +x install.sh
./install.sh
```

Depois procure **Raycast Glass** no menu de aplicativos.

Para executar diretamente:

```bash
~/.local/bin/raycast-glass
```

## Atalho global Alt + Espaço no KDE Plasma

O aplicativo instalado é um programa normal; o atalho global é configurado pelo KDE:

1. Abra **Configurações do Sistema**.
2. Entre em **Teclado → Atalhos → Atalhos personalizados** (o nome pode variar entre versões do Plasma).
3. Crie um novo atalho do tipo **Comando/URL**.
4. Nome: `Raycast Glass`.
5. Comando: `~/.local/bin/raycast-glass`.
6. Na aba de gatilho, pressione `Alt + Espaço` e aplique.

Se `Alt + Espaço` já abrir o menu da janela do KDE, remova ou altere esse atalho conflitante antes de atribuí-lo ao Raycast.

## Blur do KDE

O aplicativo usa uma janela translúcida com fundo escuro. O desfoque real do que está atrás é responsabilidade do compositor do KDE, não do PySide6:

1. Abra **Configurações do Sistema → Gerenciamento de Janelas → Efeitos da Área de Trabalho**.
2. Ative **Desfoque (Blur)**, se disponível.
3. Confirme que os efeitos do compositor estão ativos.
4. Em uma sessão X11, o KWin pode aplicar o efeito de desfoque conforme a configuração do sistema. Em Wayland, o comportamento depende das regras e suporte da versão do Plasma.

Se o painel parecer transparente demais, aumente o alfa do fundo em `main.py`, na linha `BG = QColor(24, 21, 34, 238)`. O último número é a opacidade: 238 é quase opaco; 255 é totalmente opaco.

## Iniciar automaticamente

O instalador cria uma entrada de autostart. Para desativar, remova:

```bash
rm ~/.config/autostart/raycast-glass.desktop
```

## Desinstalar

Na pasta do projeto:

```bash
./uninstall.sh
```

## Limitações honestas da versão

- O atalho global é registrado nas configurações do KDE, não por um hook global dentro do Python.
- O blur é fornecido pelo compositor do sistema. O aplicativo não consegue forçar o mesmo blur nativo do Spotlight em todos os sistemas.
- A busca de aplicativos Linux lê arquivos `.desktop`; aplicativos portáteis/AppImage sem integração no menu podem não aparecer.
- A versão não executa comandos arbitrários digitados na busca, por segurança.
