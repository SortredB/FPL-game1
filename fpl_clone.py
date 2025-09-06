import streamlit as st
import pandas as pd

st.set_page_config(page_title="Mini FPL GUI", layout="wide")

# ----------------------
# Ladda spelare (exempel CSV)
# ----------------------
@st.cache_data
def load_players():
    try:
        return pd.read_csv("players.csv")
    except:
        # exempelspelare om CSV saknas
        return pd.DataFrame({
            "id":[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16],
            "namn":["Erik","Anna","Johan","Sara","Ali","Maja","David","Emma","Noah","Lisa","Kalle","Nina","Leo","Moa","Axel","Ella"],
            "position":["Målvakt","Försvar","Försvar","Mittfält","Mittfält","Mittfält","Anfallare","Anfallare","Försvar","Målvakt","Mittfält","Försvar","Anfallare","Mittfält","Försvar","Målvakt"],
            "lag":["Blå","Blå","Röd","Röd","Grön","Grön","Blå","Röd","Grön","Röd","Blå","Grön","Röd","Grön","Blå","Röd"],
            "pris":[5,6,6,7,8,7,9,8,5,6,7,6,8,7,6,5],
            "poäng":[0]*16
        })

players = load_players()

# ----------------------
# Manager-data
# ----------------------
if 'managers' not in st.session_state:
    st.session_state['managers'] = {}

# ----------------------
# Funktioner
# ----------------------
def add_manager(name):
    if name in st.session_state['managers']:
        st.warning("Manager finns redan!")
        return
    st.session_state['managers'][name] = {
        "trupp": [],
        "startelva": [],
        "kapten": None,
        "vicekapten": None,
        "poäng": 0,
        "chips": {"Wildcard": False, "Triple Captain": False, "Bench Boost": False, "Free Hit": False},
        "transfers": 1
    }
    st.success(f"Manager {name} skapad!")

def save_team(name, selected_ids):
    if len(selected_ids) != 15:
        st.warning("Du måste välja exakt 15 spelare!")
        return
    st.session_state['managers'][name]['trupp'] = list(players.loc[selected_ids, 'namn'])
    st.success(f"Trupp sparad för {name}!")

def set_startelva(name, start_ids, kapten_id, vice_id):
    if len(start_ids) != 11:
        st.warning("Startelva måste ha 11 spelare!")
        return
    start_names = list(players.loc[start_ids, 'namn'])
    st.session_state['managers'][name]['startelva'] = start_names
    st.session_state['managers'][name]['kapten'] = players.loc[kapten_id, 'namn']
    st.session_state['managers'][name]['vicekapten'] = players.loc[vice_id, 'namn']
    st.success(f"Startelva sparad för {name}!")

def update_points(name, match_events):
    # match_events = lista av dict: {"namn": str, "mål": int, "assist": int, "clean": bool, "yellow": bool, "red": bool}
    total = 0
    for ev in match_events:
        p = ev['mål']*4 + ev['assist']*3 + (4 if ev['clean'] else 0) - (1 if ev['yellow'] else 0) - (3 if ev['red'] else 0)
        total += p
    st.session_state['managers'][name]['poäng'] += total

def show_table():
    data = []
    for name, m in st.session_state['managers'].items():
        data.append({"Manager": name, "Poäng": m['poäng']})
    df = pd.DataFrame(data).sort_values(by='Poäng', ascending=False)
    st.table(df)

# ----------------------
# Streamlit GUI
# ----------------------
st.title("Mini FPL GUI")

# Lägg till manager
st.header("Skapa Manager")
new_name = st.text_input("Skriv ditt namn")
if st.button("Lägg till Manager"):
    if new_name:
        add_manager(new_name)

# Välj trupp
st.header("Bygg Trupp")
manager_list = list(st.session_state['managers'].keys())
selected_manager = st.selectbox("Välj Manager", manager_list)
if selected_manager:
    st.write("Markera 15 spelare")
    selected_players = st.multiselect("Spelare", players.index, format_func=lambda x: f"{players.loc[x,'namn']} - {players.loc[x,'position']} ({players.loc[x,'lag']}) Pris:{players.loc[x,'pris']}")
    if st.button("Spara trupp"):
        save_team(selected_manager, selected_players)

# Startelva
st.header("Startelva & Kapten")
if selected_manager and st.session_state['managers'][selected_manager]['trupp']:
    trupp_ids = [i for i, row in players.iterrows() if row['namn'] in st.session_state['managers'][selected_manager]['trupp']]
    startelva_ids = st.multiselect("Välj 11 startspelare", trupp_ids, default=trupp_ids[:11], format_func=lambda x: players.loc[x,'namn'])
    kapten_id = st.selectbox("Välj Kapten", startelva_ids, format_func=lambda x: players.loc[x,'namn'])
    vice_id = st.selectbox("Välj Vicekapten", startelva_ids, format_func=lambda x: players.loc[x,'namn'])
    if st.button("Spara Startelva"):
        set_startelva(selected_manager, startelva_ids, kapten_id, vice_id)

# Visa tabell
st.header("Ligatabell")
if st.button("Visa Poäng"):
    show_table()
