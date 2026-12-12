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
st.title("📦 System obsługi magazynu spożywczego")
st.caption("Etap 1: Wersja działająca w pamięci sesji (bez zapisu do plików i bazy danych).")

# Inicjalizacja danych w st.session_state tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Kafelki podsumowujące stan magazynu
stats = podsumowanie_magazynu(st.session_state["towary"])
col1, col2, col3 = st.columns(3)
col1.metric("Liczba pozycji (SKU)", stats["liczba_pozycji"])
col2.metric("Łączna liczba sztuk", stats["laczna_liczba_sztuk"])
col3.metric("Pozycje wyzerowane (0 szt.)", stats["pozycje_zerowe"])

# Formularz operacji magazynowych (przyjęcie / wydanie)
with st.form("formularz_magazynowy", clear_on_submit=True):
    st.subheader("Rejestracja ruchu magazynowego")
    towar = st.text_input(
        "Towar",
        placeholder="np. Mleko UHT 3,2% (karton 1L) lub nowy produkt",
    )
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Operacja", options=["Przyjęcie", "Wydanie"], horizontal=True)

    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Przyjęto na stan: {towar.strip()} ({int(ilosc)} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Wydano z magazynu: {towar.strip()} ({int(ilosc)} szt.).")
    except ValueError as blad:
        st.error(str(blad))

# Dodatkowa sekcja: korekta po inwentaryzacji
with st.form("formularz_inwentaryzacji", clear_on_submit=True):
    st.subheader("Korekta stanu po inwentaryzacji")
    towar_inw = st.text_input("Towar do inwentaryzacji", placeholder="np. Cukier biały kryształ (1 kg)")
    stan_inw = st.number_input("Stan rzeczywisty (≥ 0)", min_value=0, step=1, value=0)
    zatwierdz_inw = st.form_submit_button("Zapisz stan po inwentaryzacji")

if zatwierdz_inw:
    try:
        st.session_state["towary"] = inwentaryzacja(
            st.session_state["towary"], towar_inw, int(stan_inw)
        )
        st.success(
            f"Zaktualizowano stan towaru '{towar_inw.strip()}' na {int(stan_inw)} szt."
        )
    except ValueError as blad:
        st.error(str(blad))

# Wyświetlenie aktualnego stanu magazynu + czyszczenie zerowych pozycji
st.subheader("Aktualny stan magazynu")
if st.button("Usuń pozycje ze stanem 0"):
    st.session_state["towary"] = usun_zerowe_pozycje(st.session_state["towary"])
    st.rerun()

st.dataframe(
    st.session_state["towary"],
    use_container_width=True,
    hide_index=True,
)

# Raport niskich stanów
st.subheader("Raport niskich stanów (≤ 10 szt.)")
niskie_stany = towary_do_uzupelnienia(st.session_state["towary"], prog=10)
if niskie_stany.empty:
    st.info("Wszystkie towary mają zapas powyżej 10 sztuk.")
else:
    st.dataframe(niskie_stany, use_container_width=True, hide_index=True)
