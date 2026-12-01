import math
from itertools import permutations

import streamlit as st

st.set_page_config(page_title="Ocupação de Contêiner", page_icon="📦")

# Medidas internas aproximadas (em cm) e carga máxima aproximada (em kg).
# São valores típicos de mercado. Confirme sempre com o armador.
CONTEINERES = {
    "20 pés": {
        "comprimento": 589.8,
        "largura": 235.2,
        "altura": 239.3,
        "peso_max": 28000,
    },
    "40 pés": {
        "comprimento": 1203.2,
        "largura": 235.2,
        "altura": 239.3,
        "peso_max": 26500,
    },
    "40 pés High Cube": {
        "comprimento": 1203.2,
        "largura": 235.2,
        "altura": 269.8,
        "peso_max": 26500,
    },
}


def br(valor, casas=0):
    """Formata número no padrão brasileiro (1.234,56)."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def caixas_por_espaco(cont, x, y, z, pode_virar):
    """Quantas caixas cabem pelo espaço, testando as posições possíveis."""
    if pode_virar:
        posicoes = set(permutations((x, y, z)))
    else:
        posicoes = {(x, y, z), (y, x, z)}
    melhor = 0
    for p, q, r in posicoes:
        total = (
            math.floor(cont["comprimento"] / p)
            * math.floor(cont["largura"] / q)
            * math.floor(cont["altura"] / r)
        )
        melhor = max(melhor, total)
    return melhor


st.title("📦 Ocupação de Contêiner")
st.caption(
    "Estimativa de quantas caixas cabem em contêiner de 20 pés, "
    "40 pés e 40 pés High Cube."
)

c1, c2, c3 = st.columns(3)
comp = c1.number_input("Comprimento (cm)", min_value=1.0, value=50.0, step=1.0)
larg = c2.number_input("Largura (cm)", min_value=1.0, value=40.0, step=1.0)
alt = c3.number_input("Altura (cm)", min_value=1.0, value=30.0, step=1.0)
peso = st.number_input("Peso de cada caixa (kg)", min_value=0.1, value=10.0, step=0.5)
qtd = st.number_input("Quantidade de caixas", min_value=1, value=500, step=1)
pode_virar = st.checkbox(
    "Posso deitar ou virar a caixa em qualquer posição", value=False
)

volume_caixa = comp * larg * alt / 1_000_000  # em m³
volume_total = volume_caixa * qtd
peso_total = peso * qtd

st.subheader("Resumo da carga")
m1, m2 = st.columns(2)
m1.metric("Volume total", f"{br(volume_total, 2)} m³")
m2.metric("Peso total", f"{br(peso_total)} kg")

linhas = []
opcoes = []
for nome, cont in CONTEINERES.items():
    por_espaco = caixas_por_espaco(cont, comp, larg, alt, pode_virar)
    por_peso = math.floor(cont["peso_max"] / peso)
    cabem = min(por_espaco, por_peso)

    if cabem == 0:
        motivo = "Não cabe (medidas)" if por_espaco == 0 else "Não cabe (peso)"
        linhas.append(
            {
                "Contêiner": nome,
                "Cabem por contêiner": 0,
                "Limite": motivo,
                "Contêineres necessários": "-",
                "Uso do volume": "-",
                "Uso do peso": "-",
            }
        )
        continue

    limite = "Espaço" if por_espaco <= por_peso else "Peso"
    necessarios = math.ceil(qtd / cabem)
    vol_cont = cont["comprimento"] * cont["largura"] * cont["altura"] / 1_000_000
    uso_vol = volume_total / (necessarios * vol_cont) * 100
    uso_peso = peso_total / (necessarios * cont["peso_max"]) * 100

    linhas.append(
        {
            "Contêiner": nome,
            "Cabem por contêiner": cabem,
            "Limite": limite,
            "Contêineres necessários": necessarios,
            "Uso do volume": f"{uso_vol:.0f}%",
            "Uso do peso": f"{uso_peso:.0f}%",
        }
    )
    opcoes.append((necessarios, vol_cont, nome))

st.subheader("Resultado por contêiner")
st.dataframe(linhas, hide_index=True)
st.caption(
    "Uso do volume = volume das caixas dividido pelo volume interno do(s) "
    "contêiner(es). Fica abaixo de 100% porque sempre sobra espaço entre as caixas."
)

if opcoes:
    melhor = min(opcoes)
    st.success(f"Menor número de contêineres: {melhor[0]} × {melhor[2]}.")
else:
    st.error("Essa caixa não cabe em nenhum dos contêineres. Confira as medidas e o peso.")

if volume_total < 15:
    st.info(
        "Carga pequena (menos de uns 15 m³): vale cotar também LCL "
        "(carga fracionada). É uma regra prática, confirme com cotações reais."
    )

st.divider()
st.caption(
    "Estimativa por camadas, sem paletes e sem folgas de amarração. "
    "Medidas e cargas máximas são valores típicos e variam conforme o armador. "
    "Não substitui um plano de carga."
  )
