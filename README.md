# Simulação de transmissão digital em canal AWGN

**Luiza Birck — Redes de Computadores**

## Vídeo de demonstração

[Abrir o vídeo de demonstração (1 min 48 s)](./Demonstracao_Redes_Luiza_Birck.mp4)

## Objetivo

Implementei um simulador em Python para acompanhar a transmissão de uma mensagem digital do transmissor ao receptor. Testei Manchester e AMI bipolar com BPSK e QPSK, formando quatro combinações, e medi a taxa de erro de bits (BER) em diferentes níveis de SNR.

## Como o programa funciona

1. O transmissor converte a frase `TESTE DE REDES` em 112 bits, usando 8 bits por caractere ASCII.
2. Na codificação Manchester, cada bit vira um par. Usei `0 → 01` e `1 → 10`. No AMI bipolar, o zero fica no nível 0 e os uns alternam entre +1 e −1. Para entregar esses níveis aos moduladores binários, representei −1 por `00`, 0 por `01` e +1 por `10`.
3. A BPSK mapeia um bit de entrada por símbolo. A QPSK mapeia dois, usando os eixos real e imaginário. Os símbolos têm potência média unitária no modelo.
4. No primeiro teste, o canal entrega os símbolos sem alteração. No segundo, o canal adiciona ruído gaussiano branco aditivo (AWGN). A SNR é a razão entre a potência média dos símbolos e a potência total do ruído no modelo. Na QPSK, a potência do ruído é dividida igualmente entre os dois eixos.
5. O receptor demodula os símbolos e decodifica os pares. No Manchester, recupera o bit pelo primeiro elemento do par e conta os pares `00` e `11` como inválidos. No AMI, o par `11` é inválido e o receptor assume nível zero nesse caso. Para calcular a BER, comparei os bits recuperados depois da decodificação com os bits originais e dividi o número de bits diferentes pelo total de bits originais.

## Como executar

Usei Python 3.13.7, NumPy 2.5.5 e Matplotlib 3.11.2. No Prompt de Comando do Windows, abra a pasta do projeto e execute os comandos abaixo.

```bat
py -m pip install -r requirements.txt
py transmissao.py > teste_ber_com_ruido.txt
```

O segundo comando salva a saída do programa em `teste_ber_com_ruido.txt`. O programa também gera `resultados_ber.csv` e `grafico_ber.png` na pasta atual. A semente 2026 permite repetir o experimento. Usei 200.000 bits aleatórios por combinação e por nível de SNR, de −4 a 8 dB, em passos de 2 dB.

## Resultados

Sem ruído, as quatro combinações recuperaram a frase original com BER de 0%. Com AWGN, a BER caiu de cerca de 26% a −4 dB para cerca de 0,6% a 8 dB. Em Manchester + BPSK, por exemplo, a quantidade de erros caiu de 52.730 para 1.262 entre esses dois pontos.

![Gráfico da BER em função da SNR](grafico_ber.png)

As curvas ficaram próximas nas condições testadas. O resultado depende do mapeamento dos níveis AMI, das regras do receptor e da referência de SNR adotada. No receptor Manchester, por exemplo, o segundo elemento do par ajuda a identificar pares inválidos, e o primeiro é usado para decidir o valor do bit.

No meu simulador, tanto Manchester quanto AMI entregaram dois bits ao modulador para cada bit da mensagem original. Com isso, a BPSK carregou 0,5 bit útil por símbolo e a QPSK carregou 1 bit útil por símbolo. À mesma taxa de símbolos, a QPSK transmite o dobro de bits da mensagem. Para comparar em bit/s/Hz, também seria preciso conhecer a largura de banda ocupada.

## Arquivos

- `transmissao.py` — código do simulador.
- `requirements.txt` — dependências usadas para executar o projeto.
- `teste_quatro_combinacoes_sem_ruido.txt` — validação com a frase ASCII.
- `teste_ber_com_ruido.txt` — log da execução com AWGN.
- `resultados_ber.csv` — as 28 medições da simulação.
- `grafico_ber.png` — gráfico das quatro combinações.
