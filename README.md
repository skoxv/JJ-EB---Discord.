# JJ/Flexões — automador client-side para Discord

Mesma engine do `JJFlexoes.lua` e do bot de Discord anterior (modos JJ / FLEXÕES /
ALTERNAR, começar de, parar em → pausa automática), mas desta vez sem bot nem token:
é um programa que corre no teu computador, traz o Discord para a frente, cola a
mensagem e carrega Enter — uma de cada vez, com o mesmo delay configurável.

## Antes de começar

Isto não usa a API do Discord. Funciona ao nível do sistema operativo: ativa a janela
do Discord e envia Ctrl+V / Enter, exatamente como tu farias à mão. Por isso:

- **O Discord (app de computador) tem de estar aberto**, com o canal certo já aberto
  e a caixa de mensagem já clicada pelo menos uma vez antes de carregares em INICIAR.
- Enquanto isto corre, **não uses o teclado nem o rato** para outra coisa — vai
  interferir com o que está a ser colado. Painel de controlo fica sempre por cima
  (`topmost`), mas os cliques nele não atrapalham o envio, porque cada envio reativa
  a janela do Discord antes de colar.
- `pyautogui.FAILSAFE` está ligado: se precisares de travar tudo depressa, atira o
  rato para o canto superior esquerdo do ecrã.

## Instalar

1. Python 3.9+ instalado.
2. No Windows e no Linux, garante que o Discord é a *app de computador*, não só o
   separador do browser (a automação procura uma janela, não um separador).
3. **Linux apenas:** instala o `wmctrl` (ex.: `sudo apt install wmctrl`) — é usado
   para encontrar e ativar a janela do Discord.
4. **macOS:** nada extra a instalar; usa o AppleScript já incluído no sistema.
5. Dentro da pasta `jj_client_desktop`:
   ```
   pip install -r requirements.txt
   ```

## Correr

```
python app.py
```

Abre um pequeno painel (mesmo estilo do painel do Roblox):

1. Clica uma vez na caixa de mensagens do Discord, no canal onde queres escrever.
2. No painel: define "Começar de", "Parar em" (opcional), o Delay, e o Modo.
3. Clica **INICIAR**. O painel vai ativar o Discord e começar a colar os números,
   um de cada vez, ao ritmo do delay.
4. **PAUSAR** pausa sem perder o lugar; clicar **INICIAR** outra vez (agora com o
   texto "PARAR") para e repõe para o número de início.

## Porquê Python e não outra linguagem

Isto precisa de três coisas que só existem fora do browser/executor: ativar uma
janela do sistema operativo, copiar para o clipboard do sistema, e simular teclas.
Python tem bibliotecas maduras e bem mantidas para as três (`pygetwindow`/AppleScript/
`wmctrl`, `pyperclip`, `pyautogui`), e é a escolha mais direta para automação de
ambiente de trabalho multiplataforma.

## Limitações a confirmar no teu ambiente

- **Deteção da janela do Discord** procura uma janela cujo título contenha "discord"
  (Windows/Linux) ou usa AppleScript a dizer à app "Discord" para se ativar (macOS).
  Isto não foi testado contra o teu Discord/SO específico — se a app de computador
  tiver um título diferente, ou se usares só o Discord no browser, a deteção falha e
  o painel avisa "(janela do Discord não encontrada)", mas continua a colar no que
  estiver em foco nesse momento.
- Colar+Enter demasiado depressa esbarra no limite do próprio Discord do lado dele
  ("estás a enviar mensagens demasiado depressa"), por isso o delay mínimo no slider
  é 1.0s — mais rápido que isso não vai realmente sair mais rápido, só vai ficar em
  fila do lado do Discord.
