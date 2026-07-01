# IL-Sim: Simulador de CLP (Estufa Automatizada)

**Desenvolvido por:** Gabriel Afonso e Guilherme Augusto

O projeto desenvolvido consiste na criação de um ambiente de simulação para um Controlador Lógico Programável (CLP), possibilitando a programação e a operação de entradas e saídas de forma interativa. Para garantir a originalidade e a aplicabilidade prática, a interface interativa (I/O) foi modelada com base no controle de uma **Estufa Automatizada**, permitindo a simulação visual de sensores de umidade e temperatura, além de atuadores como bombas e exaustores.

Inspirado no funcionamento de CLPs convencionais, o simulador apresenta funcionalidades complexas como temporizadores, contadores e memórias auxiliares, além de um ciclo de varredura fiel ao de um CLP industrial real.

![image](screenshot.png)

# Entradas e Saídas Disponíveis

- Entradas: `I0` até `I3` (Solo Seco, Temperatura Alta, Emergência, Sensor de Passagem)
- Saídas: `O0` até `O2` (Bomba de Irrigação, Exaustor/Ventilador, Alarme)
- Memórias auxiliares: `M0` até `M31`
- Temporizadores: `T0` até `T31`
- Contadores: `C0` até `C31`

# Operações Disponíveis da Lista de Instruções

- **LD:** Carrega um valor para o acumulador.
- **AND:** Função booleana AND entre o operando indicado e o valor do acumulador.
- **OR:** Função booleana OR entre o operando indicado e o valor do acumulador.
- **NOT:** Inverte o valor do operando indicado (usado como `AND NOT` ou `OR NOT`).
- **OUT:** Armazena o conteúdo do acumulador no local especificado.
- **TON:** Temporizador ON Delay (ativa após um intervalo de tempo definido).
- **TOF:** Temporizador OFF Delay (desativa após um intervalo de tempo definido).
- **CTU:** Contador crescente (progressivo).
- **CTD:** Contador decrescente (regressivo).
- **RES:** Reseta o acumulado e o status de um temporizador ou contador.

# Funcionalidades do Simulador

- NÃO (NOT)
- OU (OR)
- E (AND)

# Memórias Booleanas Locais

Disponíveis 32 memórias booleanas (`M0` a `M31`), utilizadas para selos, travas e flags de controle.

# Temporizadores

- Temporizadores com base de tempo em 0,1s, num total de 32 (`T0` a `T31`).
- ON DELAY (`TON`): retardo na ativação.
- OFF DELAY (`TOF`): retardo na desativação.

# Contadores

- 32 contadores disponíveis (`C0` a `C31`).
- Progressivo (`CTU`) e Regressivo (`CTD`).
- Reset manual através da instrução `RES`.

# Ciclo de Varredura

Simula o ciclo padrão de operação de um CLP, implementado através do método `.after(100)` do Tkinter, garantindo uma base de tempo exata de 0,1 segundos (100ms) sem travar a interface gráfica. As etapas são:

- Inicialização do sistema.
- Leitura das entradas físicas e armazenamento na memória imagem (`I`).
- Processamento do programa do usuário e atualização da memória imagem de saída (`O`, `M`, `T`, `C`).
- Atualização das saídas físicas (cores dos painéis da interface).
- Repetição do ciclo.

# Modos de Operação

- **PROGRAM:** Permite a edição do programa lógico, congelando o processamento e liberando o editor.
- **STOP:** Interrompe o programa lógico e zera todas as saídas físicas por segurança.
- **RUN:** Executa o programa lógico criado pelo usuário em ciclo contínuo.

# Armazenamento e Carregamento de Programas

Possibilidade de salvar e carregar programas escritos previamente, através de arquivos de texto (`.txt`).

# Linguagem de Programação

O simulador utiliza a Lista de Instruções (IL) para a lógica do CLP, uma das linguagens padronizadas pela norma IEC 61131-3.

# Exemplos de Uso

Foram desenvolvidos seis programas de exemplo para demonstrar o uso do simulador, cobrindo operações lógicas, temporizadores, contadores e suas combinações:

- `exemplo1_basico.txt`: Controle de exaustão com selo de memória.
- `exemplo2_temporizador.txt`: Controle de irrigação com delay para confirmação de sensor.
- `exemplo3_contador.txt`: Sistema de contagem de lotes e acionamento de alarme.
- `exemplo4_protecao.txt`: Trava de segurança por tempo excessivo de acionamento.
- `exemplo5_autolimpeza.txt`: Ciclo automático de limpeza após finalização de lote.
- `exemplo6_completo.txt`: Combinação de todos os recursos do simulador.

# Tecnologia Utilizada

O projeto foi implementado em Python, utilizando a biblioteca gráfica nativa Tkinter — sem dependências externas.

# Interface e Referências

A interface interativa permite a manipulação simples de entradas e saídas, simulando sensores e atuadores de uma estufa automatizada. O projeto teve como referência o LogixPro, adaptando sua lógica ao formato de Lista de Instruções, com uma Data Table exibindo em tempo real o estado de todas as variáveis do sistema.

# Como Utilizar

1. Execute o arquivo `main.py` (requer Python 3.x com Tkinter).
2. O simulador iniciará no modo **PROGRAM**.
3. Digite o código em Lista de Instruções na caixa de texto à esquerda, ou use o botão "Carregar" para abrir um dos arquivos de exemplo `.txt`.
4. Clique em **RUN** para iniciar a simulação.
5. Interaja com os botões "Entradas (Sensores)" no painel central para simular as condições da estufa.
6. Observe os resultados nos indicadores de "Saídas (Atuadores)" e acompanhe o estado em tempo real de todas as variáveis na **Data Table**, à direita.