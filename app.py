import math
from itertools import permutations

import streamlit as st

st.set_page_config(
    page_title="Ocupação de Contêiner",
    page_icon="📦",
    layout="centered",
)

# ------------------------------------------------------------------
# DADOS FIXOS
# Medidas internas aproximadas (em cm) e carga máxima aproximada (em kg).
# São valores típicos de mercado. Confirme sempre com o armador.
# ------------------------------------------------------------------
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

# ------------------------------------------------------------------
# VISUAL (cores, fontes, botões, cartões)
# Azul-marinho como cor principal, cantos arredondados, alvos de toque
# grandes e cores que funcionam no modo claro e no escuro.
# ------------------------------------------------------------------
ESTILO = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp li {
    font-family: 'Inter', 'Source Sans 3', sans-serif;
}

.block-container, [data-testid="stMainBlockContainer"] {
    padding-top: 5rem;
    padding-bottom: 6rem;
}

.stApp h1 {
    font-size: 1.45rem !important;
    font-weight: 800 !important;
    line-height: 1.2 !important;
    letter-spacing: -0.02em;
    padding: 0.2rem 0 0.3rem 0 !important;
}

.stApp h2, .stApp h3 {
    font-size: 1.1rem !important;
    font-weight: 700 !important;
    padding-top: 0.6rem !important;
}

.app-sub {
    opacity: 0.75;
    font-size: 0.95rem;
    margin-bottom: 1rem;
}

[data-testid="stForm"] {
    border-radius: 16px;
    border: 1px solid rgba(128, 128, 128, 0.3);
    padding: 1rem;
}

/* Medidas lado a lado, mesmo no celular */
[data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 0.5rem !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
[data-testid="stHorizontalBlock"] > [data-testid="column"] {
    min-width: 0 !important;
    flex: 1 1 0 !important;
    width: auto !important;
}

[data-testid="stNumberInput"] input {
    font-size: 1.05rem;
    font-weight: 600;
}
[data-testid="stNumberInputStepUp"],
[data-testid="stNumberInputStepDown"] {
    display: none;
}

/* Botão principal grande, largura total */
[data-testid="stFormSubmitButton"] {
    width: 100%;
}
button[kind="primary"],
button[kind="primaryFormSubmit"],
[data-testid^="stBaseButton-primary"] {
    width: 100%;
    min-height: 3.2rem;
    background-color: #0F4C81;
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    font-size: 1.05rem;
}
button[kind="primary"]:hover,
button[kind="primaryFormSubmit"]:hover,
[data-testid^="stBaseButton-primary"]:hover {
    background-color: #0C3D68;
    color: #FFFFFF;
    border: none;
}

/* Etiquetas com o resumo da carga */
.chips {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin: 0.5rem 0 1rem 0;
}
.chip {
    background: rgba(15, 76, 129, 0.10);
    border: 1px solid rgba(15, 76, 129, 0.30);
    border-radius: 999px;
    padding: 0.35rem 0.75rem;
    font-size: 0.85rem;
    font-weight: 600;
}

/* Cartão de destaque com a melhor opção */
.hero {
    background: #0F4C81;
    color: #FFFFFF;
    border-radius: 16px;
    padding: 1rem 1.1rem;
    margin: 0.5rem 0 1rem 0;
}
.hero small {
    display: block;
    opacity: 0.85;
    font-weight: 500;
    font-size: 0.85rem;
}
.hero .big {
    font-size: 1.7rem;
    font-weight: 800;
    line-height: 1.25;
    margin: 0.15rem 0;
}

.num {
    font-size: 1.7rem;
    font-weight: 800;
    line-height: 1.2;
}
.num span {
    font-size: 0.9rem;
    font-weight: 500;
    opacity: 0.7;
}
</style>
"""
st.markdown(ESTILO, unsafe_allow_html=True)


# ------------------------------------------------------------------
# FUNÇÕES DE CÁLCULO
# ------------------------------------------------------------------
def br(valor, casas=0):
    """Formata número no padrão brasileiro (1.234,56)."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def num(valor):
    """Número sem casas inúteis (50 em vez de 50,00)."""
    return br(valor, 2).rstrip("0").rstrip(",")


def plural(n, singular, plural_):
    return singular if n == 1 else plural_


def botao_calcular():
    """Botão principal. Tenta largura total e cai para o padrão se a versão não aceitar."""
    for extra in ({"width": "stretch"}, {"use_container_width": True}, {}):
        try:
            return st.form_submit_button("Calcular ocupação", type="primary", **extra)
        except TypeError:
            continue


def mostrar_codigo(texto):
    """Mostra o resumo com quebra de linha, se a versão permitir."""
    try:
        st.code(texto, language=None, wrap_lines=True)
    except TypeError:
        st.code(texto, language=None)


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


def calcular_opcoes(comp, larg, alt, peso, qtd, pode_virar):
    """Calcula o resultado para cada tipo de contêiner."""
    volume_total = comp * larg * alt / 1_000_000 * qtd
    peso_total = peso * qtd
    resultados = []
    for nome, cont in CONTEINERES.items():
        por_espaco = caixas_por_espaco(cont, comp, larg, alt, pode_virar)
        por_peso = math.floor(cont["peso_max"] / peso)
        cabem = min(por_espaco, por_peso)

        if cabem == 0:
            if por_espaco == 0:
                motivo = "a caixa não cabe pelas medidas"
            else:
                motivo = "a caixa é mais pesada que a carga máxima"
            resultados.append({"nome": nome, "ok": False, "motivo": motivo})
            continue

        necessarios = math.ceil(qtd / cabem)
        vol_cont = cont["comprimento"] * cont["largura"] * cont["altura"] / 1_000_000
        resultados.append(
            {
                "nome": nome,
                "ok": True,
                "cabem": cabem,
                "limite": "espaço" if por_espaco <= por_peso else "peso",
                "necessarios": necessarios,
                "vol_cont": vol_cont,
                "uso_vol": volume_total / (necessarios * vol_cont),
                "uso_peso": peso_total / (necessarios * cont["peso_max"]),
            }
        )
    return resultados, volume_total, peso_total


# ===== TELA =====
st.title("📦 Ocupação de Contêiner")
st.markdown(
    '<div class="app-sub">Descubra quantos contêineres a sua carga precisa. '
    "Os valores abaixo são um exemplo: troque pelos da sua carga e toque em "
    "Calcular.</div>",
    unsafe_allow_html=True,
)

with st.form("calculadora"):
    st.markdown("**Medidas de cada caixa (em cm)**")
    c1, c2, c3 = st.columns(3)
    with c1:
        comp = st.number_input("Comp.", min_value=1.0, value=50.0, step=1.0)
    with c2:
        larg = st.number_input("Larg.", min_value=1.0, value=40.0, step=1.0)
    with c3:
        alt = st.number_input("Alt.", min_value=1.0, value=30.0, step=1.0)

    st.markdown("**Peso e quantidade**")
    p1, p2 = st.columns(2)
    with p1:
        peso = st.number_input("Peso por caixa (kg)", min_value=0.1, value=10.0, step=0.5)
    with p2:
        qtd = st.number_input("Quantas caixas", min_value=1, value=500, step=1)

    pode_virar = st.checkbox(
        "Posso deitar ou virar a caixa",
        value=False,
        help="Marque só se a carga aguenta ficar deitada. "
        "Caixas com a indicação 'este lado para cima' não podem ser viradas.",
    )
    botao_calcular()

resultados, volume_total, peso_total = calcular_opcoes(
    comp, larg, alt, peso, qtd, pode_virar
)

# Etiquetas com o resumo da carga
st.markdown(
    '<div class="chips">'
    f'<span class="chip">{br(qtd)} {plural(qtd, "caixa", "caixas")}</span>'
    f'<span class="chip">{br(volume_total, 2)} m³</span>'
    f'<span class="chip">{br(peso_total)} kg</span>'
    "</div>",
    unsafe_allow_html=True,
)

# Cartão de destaque
validos = [r for r in resultados if r["ok"]]
melhor = None
if validos:
    melhor = min(validos, key=lambda r: (r["necessarios"], r["vol_cont"]))
    st.markdown(
        '<div class="hero">'
        "<small>Melhor opção: menos contêineres (se empatar, o menor)</small>"
        f'<div class="big">{melhor["necessarios"]} × {melhor["nome"]}</div>'
        f"<small>Ocupa {melhor['uso_vol'] * 100:.0f}% do volume e "
        f"{melhor['uso_peso'] * 100:.0f}% da carga máxima"
        f"{' (média)' if melhor['necessarios'] > 1 else ''}</small>"
        "</div>",
        unsafe_allow_html=True,
    )
else:
    st.error(
        "Essa caixa não serve em nenhum dos contêineres. "
        "Confira as medidas e o peso."
    )

# Um cartão por tipo de contêiner
st.subheader("Resultado por contêiner")
for r in resultados:
    with st.container(border=True):
        if not r["ok"]:
            st.markdown(f"**{r['nome']}**")
            st.write(f"Não serve: {r['motivo']}.")
            continue
        selo = "  ✅ Melhor opção" if r is melhor else ""
        st.markdown(f"**{r['nome']}**{selo}")
        st.markdown(
            f'<div class="num">{br(r["cabem"])} '
            f'<span>{plural(r["cabem"], "caixa", "caixas")} por contêiner</span></div>',
            unsafe_allow_html=True,
        )
        n = r["necessarios"]
        st.markdown(
            f"**{n} {plural(n, 'contêiner', 'contêineres')}** "
            f"{plural(n, 'necessário', 'necessários')}"
        )
        st.caption(f"O que limita a carga: {r['limite']}")
        media = " (média)" if n > 1 else ""
        st.progress(
            min(r["uso_vol"], 1.0),
            text=f"Volume: {r['uso_vol'] * 100:.0f}% ocupado{media}",
        )
        st.progress(
            min(r["uso_peso"], 1.0),
            text=f"Peso: {r['uso_peso'] * 100:.0f}% da carga máxima{media}",
        )

if volume_total < 15:
    st.info(
        "Carga pequena (menos de uns 15 m³): vale cotar também LCL "
        "(carga fracionada). É uma regra prática, confirme com cotações reais."
    )

# Resumo pronto para copiar e colar
linhas_txt = [
    "Ocupação de contêiner (estimativa)",
    f"Carga: {br(qtd)} {plural(qtd, 'caixa', 'caixas')} de "
    f"{num(comp)} x {num(larg)} x {num(alt)} cm, "
    f"{num(peso)} kg cada",
    f"Volume total: {br(volume_total, 2)} m³ | Peso total: {br(peso_total)} kg",
]
for r in resultados:
    if r["ok"]:
        n = r["necessarios"]
        linhas_txt.append(
            f"{r['nome']}: {n} {plural(n, 'contêiner', 'contêineres')} "
            f"({br(r['cabem'])} caixas por contêiner)"
        )
    else:
        linhas_txt.append(f"{r['nome']}: não serve")
if melhor:
    linhas_txt.append(f"Melhor opção: {melhor['necessarios']} x {melhor['nome']}")
linhas_txt.append("Estimativa por camadas. Confirme com o armador.")

with st.expander("Resumo para enviar (WhatsApp ou e-mail)"):
    mostrar_codigo("\n".join(linhas_txt))

with st.expander("Medidas usadas e premissas"):
    for nome, cont in CONTEINERES.items():
        st.markdown(
            f"- **{nome}**: {br(cont['comprimento'], 1)} × {br(cont['largura'], 1)} "
            f"× {br(cont['altura'], 1)} cm (internos), carga máxima de "
            f"{br(cont['peso_max'])} kg"
        )
    st.write(
        "A conta enche o contêiner em camadas, sem paletes e sem folga de "
        "amarração. Medidas e cargas máximas são valores típicos e variam "
        "conforme o armador. Quando são necessários vários contêineres, as "
        "barras mostram a média entre eles."
    )

st.caption("Estimativa de apoio. Não substitui um plano de carga.")
