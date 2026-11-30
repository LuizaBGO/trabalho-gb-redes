import numpy as np


def codificar_manchester(bits):
    # Junta cada bit com seu complemento.
    pares = np.column_stack((bits, 1 - bits))
    return pares.ravel()


def modular_bpsk(elementos):
    return np.where(elementos == 0, -1.0, 1.0)


def demodular_bpsk(simbolos):
    return (simbolos >= 0).astype(np.uint8)


def decodificar_manchester(elementos):
    pares = elementos.reshape(-1, 2)
    # Conta os pares 00 e 11 e usa o primeiro valor de cada par como bit recebido.
    pares_invalidos = np.count_nonzero(pares[:, 0] == pares[:, 1])
    return pares[:, 0], pares_invalidos


def codificar_ami(bits):
    niveis = np.zeros(bits.size, dtype=np.int8)
    posicoes_dos_uns = np.flatnonzero(bits)
    niveis[posicoes_dos_uns[::2]] = 1
    niveis[posicoes_dos_uns[1::2]] = -1

    # -1 vira 00, 0 vira 01 e +1 vira 10.
    tabela = np.array([[0, 0], [0, 1], [1, 0]], dtype=np.uint8)
    return tabela[niveis + 1].ravel()


def decodificar_ami(elementos):
    pares = elementos.reshape(-1, 2)
    indices = 2 * pares[:, 0] + pares[:, 1]
    # 11 é inválido. Se aparecer, o receptor assume nível zero.
    tabela = np.array([-1, 0, 1, 0], dtype=np.int8)
    niveis = tabela[indices]
    pares_invalidos = np.count_nonzero(indices == 3)
    return (niveis != 0).astype(np.uint8), pares_invalidos


def modular_qpsk(elementos):
    pares = elementos.reshape(-1, 2)
    parte_real = modular_bpsk(pares[:, 0])
    parte_imaginaria = modular_bpsk(pares[:, 1])
    return (parte_real + 1j * parte_imaginaria) / np.sqrt(2)


def demodular_qpsk(simbolos):
    primeiro_bit = demodular_bpsk(simbolos.real)
    segundo_bit = demodular_bpsk(simbolos.imag)
    return np.column_stack((primeiro_bit, segundo_bit)).ravel()


mensagem = "TESTE DE REDES"
dados_ascii = np.frombuffer(mensagem.encode("ascii"), dtype=np.uint8)
bits_originais = np.unpackbits(dados_ascii)

codificacoes = [
    ("Manchester", codificar_manchester, decodificar_manchester),
    ("AMI bipolar", codificar_ami, decodificar_ami),
]

modulacoes = [
    ("BPSK", modular_bpsk, demodular_bpsk),
    ("QPSK", modular_qpsk, demodular_qpsk),
]

print("Testes de transmissao sem ruido")
print("Mensagem enviada:", mensagem)
print("Bits originais:", bits_originais.size)

for nome_codigo, codificar, decodificar in codificacoes:
    elementos = codificar(bits_originais)

    for nome_modulacao, modular, demodular in modulacoes:
        simbolos_enviados = modular(elementos)
        simbolos_recebidos = simbolos_enviados.copy()

        elementos_recebidos = demodular(simbolos_recebidos)
        bits_recebidos, pares_invalidos = decodificar(elementos_recebidos)

        dados_recebidos = np.packbits(bits_recebidos).tobytes()
        mensagem_recebida = dados_recebidos.decode("ascii", errors="replace")
        erros = np.count_nonzero(bits_originais != bits_recebidos)
        ber = erros / bits_originais.size
        bits_uteis_por_simbolo = bits_originais.size / simbolos_enviados.size

        print()
        print(f"{nome_codigo} + {nome_modulacao}")
        print("Mensagem recebida:", mensagem_recebida)
        print("Bits na entrada do modulador:", elementos.size)
        print("Simbolos transmitidos:", simbolos_enviados.size)
        print("Pares invalidos:", pares_invalidos)
        print("Bits com erro:", erros)
        print(f"BER: {ber:.2%}")
        print(f"Bits uteis por simbolo: {bits_uteis_por_simbolo:.2f}")

import csv

import matplotlib.pyplot as plt


def adicionar_awgn(simbolos, snr_db, gerador):
    potencia_sinal = np.mean(np.abs(simbolos) ** 2)
    snr_linear = 10 ** (snr_db / 10)
    potencia_ruido = potencia_sinal / snr_linear

    if np.iscomplexobj(simbolos):
        # Na QPSK, metade da potência do ruído vai para cada eixo.
        desvio = np.sqrt(potencia_ruido / 2)
        ruido_real = gerador.normal(0, desvio, simbolos.size)
        ruido_imaginario = gerador.normal(0, desvio, simbolos.size)
        ruido = ruido_real + 1j * ruido_imaginario
    else:
        # Na BPSK, o sinal e o ruído estão no eixo real.
        desvio = np.sqrt(potencia_ruido)
        ruido = gerador.normal(0, desvio, simbolos.size)

    return simbolos + ruido


gerador = np.random.default_rng(2026)
total_bits = 200_000
bits_teste = gerador.integers(0, 2, size=total_bits, dtype=np.uint8)
valores_snr = range(-4, 9, 2)

figura, eixo = plt.subplots(figsize=(9, 5.5))

print()
print(f"Testes com AWGN: {total_bits} bits por combinacao e por SNR")
print("Semente aleatoria: 2026")

with open("resultados_ber.csv", "w", newline="", encoding="utf-8") as arquivo:
    tabela = csv.writer(arquivo)
    tabela.writerow([
        "codificacao", "modulacao", "snr_db", "bits_testados",
        "bits_com_erro", "ber", "pares_invalidos",
    ])

    for nome_codigo, codificar, decodificar in codificacoes:
        elementos_teste = codificar(bits_teste)

        for nome_modulacao, modular, demodular in modulacoes:
            nome = f"{nome_codigo} + {nome_modulacao}"
            simbolos_teste = modular(elementos_teste)
            taxas_erro = []

            print()
            print(nome)

            for snr_db in valores_snr:
                sinal_com_ruido = adicionar_awgn(
                    simbolos_teste, snr_db, gerador
                )
                elementos_detectados = demodular(sinal_com_ruido)
                bits_detectados, invalidos = decodificar(elementos_detectados)

                erros = np.count_nonzero(bits_teste != bits_detectados)
                ber = erros / total_bits
                tabela.writerow([
                    nome_codigo, nome_modulacao, snr_db, total_bits,
                    erros, ber, invalidos,
                ])

                # A escala logarítmica não exibe zero. O CSV mantém o valor.
                taxas_erro.append(ber if erros else np.nan)
                print(f"SNR {snr_db:>2} dB | Erros {erros:>6} | BER {ber:.6f}")

            eixo.semilogy(valores_snr, taxas_erro, marker="o", label=nome)

eixo.set_title("Taxa de erro de bits em canal AWGN")
eixo.set_xlabel("SNR por simbolo (dB)")
eixo.set_ylabel("BER (fracao de bits com erro)")
eixo.set_xticks(list(valores_snr))
eixo.grid(True, which="both", alpha=0.3)
eixo.legend()
figura.tight_layout()
figura.savefig("grafico_ber.png", dpi=180)
plt.close(figura)

print()
print("Arquivos gerados: resultados_ber.csv e grafico_ber.png")