import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="System magazynowy",
    page_icon="📦",
    layout="wide"
)

st.title("📦 System zarządzania magazynem")
st.caption("Etap 1 – dane przechowywane wyłącznie w pamięci aplikacji")

# Przykładowe towary
TOWARY_STARTOWE = [
    {"ID": 1, "Nazwa": "Papier A4", "Kategoria": "Materiały biurowe", "Ilość": 120, "Cena": 18.50},
    {"ID": 2, "Nazwa": "Tusz do drukarki", "Kategoria": "Materiały biurowe", "Ilość": 25, "Cena": 89.99},
    {"ID": 3, "Nazwa": "Karton 5-warstwowy", "Kategoria": "Opakowania", "Ilość": 200, "Cena": 3.50},
    {"ID": 4, "Nazwa": "Taśma pakowa", "Kategoria": "Opakowania", "Ilość": 75, "Cena": 6.99},
    {"ID": 5, "Nazwa": "Rękawice ochronne", "Kategoria": "BHP", "Ilość": 60, "Cena": 12.00},
    {"ID": 6, "Nazwa": "Folia stretch", "Kategoria": "Opakowania", "Ilość": 45, "Cena": 24.90},
    {"ID": 7, "Nazwa": "Marker permanentny", "Kategoria": "Materiały biurowe", "Ilość": 90, "Cena": 4.50},
    {"ID": 8, "Nazwa": "Pojemnik plastikowy", "Kategoria": "Wyposażenie", "Ilość": 30, "Cena": 15.00},
]

# Inicjalizacja danych w pamięci sesji
if "towary" not in st.session_state:
    st.session_state.towary = pd.DataFrame(TOWARY_STARTOWE)

if "kolejny_id" not in st.session_state:
    st.session_state.kolejny_id = 9

# Menu
menu = st.sidebar.radio(
    "Menu główne",
    ["Lista towarów", "Dodaj towar", "Usuń towar", "Podsumowanie"]
)

# LISTA TOWARÓW
if menu == "Lista towarów":
    st.header("Lista towarów")

    wyszukiwanie = st.text_input("Wyszukaj towar")

    df = st.session_state.towary

    if wyszukiwanie:
        df = df[
            df["Nazwa"].str.contains(
                wyszukiwanie, case=False, na=False
            )
        ]

    st.dataframe(df, use_container_width=True, hide_index=True)

    st.metric("Liczba rodzajów towarów", len(st.session_state.towary))

# DODAWANIE TOWARU
elif menu == "Dodaj towar":
    st.header("Dodaj nowy towar")

    with st.form("formularz_towaru"):
        nazwa = st.text_input("Nazwa towaru")

        kategoria = st.selectbox(
            "Kategoria",
            ["Materiały biurowe", "Opakowania", "BHP", "Wyposażenie", "Inne"]
        )

        ilosc = st.number_input(
            "Ilość sztuk",
            min_value=0,
            step=1
        )

        cena = st.number_input(
            "Cena jednostkowa (zł)",
            min_value=0.0,
            step=0.50,
            format="%.2f"
        )

        dodaj = st.form_submit_button("Dodaj towar")

        if dodaj:
            if nazwa.strip():
                nowy_towar = {
                    "ID": st.session_state.kolejny_id,
                    "Nazwa": nazwa.strip(),
                    "Kategoria": kategoria,
                    "Ilość": ilosc,
                    "Cena": cena
                }

                st.session_state.towary = pd.concat(
                    [
                        st.session_state.towary,
                        pd.DataFrame([nowy_towar])
                    ],
                    ignore_index=True
                )

                st.session_state.kolejny_id += 1

                st.success("Towar został dodany!")
            else:
                st.error("Podaj nazwę towaru.")

# USUWANIE TOWARU
elif menu == "Usuń towar":
    st.header("Usuń towar")

    df = st.session_state.towary

    if not df.empty:
        wybrany_id = st.selectbox(
            "Wybierz towar",
            df["ID"].tolist(),
            format_func=lambda x: (
                f"{df.loc[df['ID'] == x, 'Nazwa'].iloc[0]} "
                f"(ID: {x})"
            )
        )

        if st.button("Usuń wybrany towar", type="primary"):
            st.session_state.towary = df[
                df["ID"] != wybrany_id
            ].reset_index(drop=True)

            st.success("Towar został usunięty.")
    else:
        st.info("Magazyn jest pusty.")

# PODSUMOWANIE
elif menu == "Podsumowanie":
    st.header("Podsumowanie magazynu")

    df = st.session_state.towary

    liczba_towarow = len(df)
    suma_sztuk = df["Ilość"].sum()
    wartosc_magazynu = (df["Ilość"] * df["Cena"]).sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Rodzaje towarów", liczba_towarow)
    col2.metric("Łączna liczba sztuk", int(suma_sztuk))
    col3.metric("Wartość magazynu", f"{wartosc_magazynu:.2f} zł")

    st.subheader("Stan magazynowy według kategorii")

    if not df.empty:
        zestawienie = df.groupby("Kategoria")["Ilość"].sum()
        st.bar_chart(zestawienie)

st.sidebar.divider()
st.sidebar.caption("Wersja 1.0 – Etap 1")
st.sidebar.caption("Dane tylko w pamięci aplikacji.")

