# FinDor

Um launcher desktop para Linux, desenvolvido em Python e PySide6, com uma interface minimalista, escura e translúcida.

O FinDor reúne busca de aplicativos, cálculos rápidos e acesso a recursos do sistema em uma única janela.

## ✦ Funcionalidades

- **Busca de aplicativos:** encontra aplicativos instalados por meio dos arquivos `.desktop`.
- **Calculadora integrada:** realiza operações matemáticas sem executar código arbitrário.
- **Acesso rápido:** atalhos para recursos e serviços configurados no launcher.
- **Abertura de pastas:** facilita o acesso a diretórios do sistema.
- **Interface minimalista:** janela sem moldura, visual escuro e transparência.
- **Integração com KDE:** biblioteca C++ opcional para solicitar o efeito de blur ao KWin.
- **Movimentação da janela:** suporte à movimentação nativa da janela no ambiente KDE.

## Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python | Lógica principal da aplicação |
| PySide6 | Interface gráfica |
| Qt 6 | Componentes e renderização da interface |
| C++ | Ponte para integração com o KDE |
| CMake | Compilação da biblioteca de integração |
| KDE Frameworks 6 | Integração com o sistema de janelas |

## Plataforma

O FinDor foi desenvolvido e testado principalmente em:

- Linux
- KDE Plasma
- Kubuntu

A busca de aplicativos e a integração com o KWin são específicas do ambiente Linux/KDE.

## Requisitos

Para executar o FinDor:

- Python 3
- `python3-venv`
- PySide6
- KDE Plasma (recomendado)

Para compilar a integração opcional de blur:

- CMake
- Compilador C++
- Qt 6
- KDE Frameworks 6 — WindowSystem

No Kubuntu, as dependências de desenvolvimento podem ser instaladas com:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip \
    build-essential cmake qt6-base-dev \
    libkf6windowsystem-dev
```

## Instalação

Clone o repositório:

```bash
git clone https://github.com/Biggiefranc/FinDor.git
cd FinDor
```

Execute o instalador:

```bash
chmod +x install.sh
./install.sh
```

O instalador configura um ambiente Python isolado, instala as dependências, copia os arquivos necessários e cria o atalho do FinDor no menu de aplicativos.

A compilação da integração de blur é opcional. Caso as dependências C++ do KDE não estejam disponíveis, o launcher ainda poderá ser instalado sem essa integração.

Para iniciar pelo terminal:

```bash
~/.local/bin/findor
```

## Atalho global

O FinDor pode ser associado a um atalho global do KDE Plasma.

1. Abra as Configurações do Sistema.
2. Acesse a seção de atalhos do teclado.
3. Crie um atalho personalizado do tipo comando ou aplicativo.
4. Defina o nome como `FinDor`.
5. Use o comando:

```bash
/home/SEU_USUARIO/.local/bin/findor
```

6. Configure a combinação desejada, por exemplo, `Alt + Espaço`.

Substitua `SEU_USUARIO` pelo nome da sua pasta pessoal. Se essa combinação já estiver sendo utilizada pelo KDE, altere o atalho conflitante.

## Transparência e blur

A interface utiliza uma janela translúcida com fundo escuro.

O projeto também possui uma integração em C++ que solicita ao KWin o efeito de desfoque. A aparência final depende do compositor, da sessão gráfica e da configuração do KDE Plasma.

Portanto, a transparência pode funcionar mesmo quando o blur não estiver disponível ou não for aplicado pelo compositor.

## Segurança

A calculadora utiliza a árvore sintática abstrata do Python (`ast`) para interpretar expressões matemáticas permitidas.

O FinDor não utiliza `eval()` para executar expressões digitadas na busca.

## Desinstalação

Na pasta do projeto, execute:

```bash
./uninstall.sh
```

O desinstalador remove os arquivos instalados pelo FinDor e seus atalhos, sem apagar a pasta do repositório.

## Estrutura do projeto

```text
FinDor/
├── assets/
│   └── findor.svg
├── main.py
├── blur_bridge.cpp
├── CMakeLists.txt
├── requirements.txt
├── install.sh
├── uninstall.sh
└── README.md
```

## Créditos

**Concepção e direção do projeto:** Samuel França (Biggiefranc).

**Assistência técnica:** ChatGPT, utilizado como apoio na implementação, integração de tecnologias, revisão de código e resolução de problemas durante o desenvolvimento.

O FinDor é um projeto independente, desenvolvido de forma colaborativa com apoio de ferramentas de inteligência artificial.

---

<p align="center">
  <strong>FinDor</strong><br>
  Um acesso mais simples ao seu ambiente Linux.
</p>
