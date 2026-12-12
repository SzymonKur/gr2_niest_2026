import streamlit as st
from magazyn import (
    generuj_towary,
    przyjecie,
    wydanie,
    towary_do_uzupelnienia,
    inwentaryzacja,
    usun_zerowe_pozycje,
    podsumowanie_magazynu,
)

st.set_page_config(page_title="Magazyn Spożywczy", page_icon="📦")
st.title("Magazyn spożywczy – Etap 1")
st.caption("Dane przechowywane wyłącznie w pamięci sesji (st.session_state).")

# Generowanie danych tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Statystyki
stats = podsumowanie_magazynu(st.session_state["towary"])
c1, c2, c3 = st.columns(3)
c1.metric("Pozycje", stats["liczba_pozycji"])
c2.metric("Łączna liczba sztuk", stats["laczna_liczba_sztuk"])
c3.metric("Stan 0", stats["pozycje_zerowe"])

# Formularz przyjęcia / wydania
with st.form("form_ruch", clear_on_submit=True):
    st.subheader("Przyjęcie / Wydanie")
    towar = st.text_input("Towar", placeholder="np. Mleko UHT 3,2% (karton 1L)")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Operacja", options=["Przyjęcie", "Wydanie"], horizontal=True)
    zapisz = st.form_submit_button("Zatwierdź")

if zapisz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Przyjęto: {towar.strip()} (+{int(ilosc)})")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Wydano: {towar.strip()} (-{int(ilosc)})")
    except ValueError as err:
        st.error(str(err))

# Tabela główna pod formularzem
st.subheader("Stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)

# Dodatkowe akcje: inwentaryzacja, usuwanie zerowych pozycji, niski stan
with st.expander("Dodatkowe operacje (inwentaryzacja / czyszczenie zer)"):
    with st.form("form_inw", clear_on_submit=True):
        towar_inw = st.text_input("Towar do inwentaryzacji")
        stan_inw = st.number_input("Stan rzeczywisty", min_value=0, step=1, value=0)
        zapisz_inw = st.form_submit_button("Ustaw stan")

    if zapisz_inw:
        try:
            st.session_state["towary"] = inwentaryzacja(
                st.session_state["towary"], towar_inw, int(stan_inw)
            )
            st.success(f"Ustawiono stan '{towar_inw.strip()}' na {int(stan_inw)}.")
        except ValueError as err:
            st.error(str(err))

    if st.button("Usuń pozycje ze stanem 0"):
        st.session_state["towary"] = usun_zerowe_pozycje(st.session_state["towary"])
        st.rerun()

st.subheader("Do uzupełnienia (≤ 10 szt.)")
niskie = towary_do_uzupelnienia(st.session_state["towary"], prog=10)
st.dataframe(niskie, use_container_width=True, hide_index=True)
