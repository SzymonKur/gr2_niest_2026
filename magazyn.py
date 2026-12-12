import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu spożywczego w sposób powtarzalny."""
    rng = random.Random(seed)

    asortyment = [
        "Mleko UHT 3,2% (karton 1L)",
        "Mąka pszenna typ 500 (1 kg)",
        "Cukier biały kryształ (1 kg)",
        "Olej rzepakowy (butelka 1L)",
        "Makaron świderki (500 g)",
        "Ryż biały długoziarnisty (1 kg)",
        "Woda mineralna niegazowana (zgrzewka 6x1,5L)",
    ]

    df = pd.DataFrame(
        [{"nazwa": towar, "liczba": int(rng.randint(5, 50))} for towar in asortyment]
    )
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dopisuje nowy towar przez pd.concat."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość przyjmowanego towaru musi być większa od zera.")

    wynik = df.copy()
    maska = wynik["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        indeks = wynik.index[maska][0]
        obecny_stan = int(wynik.loc[indeks, "liczba"])
        wynik.loc[indeks, "liczba"] = obecny_stan + int(n)
    else:
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_czysta, "liczba": int(n)}])
        wynik = pd.concat([wynik, nowy_wiersz], ignore_index=True)

    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru. Zgłasza ValueError przy braku towaru lub zbyt małym stanie."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość wydawanego towaru musi być większa od zera.")

    wynik = df.copy()
    maska = wynik["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czysta}' nie istnieje w magazynie.")

    indeks = wynik.index[maska][0]
    obecny_stan = int(wynik.loc[indeks, "liczba"])

    if int(n) > obecny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czysta}'. Dostępne: {obecny_stan}, próba wydania: {int(n)}."
        )

    # Przy stanie 0 towar zostaje w tabeli
    wynik.loc[indeks, "liczba"] = obecny_stan - int(n)
    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def towary_do_uzupelnienia(df: pd.DataFrame, prog: int = 10) -> pd.DataFrame:
    """Zwraca towary ze stanem mniejszym lub równym podanemu progowi."""
    if prog < 0:
        raise ValueError("Próg nie może być ujemny.")

    kopia = df.copy()
    wynik = kopia.loc[kopia["liczba"] <= prog].sort_values(by="liczba", ascending=True)
    return wynik.reset_index(drop=True)


def inwentaryzacja(df: pd.DataFrame, nazwa: str, stan_rzeczywisty: int) -> pd.DataFrame:
    """Ustawia stan towaru na wynik inwentaryzacji (>= 0)."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if stan_rzeczywisty < 0:
        raise ValueError("Stan po inwentaryzacji nie może być ujemny.")

    wynik = df.copy()
    maska = wynik["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czysta}' nie istnieje w magazynie.")

    indeks = wynik.index[maska][0]
    wynik.loc[indeks, "liczba"] = int(stan_rzeczywisty)
    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def usun_zerowe_pozycje(df: pd.DataFrame) -> pd.DataFrame:
    """Usuwa wiersze, w których liczba wynosi 0."""
    kopia = df.copy()
    wynik = kopia.loc[kopia["liczba"] > 0].reset_index(drop=True)
    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def podsumowanie_magazynu(df: pd.DataFrame) -> dict[str, int]:
    """Zwraca podstawowe statystyki magazynu."""
    if df.empty:
        return {
            "liczba_pozycji": 0,
            "laczna_liczba_sztuk": 0,
            "pozycje_zerowe": 0,
        }

    return {
        "liczba_pozycji": int(len(df)),
        "laczna_liczba_sztuk": int(df["liczba"].sum()),
        "pozycje_zerowe": int((df["liczba"] == 0).sum()),
    }
