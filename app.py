import streamlit as st
import pandas as pd
import math
import os
import random
import re

# 1. CONFIGURAZIONE BASE E FILE
st.set_page_config(page_title="DNGL App", page_icon="🛡️", layout="wide")
st.title("🛡️ Dual NextGen League - Quartier Generale")

DATABASE_ROSE = "database_rose.csv"
LISTONE_FILE = "DNGL Quotazioni_Fantacalcio_Stagione_2026_27 - Tutti.csv"
CALENDARIO_CLASSIC_FILE = "calendario_classic.csv"
CALENDARIO_MANTRA_FILE = "calendario_mantra.csv"
FORMAZIONI_FILE = "formazioni.csv"
STORICO_FILE = "storico_risultati.csv"
BONUS_SVILUPPO_FILE = "bonus_sviluppo.csv"
POWERUPS_FILE = "powerups.csv"

NOMI_SQUADRE = ["LuBa Team", "Assiomanti", "Bom Dia FC", "CAZZA-THE", "SSC TIKI TAKA", "prez"]

# 2. CARICAMENTO DATI
@st.cache_data
def load_rose():
    if os.path.exists(DATABASE_ROSE):
        df = pd.read_csv(DATABASE_ROSE)
        if 'Lista' not in df.columns: df['Lista'] = 'Base Standard'
        return df
    return pd.DataFrame(columns=["Squadra", "Calciatore", "Ruolo_Classic", "Ruolo_Mantra", "Costo", "Status", "Italiano", "Lista"])

@st.cache_data
def load_listone():
    try:
        df = pd.read_csv(LISTONE_FILE, header=1)
        df = df.rename(columns={'R': 'Ruolo_Classic', 'RM': 'Ruolo_Mantra'})
        df['Italiano?'] = df['Italiano?'].fillna('No')
        df['Italiano?'] = df['Italiano?'].apply(lambda x: 'Sì' if str(x).strip().lower() == 'si' else 'No')
        def calcola_status(anno):
            if pd.isna(anno) or str(anno).strip() == '': return 'Over 24'
            try:
                anno_int = int(float(anno))
                if anno_int >= 2007: return 'Under 20'
                elif anno_int in [2005, 2006]: return 'Under 22'
                elif anno_int in [2003, 2004]: return 'Under 24'
                else: return 'Over 24'
            except: return 'Over 24'
        df['Status'] = df['Categoria'].apply(calcola_status)
        return df
    except FileNotFoundError:
        return pd.DataFrame()

@st.cache_data
def load_formazioni():
    if os.path.exists(FORMAZIONI_FILE):
        df = pd.read_csv(FORMAZIONI_FILE)
        if 'Panchina_Classic' not in df.columns: df['Panchina_Classic'] = ""
        if 'Panchina_Mantra' not in df.columns: df['Panchina_Mantra'] = ""
        return df
    return pd.DataFrame(columns=["Giornata", "Squadra", "Modulo_Classic", "Titolari_Classic", "Panchina_Classic", "Capitano_Classic", "Modulo_Mantra", "Titolari_Mantra", "Panchina_Mantra", "Capitano_Mantra"])

@st.cache_data
def load_bonus_sviluppo():
    if os.path.exists(BONUS_SVILUPPO_FILE):
        return pd.read_csv(BONUS_SVILUPPO_FILE)
    return pd.DataFrame(columns=["Calciatore", "Presenze"])

def load_powerups():
    if os.path.exists(POWERUPS_FILE):
        return pd.read_csv(POWERUPS_FILE)
    return pd.DataFrame([{"Squadra": s, "Tesoretto": False, "Svincolo_Oro": False, "Doppio_Cap": 2} for s in NOMI_SQUADRE])

df_rose = load_rose()
df_listone = load_listone()
df_formazioni = load_formazioni()
df_bonus = load_bonus_sviluppo()
df_powerups = load_powerups()

BUDGET_INIZIALE = 600
LIMITI_BASE = {'P': 3, 'D': 10, 'C': 10, 'A': 7}
MIN_BASE = {'P': 3, 'D': 8, 'C': 8, 'A': 6}
LIMITI_PRIMAVERA = {'P': 2, 'D': 2, 'C': 2, 'A': 2}

MODULI_CLASSIC_AMMESSI = ["4-3-3", "3-5-2", "3-4-3", "4-4-2", "4-5-1", "5-3-2", "5-4-1", "4-2-4"]
MANTRA_MODULI = {
    "3-4-3": [['Por'], ['Dc', 'Dc', 'Dc'], ['E', 'M/C', 'C', 'E'], ['W/A', 'A/Pc', 'W/A']],
    "3-4-1-2": [['Por'], ['Dc', 'Dc', 'Dc'], ['E', 'M/C', 'C', 'E'], ['T'], ['A/Pc', 'A/Pc']],
    "3-4-2-1": [['Por'], ['Dc', 'Dc', 'Dc'], ['E/W', 'M', 'M/C', 'E'], ['W/T', 'T/A'], ['A/Pc']],
    "3-5-2": [['Por'], ['Dc', 'Dc', 'Dc'], ['E/W', 'M/C', 'M', 'C', 'E'], ['A/Pc', 'A/Pc']],
    "3-5-1-1": [['Por'], ['Dc', 'Dc', 'Dc'], ['E/W', 'M', 'C', 'M', 'E/W'], ['T/A'], ['A/Pc']],
    "4-3-3": [['Por'], ['Dd', 'Dc', 'Dc', 'Ds'], ['M/C', 'M', 'C'], ['W/A', 'A/Pc', 'W/A']],
    "4-3-1-2": [['Por'], ['Dd', 'Dc', 'Dc', 'Ds'], ['M/C', 'M', 'C'], ['T'], ['A/Pc', 'A/Pc']],
    "4-4-2": [['Por'], ['Dd', 'Dc', 'Dc', 'Ds'], ['E/W', 'M/C', 'C', 'E'], ['A/Pc', 'A/Pc']],
    "4-1-4-1": [['Por'], ['Dd', 'Dc', 'Dc', 'Ds'], ['M'], ['E/W', 'C/T', 'T', 'W'], ['A/Pc']],
    "4-4-1-1": [['Por'], ['Dd', 'Dc', 'Dc', 'Ds'], ['E/W', 'M', 'C', 'E/W'], ['T/A'], ['A/Pc']],
    "4-2-3-1": [['Por'], ['Dd', 'Dc', 'Dc', 'Ds'], ['M', 'M/C'], ['W/T', 'T', 'W/A'], ['A/Pc']]
}

# --- CALCOLO ECONOMIA MERITOCRATICA ---
def calcola_economia_e_classifiche():
    economia = {s: {"totale": 0, "dettagli": []} for s in NOMI_SQUADRE}
    f1_pts = {s: 0 for s in NOMI_SQUADRE}
    h2h_c_pts = {s: 0 for s in NOMI_SQUADRE}
    h2h_m_pts = {s: 0 for s in NOMI_SQUADRE}
    ng_pts = {s: 0.0 for s in NOMI_SQUADRE}
    ng_played = {s: 0 for s in NOMI_SQUADRE}

    if not os.path.exists(STORICO_FILE) or not os.path.exists(CALENDARIO_CLASSIC_FILE) or not os.path.exists(CALENDARIO_MANTRA_FILE):
        return economia, f1_pts, h2h_c_pts, h2h_m_pts, ng_pts, ng_played
    
    df_storico = pd.read_csv(STORICO_FILE)
    df_cal_c = pd.read_csv(CALENDARIO_CLASSIC_FILE)
    df_cal_m = pd.read_csv(CALENDARIO_MANTRA_FILE)
    
    for team_storico in df_storico['Squadra'].unique():
        if team_storico not in economia:
            economia[team_storico] = {"totale": 0, "dettagli": []}
            f1_pts[team_storico] = 0; h2h_c_pts[team_storico] = 0; h2h_m_pts[team_storico] = 0
            ng_pts[team_storico] = 0.0; ng_played[team_storico] = 0
            
    for team_cal in df_cal_c['Squadra_Casa'].unique().tolist() + df_cal_c['Squadra_Trasferta'].unique().tolist():
        if team_cal not in economia:
            economia[team_cal] = {"totale": 0, "dettagli": []}
            f1_pts[team_cal] = 0; h2h_c_pts[team_cal] = 0; h2h_m_pts[team_cal] = 0
            ng_pts[team_cal] = 0.0; ng_played[team_cal] = 0
    
    def get_goals(fantapunti):
        if fantapunti < 66: return 0
        return math.floor((fantapunti - 66) / 6) + 1
    
    giornate = df_storico['Giornata'].unique()
    for gg in giornate:
        df_g = df_storico[df_storico['Giornata'] == gg].copy()
        
        if "Finale" in gg or "Preliminare" in gg or "Quarti" in gg or "Semifinale" in gg:
            continue
            
        df_g['Tot_Combo'] = df_g['Totale_Classic'] + df_g['Totale_Mantra']
        
        df_g_sorted = df_g.sort_values(by='Tot_Combo', ascending=False).reset_index(drop=True)
        for i, row in df_g_sorted.iterrows():
            s = row['Squadra']
            if i == 0: economia[s]['totale'] += 5; economia[s]['dettagli'].append(f"{gg}: Giro Veloce 1° Posto (+5)")
            elif i == 1: economia[s]['totale'] += 3; economia[s]['dettagli'].append(f"{gg}: Giro Veloce 2° Posto (+3)")
            elif i == 2: economia[s]['totale'] += 2; economia[s]['dettagli'].append(f"{gg}: Giro Veloce 3° Posto (+2)")

        df_c_sort = df_g.sort_values(by='Totale_Classic', ascending=False).reset_index(drop=True)
        for i, row in df_c_sort.iterrows(): f1_pts[row['Squadra']] += [15, 12, 10, 8, 6, 4][i] if i < 6 else 0
            
        df_m_sort = df_g.sort_values(by='Totale_Mantra', ascending=False).reset_index(drop=True)
        for i, row in df_m_sort.iterrows(): f1_pts[row['Squadra']] += [6, 5, 4, 3, 2, 1][i] if i < 6 else 0
            
        max_combo = df_g['Tot_Combo'].max()
        for t in df_g[df_g['Tot_Combo'] == max_combo]['Squadra']: f1_pts[t] += 1
        
        vittorie_giornata = {s: 0 for s in economia.keys()}
        
        matches_c = df_cal_c[df_cal_c['Giornata'] == gg]
        for _, match in matches_c.iterrows():
            casa, trasf = match['Squadra_Casa'], match['Squadra_Trasferta']
            d_casa = df_g[df_g['Squadra'] == casa]
            d_trasf = df_g[df_g['Squadra'] == trasf]
            if not d_casa.empty and not d_trasf.empty:
                gol_c, gol_t = get_goals(d_casa.iloc[0]['Totale_Classic']), get_goals(d_trasf.iloc[0]['Totale_Classic'])
                if gol_c > gol_t:
                    economia[casa]['totale'] += 3; economia[casa]['dettagli'].append(f"{gg}: Vittoria Classic (+3)")
                    vittorie_giornata[casa] += 1; h2h_c_pts[casa] += 3
                elif gol_c < gol_t:
                    economia[trasf]['totale'] += 3; economia[trasf]['dettagli'].append(f"{gg}: Vittoria Classic (+3)")
                    vittorie_giornata[trasf] += 1; h2h_c_pts[trasf] += 3
                else:
                    economia[casa]['totale'] += 1; economia[casa]['dettagli'].append(f"{gg}: Pareggio Classic (+1)")
                    economia[trasf]['totale'] += 1; economia[trasf]['dettagli'].append(f"{gg}: Pareggio Classic (+1)")
                    h2h_c_pts[casa] += 1; h2h_c_pts[trasf] += 1
                    
        matches_m = df_cal_m[df_cal_m['Giornata'] == gg]
        for _, match in matches_m.iterrows():
            casa, trasf = match['Squadra_Casa'], match['Squadra_Trasferta']
            d_casa = df_g[df_g['Squadra'] == casa]
            d_trasf = df_g[df_g['Squadra'] == trasf]
            if not d_casa.empty and not d_trasf.empty:
                gol_c, gol_t = get_goals(d_casa.iloc[0]['Totale_Mantra']), get_goals(d_trasf.iloc[0]['Totale_Mantra'])
                if gol_c > gol_t:
                    economia[casa]['totale'] += 3; economia[casa]['dettagli'].append(f"{gg}: Vittoria Mantra (+3)")
                    vittorie_giornata[casa] += 1; h2h_m_pts[casa] += 3
                elif gol_c < gol_t:
                    economia[trasf]['totale'] += 3; economia[trasf]['dettagli'].append(f"{gg}: Vittoria Mantra (+3)")
                    vittorie_giornata[trasf] += 1; h2h_m_pts[trasf] += 3
                else:
                    economia[casa]['totale'] += 1; economia[casa]['dettagli'].append(f"{gg}: Pareggio Mantra (+1)")
                    economia[trasf]['totale'] += 1; economia[trasf]['dettagli'].append(f"{gg}: Pareggio Mantra (+1)")
                    h2h_m_pts[casa] += 1; h2h_m_pts[trasf] += 1
                    
        for s, v in vittorie_giornata.items():
            if v == 2:
                economia[s]['totale'] += 1
                economia[s]['dettagli'].append(f"{gg}: Combo Vittoria (+1)")
                
        match_g = re.search(r'\d+', gg)
        gg_num = int(match_g.group()) if match_g else 0
        if gg_num <= 11:
            for _, row in df_g.iterrows():
                s = row['Squadra']
                if row.get('NextGen_Attiva', False) and s in ng_pts:
                    ng_pts[s] += row.get('Totale_NextGen', 0.0)
                    ng_played[s] += 1
                
    return economia, f1_pts, h2h_c_pts, h2h_m_pts, ng_pts, ng_played

economia_squadre, f1_pts, h2h_c_pts, h2h_m_pts, ng_pts, ng_played = calcola_economia_e_classifiche()

# 3. MENU LATERALE
st.sidebar.title("Navigazione")
menu = st.sidebar.radio("Vai a:", [
    "🏠 Home", "🔨 Asta Live", "💰 Rose e Finanze", "✂️ Mercato e Svincoli", 
    "📅 Calendario", "🌱 Sviluppo Giovani", "⚙️ Cabina Admin", "🏆 Classifiche e Competizioni", "🎰 Draft Lottery"
])

# =========================================================
# SCHERMATE DELL'APP
# =========================================================
if menu == "🏠 Home":
    st.subheader("Benvenuto nella Dual NextGen League 2026/2027")
    st.write("Naviga dal menu a sinistra per gestire l'intera lega.")

elif menu == "🔨 Asta Live":
    st.subheader("🔨 Gestione Asta Live (Draft)")
    if df_listone.empty:
        st.error(f"⚠️ File '{LISTONE_FILE}' non trovato.")
    else:
        giocatori_acquistati = df_rose['Calciatore'].tolist() if not df_rose.empty else []
        listone_disponibile = df_listone[~df_listone['Nome'].isin(giocatori_acquistati)]
        nomi_disponibili = listone_disponibile['Nome'].sort_values().tolist()
        
        giocatore_scelto = st.selectbox("🔍 Cerca o seleziona un giocatore:", options=["-- Inizia a scrivere o seleziona --"] + nomi_disponibili)
        if giocatore_scelto != "-- Inizia a scrivere o seleziona --":
            st.markdown("---")
            dati_giocatore = listone_disponibile[listone_disponibile['Nome'] == giocatore_scelto].iloc[0]
            ruolo = dati_giocatore['Ruolo_Classic']
            
            colonne_da_mostrare = ['Nome', 'Ruolo_Classic', 'Ruolo_Mantra', 'Squadra', 'Status', 'Italiano?', 'Qt.I']
            st.dataframe(pd.DataFrame([dati_giocatore])[colonne_da_mostrare], hide_index=True)
            
            col1, col2 = st.columns(2)
            with col1:
                squadre_list = ["Seleziona..."] + NOMI_SQUADRE
                squadra_acquirente = st.selectbox("Aggiudicato a:", squadre_list)
            with col2:
                quot_iniziale = int(dati_giocatore['Qt.I']) if pd.notna(dati_giocatore['Qt.I']) else 1
                prezzo_acquisto = st.number_input("Prezzo finale (Crediti):", min_value=1, step=1, value=quot_iniziale)
            
            scelta_lista = "Base Standard"
            if squadra_acquirente != "Seleziona...":
                e_giovane = dati_giocatore['Status'] in ['Under 20', 'Under 22', 'Under 24']
                e_italiano = dati_giocatore['Italiano?'] == 'Sì'
                if e_giovane and e_italiano:
                    scelta_lista = st.radio("In quale lista vuoi inserirlo?", ["Base Standard", "Lista Primavera"], horizontal=True)

                df_team = df_rose[df_rose['Squadra'] == squadra_acquirente] if not df_rose.empty else pd.DataFrame()
                crediti_spesi = df_team['Costo'].sum() if not df_team.empty else 0
                
                ha_usato_tesoretto = df_powerups.loc[df_powerups['Squadra'] == squadra_acquirente, 'Tesoretto'].iloc[0]
                bonus_tesoretto = 50 if ha_usato_tesoretto else 0
                
                budget_totale_squadra = BUDGET_INIZIALE + economia_squadre.get(squadra_acquirente, {}).get('totale', 0) + bonus_tesoretto
                crediti_rimasti = budget_totale_squadra - crediti_spesi
                
                slot_mancanti = sum([max(0, MIN_BASE[r] - len(df_team[(df_team['Ruolo_Classic'] == r) & (df_team['Lista'] == 'Base Standard')])) for r in ['P', 'D', 'C', 'A']]) if not df_team.empty else sum(MIN_BASE.values())
                credito_massimo_spendibile = crediti_rimasti - (slot_mancanti - 1) if slot_mancanti > 0 else crediti_rimasti
                
                puo_acquistare = True
                errore_messaggio = ""
                if prezzo_acquisto > credito_massimo_spendibile:
                    puo_acquistare = False
                    errore_messaggio = f"⚠️ Fondi Insufficienti! Massimo offribile: {credito_massimo_spendibile}."
                if puo_acquistare:
                    quanti_gia_in_lista = len(df_team[(df_team['Ruolo_Classic'] == ruolo) & (df_team['Lista'] == scelta_lista)]) if not df_team.empty else 0
                    limite_max = LIMITI_BASE[ruolo] if scelta_lista == "Base Standard" else LIMITI_PRIMAVERA[ruolo]
                    if quanti_gia_in_lista >= limite_max:
                        puo_acquistare = False
                        errore_messaggio = f"⚠️ Slot Esauriti per {ruolo} in {scelta_lista}."

                if not puo_acquistare:
                    st.error(errore_messaggio)
                else:
                    if st.button("Batti il Martello 🔨", type="primary"):
                        nuova_riga = pd.DataFrame([{"Squadra": squadra_acquirente, "Calciatore": dati_giocatore['Nome'], "Ruolo_Classic": ruolo, "Ruolo_Mantra": dati_giocatore['Ruolo_Mantra'], "Costo": prezzo_acquisto, "Status": dati_giocatore['Status'], "Italiano": dati_giocatore['Italiano?'], "Lista": scelta_lista}])
                        df_rose_aggiornato = pd.concat([df_rose, nuova_riga], ignore_index=True) if not df_rose.empty else nuova_riga
                        df_rose_aggiornato.to_csv(DATABASE_ROSE, index=False)
                        st.cache_data.clear()
                        st.rerun()

elif menu == "💰 Rose e Finanze":
    st.subheader("Riepilogo Rose e Finanze 💰")
    squadra_selezionata = st.selectbox("Seleziona il Team:", NOMI_SQUADRE)
    df_team = df_rose[df_rose['Squadra'] == squadra_selezionata] if not df_rose.empty else pd.DataFrame(columns=["Squadra", "Calciatore", "Ruolo_Classic", "Costo", "Lista"])
    
    crediti_spesi = df_team['Costo'].sum() if not df_team.empty else 0
    premi_accumulati = economia_squadre.get(squadra_selezionata, {}).get('totale', 0)
    
    usato_tesoretto = df_powerups.loc[df_powerups['Squadra'] == squadra_selezionata, 'Tesoretto'].iloc[0]
    bonus_tesoretto = 50 if usato_tesoretto else 0
    
    budget_totale_aggiornato = BUDGET_INIZIALE + premi_accumulati + bonus_tesoretto
    crediti_rimanenti = budget_totale_aggiornato - crediti_spesi
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Budget Base", BUDGET_INIZIALE)
    col2.metric("Premi + Power-Up", f"+ {premi_accumulati + bonus_tesoretto}")
    col3.metric("Crediti Spesi", crediti_spesi)
    col4.metric("Crediti Rimanenti", f"💰 {crediti_rimanenti}")
    
    if not usato_tesoretto:
        if st.button("💰 Usa Power-Up: Il Tesoretto (+50 Crediti)"):
            df_powerups.loc[df_powerups['Squadra'] == squadra_selezionata, 'Tesoretto'] = True
            df_powerups.to_csv(POWERUPS_FILE, index=False)
            st.success("Power-Up Attivato! 50 crediti aggiunti al bilancio.")
            st.rerun()
            
    with st.expander("📝 Estratto Conto - Dettaglio Premi Meritocratici"):
        dettagli_squadra = economia_squadre.get(squadra_selezionata, {}).get('dettagli', [])
        if not dettagli_squadra:
            st.info("Nessun premio ancora accumulato.")
        else:
            for dettaglio in dettagli_squadra:
                st.write(f"- {dettaglio}")
    
    if not df_team.empty:
        st.dataframe(df_team[df_team['Lista'] != 'Transazioni'][['Calciatore', 'Ruolo_Classic', 'Lista', 'Status', 'Italiano', 'Costo']].sort_values(by=['Lista', 'Ruolo_Classic']), use_container_width=True, hide_index=True)
    else:
        st.info("Nessun giocatore acquistato da questa squadra.")

elif menu == "✂️ Mercato e Svincoli":
    st.subheader("✂️ Mercato e Operazioni tra Squadre")
    tab_svincoli, tab_scambi = st.tabs(["✂️ Svincoli e Tagli", "🤝 Scambi tra Squadre"])

    with tab_svincoli:
        squadra_selezionata = st.selectbox("Seleziona la Squadra:", NOMI_SQUADRE, key="sv_sq")
        df_team = df_rose[df_rose['Squadra'] == squadra_selezionata] if not df_rose.empty else pd.DataFrame()
        
        if not df_team.empty:
            df_giocatori_reali = df_team[df_team['Lista'] != 'Transazioni']
            giocatore = st.selectbox("Seleziona il calciatore da svincolare:", ["-- Seleziona --"] + df_giocatori_reali['Calciatore'].tolist())
            
            if giocatore != "-- Seleziona --":
                dati_rosa = df_giocatori_reali[df_giocatori_reali['Calciatore'] == giocatore].iloc[0]
                c_acq, q_iniz = int(dati_rosa['Costo']), 1
                if not df_listone.empty and not df_listone[df_listone['Nome'] == giocatore].empty and pd.notna(df_listone[df_listone['Nome'] == giocatore].iloc[0]['Qt.I']):
                    q_iniz = int(df_listone[df_listone['Nome'] == giocatore].iloc[0]['Qt.I'])
                
                tipo_svincolo = st.radio("Operazione:", ["Svincolo Rapido (Annullo Acquisto)", "Svincolo Regolare (Taglio Tecnico)"])
                if tipo_svincolo == "Svincolo Rapido (Annullo Acquisto)":
                    if st.button("Conferma Annullo", type="primary"):
                        df_rose[df_rose['Calciatore'] != giocatore].to_csv(DATABASE_ROSE, index=False)
                        st.cache_data.clear()
                        st.rerun()
                else:
                    lasciato = st.radio("Ancora in Serie A?", ["Sì", "No (Estero/B)"])
                    q_att = st.number_input("Quotazione Attuale (Q_att):", min_value=1, step=1, value=q_iniz)
                    delta = q_att - q_iniz
                    status = dati_rosa['Status']
                    italiano = dati_rosa['Italiano']
                    
                    usato_sv_oro = df_powerups.loc[df_powerups['Squadra'] == squadra_selezionata, 'Svincolo_Oro'].iloc[0]
                    usa_oro = False
                    if not usato_sv_oro and "Sì" in lasciato:
                        usa_oro = st.checkbox("🥇 Usa Power-Up: Lo Svincolo d'Oro (Recupero 100% senza malus del 50%)")
                    
                    m_plus, m_minus = 1.0, 1.0
                    if status == 'Over 24': m_plus, m_minus = 1.0, 1.0
                    elif italiano == 'Sì':
                        if status == 'Under 24': m_plus, m_minus = 1.5, 0.5
                        elif status == 'Under 22': m_plus, m_minus = 1.75, 0.25
                        elif status == 'Under 20': m_plus, m_minus = 2.0, 0.0
                    else: m_plus, m_minus = 1.2, 0.8
                    
                    delta_mod = (delta * m_plus) if delta > 0 else (delta * m_minus)
                    
                    c_rec = max(1, math.ceil(c_acq + delta_mod)) if ("No" in lasciato or usa_oro) else max(1, math.ceil((c_acq + delta_mod) / 2))
                    st.info(f"**Rimborso Ricalcolato (Delta Modificato: {delta_mod}):** {c_rec} crediti")
                    
                    if st.button("Esegui Svincolo", type="primary"):
                        if usa_oro:
                            df_powerups.loc[df_powerups['Squadra'] == squadra_selezionata, 'Svincolo_Oro'] = True
                            df_powerups.to_csv(POWERUPS_FILE, index=False)
                            
                        df_rose_aggiornato = df_rose[df_rose['Calciatore'] != giocatore]
                        if c_acq - c_rec > 0:
                            df_rose_aggiornato = pd.concat([df_rose_aggiornato, pd.DataFrame([{"Squadra": squadra_selezionata, "Calciatore": f"Malus: {giocatore}", "Ruolo_Classic": "-", "Ruolo_Mantra": "-", "Costo": c_acq - c_rec, "Status": "-", "Italiano": "-", "Lista": "Transazioni"}])], ignore_index=True)
                        df_rose_aggiornato.to_csv(DATABASE_ROSE, index=False)
                        st.cache_data.clear()
                        st.rerun()
        else:
            st.info("Nessun giocatore acquistato da questa squadra.")

    with tab_scambi:
        st.markdown("### 🤝 Trade tra Franchigie")
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            team_a = st.selectbox("Squadra A", NOMI_SQUADRE, key="team_a_trade")
            df_a = df_rose[(df_rose['Squadra'] == team_a) & (df_rose['Lista'] != 'Transazioni')] if not df_rose.empty else pd.DataFrame()
            giocatori_a = st.multiselect(f"Ceduti da {team_a}", df_a['Calciatore'].tolist() if not df_a.empty else [])
            
        with col_t2:
            team_b_options = [s for s in NOMI_SQUADRE if s != team_a]
            team_b = st.selectbox("Squadra B", team_b_options, key="team_b_trade")
            df_b = df_rose[(df_rose['Squadra'] == team_b) & (df_rose['Lista'] != 'Transazioni')] if not df_rose.empty else pd.DataFrame()
            giocatori_b = st.multiselect(f"Ceduti da {team_b}", df_b['Calciatore'].tolist() if not df_b.empty else [])

        st.markdown("#### 💰 Conguaglio Economico Integrato")
        col_c1, col_c2 = st.columns(2)
        with col_c1: cred_a_to_b = st.number_input(f"Crediti da {team_a} a {team_b}", min_value=0, step=1, key="cred_a")
        with col_c2: cred_b_to_a = st.number_input(f"Crediti da {team_b} a {team_a}", min_value=0, step=1, key="cred_b")

        if st.button("🤝 Conferma Trade", type="primary"):
            if len(giocatori_a) != len(giocatori_b):
                st.error("⚠️ Nessuno scambio asimmetrico. Il numero di giocatori ceduti deve essere identico.")
            elif len(giocatori_a) == 0 and cred_a_to_b == 0 and cred_b_to_a == 0:
                st.warning("⚠️ Inserisci giocatori o crediti.")
            else:
                temp_rose = df_rose.copy()
                if len(giocatori_a) > 0:
                    temp_rose.loc[temp_rose['Calciatore'].isin(giocatori_a), 'Squadra'] = team_b
                    temp_rose.loc[temp_rose['Calciatore'].isin(giocatori_b), 'Squadra'] = team_a
                    
                invalid_trade = False
                err_msg = ""
                for t in [team_a, team_b]:
                    df_t = temp_rose[(temp_rose['Squadra'] == t) & (temp_rose['Lista'] == 'Base Standard')]
                    df_p = temp_rose[(temp_rose['Squadra'] == t) & (temp_rose['Lista'] == 'Lista Primavera')]
                    for _, p_row in df_p.iterrows():
                        if p_row['Italiano'] != 'Sì' or p_row['Status'] == 'Over 24':
                            invalid_trade = True
                            err_msg = f"Trade bloccata! Il giocatore {p_row['Calciatore']} andrebbe a occupare illegalmente uno slot Primavera."
                    for r in ['P', 'D', 'C', 'A']:
                        if len(df_t[df_t['Ruolo_Classic'] == r]) > LIMITI_BASE[r]:
                            invalid_trade = True
                            err_msg = f"Trade bloccata! {t} supera il limite di {LIMITI_BASE[r]} {r} nella Base Standard."
                        if len(df_p[df_p['Ruolo_Classic'] == r]) > LIMITI_PRIMAVERA[r]:
                            invalid_trade = True
                            err_msg = f"Trade bloccata! {t} supera il limite di {LIMITI_PRIMAVERA[r]} {r} nella Lista Primavera."
                
                if invalid_trade:
                    st.error(err_msg)
                else:
                    df_rose = temp_rose
                    net_a_to_b = cred_a_to_b - cred_b_to_a
                    if net_a_to_b != 0:
                        if net_a_to_b > 0:
                            tx_a = pd.DataFrame([{"Squadra": team_a, "Calciatore": f"Trade: Pagato a {team_b}", "Ruolo_Classic": "-", "Ruolo_Mantra": "-", "Costo": net_a_to_b, "Status": "-", "Italiano": "-", "Lista": "Transazioni"}])
                            tx_b = pd.DataFrame([{"Squadra": team_b, "Calciatore": f"Trade: Ricevuto da {team_a}", "Ruolo_Classic": "-", "Ruolo_Mantra": "-", "Costo": -net_a_to_b, "Status": "-", "Italiano": "-", "Lista": "Transazioni"}])
                            df_rose = pd.concat([df_rose, tx_a, tx_b], ignore_index=True)
                        else:
                            val = abs(net_a_to_b)
                            tx_a = pd.DataFrame([{"Squadra": team_a, "Calciatore": f"Trade: Ricevuto da {team_b}", "Ruolo_Classic": "-", "Ruolo_Mantra": "-", "Costo": -val, "Status": "-", "Italiano": "-", "Lista": "Transazioni"}])
                            tx_b = pd.DataFrame([{"Squadra": team_b, "Calciatore": f"Trade: Pagato a {team_a}", "Ruolo_Classic": "-", "Ruolo_Mantra": "-", "Costo": val, "Status": "-", "Italiano": "-", "Lista": "Transazioni"}])
                            df_rose = pd.concat([df_rose, tx_a, tx_b], ignore_index=True)
                    
                    df_rose.to_csv(DATABASE_ROSE, index=False)
                    st.success("✅ Trade conclusa e registrata ufficialmente a bilancio!")
                    st.cache_data.clear()
                    st.rerun()

elif menu == "📅 Calendario":
    st.subheader("📅 Calendari Sdoppiati Regular Season")
    
    if os.path.exists(CALENDARIO_CLASSIC_FILE) and os.path.exists(CALENDARIO_MANTRA_FILE):
        df_cal_classic = pd.read_csv(CALENDARIO_CLASSIC_FILE)
        df_cal_mantra = pd.read_csv(CALENDARIO_MANTRA_FILE)
        giornata_scelta = st.selectbox("Seleziona la Giornata:", df_cal_classic['Giornata'].unique())
        
        col_cal1, col_cal2 = st.columns(2)
        with col_cal1:
            st.info("🛡️ **MATCH CLASSIC**")
            for _, row in df_cal_classic[df_cal_classic['Giornata'] == giornata_scelta].iterrows():
                st.write(f"⚽ {row['Squadra_Casa']} vs {row['Squadra_Trasferta']}")
        with col_cal2:
            st.warning("🎯 **MATCH MANTRA**")
            for _, row in df_cal_mantra[df_cal_mantra['Giornata'] == giornata_scelta].iterrows():
                st.write(f"⚽ {row['Squadra_Casa']} vs {row['Squadra_Trasferta']}")
                
        st.markdown("---")
        if st.button("🗑️ Distruggi e Rigenera Entrambi i Calendari"):
            os.remove(CALENDARIO_CLASSIC_FILE)
            os.remove(CALENDARIO_MANTRA_FILE)
            st.cache_data.clear()
            st.rerun()
    else:
        if st.button("🎲 Genera Doppio Calendario", type="primary"):
            def genera_berger(teams, num_gironi=6):
                match_totali = []
                for girone in range(1, num_gironi + 1):
                    t_copia = teams.copy()
                    n = len(t_copia)
                    for i in range(n - 1):
                        giornata_num = (girone - 1) * (n - 1) + i + 1
                        for j in range(n // 2):
                            casa, trasferta = t_copia[j], t_copia[n - 1 - j]
                            if girone % 2 == 0: casa, trasferta = trasferta, casa
                            match_totali.append({"Giornata": f"Giornata {giornata_num}", "Squadra_Casa": casa, "Squadra_Trasferta": trasferta})
                        t_copia.insert(1, t_copia.pop())
                return pd.DataFrame(match_totali)
            
            t_classic = NOMI_SQUADRE.copy()
            t_mantra = t_classic[1:] + [t_classic[0]]
            
            df_c = genera_berger(t_classic)
            df_m = genera_berger(t_mantra)
            
            df_c.to_csv(CALENDARIO_CLASSIC_FILE, index=False)
            df_m.to_csv(CALENDARIO_MANTRA_FILE, index=False)
            st.cache_data.clear()
            st.rerun()

elif menu == "🌱 Sviluppo Giovani":
    st.subheader("🌱 Accademia Sviluppo Giovani (Level-Up)")
    
    if df_rose.empty:
        st.warning("Il database delle rose è vuoto.")
    else:
        giovani_db = df_rose[(df_rose['Italiano'] == 'Sì') & (df_rose['Status'].isin(['Under 20', 'Under 22', 'Under 24']))].copy()
        if giovani_db.empty:
            st.info("Nessun giovane talento italiano sotto contratto.")
        else:
            df_merged = pd.merge(giovani_db[['Squadra', 'Calciatore', 'Status']], df_bonus, on='Calciatore', how='left')
            df_merged['Presenze'] = df_merged['Presenze'].fillna(0).astype(int)
            
            df_u20 = df_merged[df_merged['Status'] == 'Under 20'].reset_index(drop=True)
            df_u22 = df_merged[df_merged['Status'] == 'Under 22'].reset_index(drop=True)
            df_u24 = df_merged[df_merged['Status'] == 'Under 24'].reset_index(drop=True)
            
            presenze_da_salvare = {}
            
            def disegna_tabella_giovani(df_subset, titolo, divisore, moltiplicatore):
                st.markdown(f"### {titolo}")
                if df_subset.empty:
                    st.info("Nessun giocatore.")
                    return
                c_head = st.columns([2, 3, 2, 2])
                c_head[0].markdown("**Squadra**")
                c_head[1].markdown("**Calciatore**")
                c_head[2].markdown("**Presenze**")
                c_head[3].markdown("**Bonus (+)**")
                st.markdown("---")
                
                for _, row in df_subset.iterrows():
                    nome = row['Calciatore']
                    c_row = st.columns([2, 3, 2, 2])
                    c_row[0].write(row['Squadra'])
                    c_row[1].write(nome)
                    pres_nuove = c_row[2].number_input("Pres", value=int(row['Presenze']), min_value=0, step=1, key=f"p_{nome}", label_visibility="collapsed")
                    presenze_da_salvare[nome] = pres_nuove
                    bonus_calcolato = math.floor(pres_nuove / divisore) * moltiplicatore
                    c_row[3].success(f"**+ {bonus_calcolato}**")
                st.markdown("---")

            disegna_tabella_giovani(df_u20, "⚡ Under 20 Italiani (10 pres. = +1.0)", 10, 1.0)
            disegna_tabella_giovani(df_u22, "⚡ Under 22 Italiani (10 pres. = +0.5)", 10, 0.5)
            disegna_tabella_giovani(df_u24, "⚡ Under 24 Italiani (15 pres. = +0.5)", 15, 0.5)
            
            if st.button("💾 Salva Presenze e Aggiorna Bonus", type="primary"):
                nuovi_dati = pd.DataFrame([{"Calciatore": k, "Presenze": v} for k, v in presenze_da_salvare.items()])
                nuovi_dati.to_csv(BONUS_SVILUPPO_FILE, index=False)
                st.success("✅ Presenze salvate!")
                st.cache_data.clear()
                st.rerun()

elif menu == "⚙️ Cabina Admin":
    st.subheader("⚙️ Cabina di Regia (Inserimento Dati e Calcolo)")
    
    if not os.path.exists(CALENDARIO_CLASSIC_FILE):
        st.warning("⚠️ Genera il Calendario prima di accedere.")
    else:
        tab1, tab2, tab3 = st.tabs(["📝 1. Lavagna Tattica", "✍️ 2. Voti e Motore di Calcolo", "🗄️ 3. Archivio Scontrini"])
        
        with tab1:
            df_calendario = pd.read_csv(CALENDARIO_CLASSIC_FILE)
            
            is_finals_tab1 = st.checkbox("🏟️ Modalità Dual Finals (Schiera per i Playoff)")
            if is_finals_tab1:
                giornate_dispo = [f"Finals G{i}" for i in range(1, 9)]
                giornata_selezionata = st.selectbox("Seleziona Gara Playoff:", giornate_dispo)
            else:
                giornata_selezionata = st.selectbox("Seleziona la Giornata:", df_calendario['Giornata'].unique())
                
            squadra_selezionata = st.selectbox("Seleziona la Squadra (Formazione):", NOMI_SQUADRE)
                
            df_team = df_rose[(df_rose['Squadra'] == squadra_selezionata) & (df_rose['Lista'] != 'Transazioni')]
            
            def format_classic(nome):
                if nome == "--": return "--"
                ruolo = df_team[df_team['Calciatore'] == nome].iloc[0]['Ruolo_Classic']
                return f"⚪ [{ruolo}] {nome}"

            def format_mantra(nome):
                if nome == "--": return "--"
                ruolo_intero = str(df_team[df_team['Calciatore'] == nome].iloc[0]['Ruolo_Mantra'])
                return f"⚪ [{ruolo_intero}] {nome}"
            
            def get_mantra_players(df_team, required_slot):
                allowed_roles = required_slot.split('/')
                valid_players = []
                for _, row in df_team.iterrows():
                    player_roles = str(row['Ruolo_Mantra']).split(';')
                    if any(r.strip() in [pr.strip() for pr in player_roles] for r in allowed_roles):
                        valid_players.append(row['Calciatore'])
                return valid_players

            def get_available(base_list, used_list):
                return ["--"] + [x for x in base_list if x not in used_list and x != "--"]

            portieri_c = df_team[df_team['Ruolo_Classic'] == 'P']['Calciatore'].tolist() if not df_team.empty else []
            difensori_c = df_team[df_team['Ruolo_Classic'] == 'D']['Calciatore'].tolist() if not df_team.empty else []
            centroc_c = df_team[df_team['Ruolo_Classic'] == 'C']['Calciatore'].tolist() if not df_team.empty else []
            attacc_c = df_team[df_team['Ruolo_Classic'] == 'A']['Calciatore'].tolist() if not df_team.empty else []
            tutti_giocatori_m = df_team['Calciatore'].tolist() if not df_team.empty else []

            # CLASSIC
            st.markdown(f"### 🛡️ Formazione CLASSIC - **{squadra_selezionata}**")
            modulo_classic = st.selectbox("Scegli il Modulo Classic:", MODULI_CLASSIC_AMMESSI)
            num_d, num_c, num_a = [int(x) for x in modulo_classic.split("-")]
            titolari_c_selezionati = []
            
            st.write("🧤 **Portiere**")
            p_sel = st.selectbox("1", get_available(portieri_c, titolari_c_selezionati), key="c_p1", format_func=format_classic)
            if p_sel != "--": titolari_c_selezionati.append(p_sel)
            
            st.write("🧱 **Difensori**")
            cols_d = st.columns(num_d)
            for i in range(num_d):
                d_sel = cols_d[i].selectbox(f"D{i+1}", get_available(difensori_c, titolari_c_selezionati), key=f"c_d{i}", format_func=format_classic)
                if d_sel != "--": titolari_c_selezionati.append(d_sel)
                
            st.write("🎯 **Centrocampisti**")
            cols_c = st.columns(num_c)
            for i in range(num_c):
                c_sel = cols_c[i].selectbox(f"C{i+1}", get_available(centroc_c, titolari_c_selezionati), key=f"c_c{i}", format_func=format_classic)
                if c_sel != "--": titolari_c_selezionati.append(c_sel)
                
            st.write("⚔️ **Attaccanti**")
            cols_a = st.columns(num_a)
            for i in range(num_a):
                a_sel = cols_a[i].selectbox(f"A{i+1}", get_available(attacc_c, titolari_c_selezionati), key=f"c_a{i}", format_func=format_classic)
                if a_sel != "--": titolari_c_selezionati.append(a_sel)

            st.write("©️ **Capitano Chioccia (Classic)**")
            possibili_capitani_c = df_team[(df_team['Calciatore'].isin(titolari_c_selezionati)) & (df_team['Italiano'] == 'Sì') & (df_team['Status'] == 'Over 24')]['Calciatore'].tolist() if not df_team.empty else []
            capitano_c = st.selectbox("Seleziona il Capitano:", ["--"] + possibili_capitani_c, format_func=format_classic) if possibili_capitani_c else "--"

            st.markdown("##### 🪑 Panchina Classic")
            panchina_c_selezionata = []
            col_p_c, col_d_c, col_c_c, col_a_c = st.columns(4)
            with col_p_c:
                for i in range(2):
                    p_c = st.selectbox(f"P {i+1}", get_available(portieri_c, titolari_c_selezionati + panchina_c_selezionata), key=f"panch_c_p_{i}", format_func=format_classic)
                    if p_c != "--": panchina_c_selezionata.append(p_c)
            with col_d_c:
                for i in range(3):
                    d_c = st.selectbox(f"D {i+1}", get_available(difensori_c, titolari_c_selezionati + panchina_c_selezionata), key=f"panch_c_d_{i}", format_func=format_classic)
                    if d_c != "--": panchina_c_selezionata.append(d_c)
            with col_c_c:
                for i in range(3):
                    c_c = st.selectbox(f"C {i+1}", get_available(centroc_c, titolari_c_selezionati + panchina_c_selezionata), key=f"panch_c_c_{i}", format_func=format_classic)
                    if c_c != "--": panchina_c_selezionata.append(c_c)
            with col_a_c:
                for i in range(3):
                    a_c = st.selectbox(f"A {i+1}", get_available(attacc_c, titolari_c_selezionati + panchina_c_selezionata), key=f"panch_c_a_{i}", format_func=format_classic)
                    if a_c != "--": panchina_c_selezionata.append(a_c)

            # MANTRA
            st.markdown("---")
            st.markdown(f"### 🎯 Formazione MANTRA - **{squadra_selezionata}**")
            modulo_mantra = st.selectbox("Scegli il Modulo Mantra:", list(MANTRA_MODULI.keys()))
            titolari_m_selezionati = []
            config_mantra = MANTRA_MODULI[modulo_mantra]
            
            for row_idx, linea in enumerate(config_mantra):
                cols_linea = st.columns(len(linea))
                for col_idx, ruolo_richiesto in enumerate(linea):
                    giocatori_validi = get_mantra_players(df_team, ruolo_richiesto) if not df_team.empty else []
                    sel_m = cols_linea[col_idx].selectbox(f"[{ruolo_richiesto}]", get_available(giocatori_validi, titolari_m_selezionati), key=f"m_{row_idx}_{col_idx}", format_func=format_mantra)
                    if sel_m != "--": titolari_m_selezionati.append(sel_m)
            
            st.write("©️ **Capitano Chioccia (Mantra)**")
            possibili_capitani_m = df_team[(df_team['Calciatore'].isin(titolari_m_selezionati)) & (df_team['Italiano'] == 'Sì') & (df_team['Status'] == 'Over 24')]['Calciatore'].tolist() if not df_team.empty else []
            capitano_m = st.selectbox("Seleziona il Capitano Mantra:", ["--"] + possibili_capitani_m, format_func=format_mantra) if possibili_capitani_m else "--"

            st.markdown("##### 🪑 Panchina Mantra (11 Slot Liberi)")
            panchina_m_selezionata = []
            cols_panch_m = st.columns(6)
            for i in range(11):
                p_m = cols_panch_m[i % 6].selectbox(f"Slot {i+1}", get_available(tutti_giocatori_m, titolari_m_selezionati + panchina_m_selezionata), key=f"panch_m_{i}", format_func=format_mantra)
                if p_m != "--": panchina_m_selezionata.append(p_m)

            st.markdown("---")
            if st.button("💾 Salva Formazioni", type="primary"):
                errori = []
                if len(titolari_c_selezionati) != 11: errori.append("Inserisci esattamente 11 titolari Classic.")
                if len(titolari_m_selezionati) != 11: errori.append("Inserisci esattamente 11 titolari Mantra.")
                if capitano_c == "--": errori.append("Capitano Classic mancante o non valido.")
                if capitano_m == "--": errori.append("Capitano Mantra mancante o non valido.")

                if errori:
                    for e in errori: st.error(f"⚠️ {e}")
                else:
                    nuovi_dati = pd.DataFrame([{
                        "Giornata": giornata_selezionata, "Squadra": squadra_selezionata, 
                        "Modulo_Classic": modulo_classic, "Titolari_Classic": ",".join(titolari_c_selezionati), "Panchina_Classic": ",".join(panchina_c_selezionata), "Capitano_Classic": capitano_c,
                        "Modulo_Mantra": modulo_mantra, "Titolari_Mantra": ",".join(titolari_m_selezionati), "Panchina_Mantra": ",".join(panchina_m_selezionata), "Capitano_Mantra": capitano_m
                    }])
                    if os.path.exists(FORMAZIONI_FILE):
                        df_esistente = pd.read_csv(FORMAZIONI_FILE)
                        df_esistente = df_esistente[~((df_esistente['Giornata'] == giornata_selezionata) & (df_esistente['Squadra'] == squadra_selezionata))]
                        df_finale = pd.concat([df_esistente, nuovi_dati], ignore_index=True)
                    else: df_finale = nuovi_dati
                    df_finale.to_csv(FORMAZIONI_FILE, index=False)
                    st.success("✅ Formazioni salvate!")
                    st.cache_data.clear()

        # --- TAB 2: INSERIMENTO VOTI E MOTORE SUBENTRI ---
        with tab2:
            st.markdown("### ✍️ Inserimento Voti e Motore Sostituzioni")
            
            df_calendario = pd.read_csv(CALENDARIO_CLASSIC_FILE)
            col_vg, col_vs = st.columns(2)
            
            is_finals_voti = st.checkbox("🏟️ Modalità Dual Finals (Playoff a eliminazione)")
            if is_finals_voti:
                giornate_dispo = [f"Finals G{i}" for i in range(1, 9)]
                with col_vg: v_giornata = st.selectbox("Seleziona Gara Playoff:", giornate_dispo, key="v_gio2")
                
                st.markdown("#### ⚖️ Parametri Gara Playoff")
                leg_finale = st.radio("Turno", ["Andata (Solo Classic)", "Ritorno (Solo Mantra)"])
                bonus_ingresso = 0.0
                if leg_finale == "Andata (Solo Classic)":
                    media_riposo = st.number_input("Media Punti periodo di riposo (Calcolo Bonus Ingresso)", min_value=0.0, value=60.0, step=0.5)
                    bonus_ingresso = max(0, (media_riposo - 60) / 2)
                    st.info(f"Bonus Ingresso Spettante: +{bonus_ingresso:.2f} Punti")
            else:
                with col_vg: v_giornata = st.selectbox("Seleziona la Giornata:", df_calendario['Giornata'].unique(), key="v_gio2")
                
            with col_vs: v_squadra = st.selectbox("Seleziona la Squadra:", NOMI_SQUADRE, key="v_squ2")
            
            is_nextgen_cup = False
            if not is_finals_voti:
                match_g = re.search(r'\d+', v_giornata)
                giornata_num = int(match_g.group()) if match_g else 0
                gettoni_usati = 0
                if os.path.exists(STORICO_FILE):
                    df_st_temp = pd.read_csv(STORICO_FILE)
                    giornate_fase1 = [f"Giornata {i}" for i in range(1, 11)]
                    gettoni_usati = len(df_st_temp[(df_st_temp['Squadra'] == v_squadra) & (df_st_temp['NextGen_Attiva'] == True) & (df_st_temp['Giornata'].isin(giornate_fase1))])
                
                st.markdown("---")
                st.markdown("#### 🏆 Attivazione NextGen Cup")
                if giornata_num <= 10:
                    if gettoni_usati >= 5: st.error("⚠️ Hai già esaurito le 5 chiamate Jolly disponibili per la Fase 1.")
                    else: is_nextgen_cup = st.checkbox(f"La squadra {v_squadra} spende il Gettone NextGen Cup ({5 - gettoni_usati} rimasti in Fase 1)")
                elif giornata_num == 11:
                    st.info("📌 Giornata 11: Turno di NextGen Cup OBBLIGATORIO per chiudere la Fase 1.")
                    is_nextgen_cup = True
                else:
                    st.info(f"🏆 Fase 2 NextGen Cup (Giornata {giornata_num}). L'Andata usa il punteggio Classic, il Ritorno il punteggio Mantra.")
                    is_nextgen_cup = st.checkbox(f"Applica moltiplicatori stranieri per la Fase 2 NextGen Cup", value=True)
            
            st.markdown("---")
            
            formazione_salvata = df_formazioni[(df_formazioni['Giornata'] == v_giornata) & (df_formazioni['Squadra'] == v_squadra)]
            
            if formazione_salvata.empty:
                st.warning("⚠️ Nessuna formazione trovata! Salvala prima nella Tab 1.")
            else:
                f_data = formazione_salvata.iloc[0]
                mod_c_originale = f_data['Modulo_Classic']
                mod_m_originale = f_data['Modulo_Mantra']
                
                tit_c = f_data['Titolari_Classic'].split(',') if pd.notna(f_data['Titolari_Classic']) else []
                pan_c = f_data['Panchina_Classic'].split(',') if pd.notna(f_data['Panchina_Classic']) else []
                cap_c = f_data['Capitano_Classic']
                
                tit_m = f_data['Titolari_Mantra'].split(',') if pd.notna(f_data['Titolari_Mantra']) else []
                pan_m = f_data['Panchina_Mantra'].split(',') if pd.notna(f_data['Panchina_Mantra']) else []
                cap_m = f_data['Capitano_Mantra']
                
                rimanenti_2x2x2 = df_powerups.loc[df_powerups['Squadra'] == v_squadra, 'Doppio_Cap'].iloc[0]
                usa_2x2x2 = False
                cap2_c = "--"
                cap2_m = "--"
                if rimanenti_2x2x2 > 0:
                    usa_2x2x2 = st.checkbox(f"©️ Usa Power-Up: Il 2x2x2 (Doppio Capitano) - Rimasti: {rimanenti_2x2x2}")
                    if usa_2x2x2:
                        c_cap1, c_cap2 = st.columns(2)
                        with c_cap1: cap2_c = st.selectbox("Seleziona 2° Capitano Classic:", ["--"] + tit_c)
                        with c_cap2: cap2_m = st.selectbox("Seleziona 2° Capitano Mantra:", ["--"] + tit_m)
                
                convocati = list(set(tit_c + pan_c + tit_m + pan_m))
                df_team_voti = df_rose[(df_rose['Squadra'] == v_squadra) & (df_rose['Calciatore'].isin(convocati))]
                
                voti_inseriti = {}
                
                st.markdown("---")
                for idx, row in df_team_voti.iterrows():
                    nome = row['Calciatore']
                    c_nome, c_voto, c_gol, c_ass, c_amm, c_esp = st.columns([2.5, 1.5, 1.2, 1.2, 1, 1])
                    
                    is_sv = c_nome.checkbox(f"**S.V.** | {nome}", value=False, key=f"sv_{nome}")
                    voto = c_voto.number_input("Voto", value=6.0, step=0.5, min_value=1.0, max_value=10.0, key=f"voto_{nome}")
                    gol = c_gol.number_input("Gol", value=0, step=1, min_value=0, key=f"gol_{nome}")
                    ass = c_ass.number_input("Assist", value=0, step=1, min_value=0, key=f"ass_{nome}")
                    amm = c_amm.number_input("Gialli", value=0, step=1, min_value=0, max_value=2, key=f"amm_{nome}")
                    esp = c_esp.number_input("Rossi", value=0, step=1, min_value=0, max_value=1, key=f"esp_{nome}")
                    
                    with st.expander(f"➕ Eventi Rari (Rigori, Autogol, Portiere) - {nome}"):
                        ce1, ce2, ce3, ce4, ce5, ce6 = st.columns(6)
                        aut = ce1.number_input("Autogol", value=0, step=1, min_value=0, key=f"aut_{nome}")
                        r_seg = ce2.number_input("Rig. Segn.", value=0, step=1, min_value=0, key=f"rseg_{nome}")
                        r_sba = ce3.number_input("Rig. Sbag.", value=0, step=1, min_value=0, key=f"rsba_{nome}")
                        g_sub = ce4.number_input("Gol Sub.", value=0, step=1, min_value=0, key=f"gsub_{nome}")
                        r_par = ce5.number_input("Rig. Par.", value=0, step=1, min_value=0, key=f"rpar_{nome}")
                        imb = ce6.checkbox("Rete Inviolata (+1)", key=f"imb_{nome}")
                        
                    voti_inseriti[nome] = {
                        "sv": is_sv, "voto": voto, "gol": gol, "ass": ass, "amm": amm, "esp": esp, 
                        "aut": aut, "r_seg": r_seg, "r_sba": r_sba, "g_sub": g_sub, "r_par": r_par, "imb": imb
                    }
                    st.divider()

                st.markdown("---")
                if st.button("🧮 Esegui Sostituzioni e Calcola", type="primary"):
                    
                    def get_bonus_sviluppo(nome_giocatore, status_giocatore):
                        if df_bonus.empty: return 0.0
                        match = df_bonus[df_bonus['Calciatore'] == nome_giocatore]
                        if match.empty: return 0.0
                        p = int(match.iloc[0]['Presenze'])
                        if status_giocatore == 'Under 20': return math.floor(p/10) * 1.0
                        elif status_giocatore == 'Under 22': return math.floor(p/10) * 0.5
                        elif status_giocatore == 'Under 24': return math.floor(p/15) * 0.5
                        return 0.0

                    def esegui_algoritmo(calcolo_per_coppa=False):
                        def process_player(nome, d_voto, capitano, is_adattato=False, cap_sec="--"):
                            is_sv = d_voto['sv']
                            is_red = d_voto['esp'] > 0
                            is_bonus = (d_voto['gol'] > 0) or (d_voto['ass'] > 0)
                            
                            voto_base = d_voto['voto']
                            g_db = df_team_voti[df_team_voti['Calciatore'] == nome].iloc[0]
                            
                            if is_sv:
                                if is_red: voto_base = 4.0
                                elif is_bonus: voto_base = 6.0
                                else: return 0, 0, True, 0, 0, ""
                                    
                            b_sviluppo = 0.0
                            log = ""
                            if g_db['Italiano'] == 'Sì' and g_db['Status'] in ['Under 20', 'Under 22', 'Under 24']:
                                b_sviluppo = get_bonus_sviluppo(nome, g_db['Status'])
                                voto_base += b_sviluppo
                                if b_sviluppo > 0: log += f" | 📈 LVL (+{b_sviluppo})"

                            b_imb = 1 if d_voto['imb'] else 0
                            b_base = (d_voto['gol'] * 3) + (d_voto['ass'] * 1) + (d_voto['r_seg'] * 3) + (d_voto['r_par'] * 3) + b_imb
                            m_base = (d_voto['amm'] * 0.5) + (d_voto['esp'] * 1) + (d_voto['aut'] * 2) + (d_voto['r_sba'] * 3) + (d_voto['g_sub'] * 1)
                            
                            if is_adattato: m_base += 1.0
                            b, m = b_base, m_base
                            
                            if nome == capitano or nome == cap_sec:
                                b *= 2; m *= 2; log += " | 🌟 CAP"
                                
                            is_giovane = g_db['Status'] in ['Under 20', 'Under 22', 'Under 24']
                            is_italiano = g_db['Italiano'] == 'Sì'
                            
                            if is_italiano or (calcolo_per_coppa and is_giovane):
                                if g_db['Status'] == 'Under 20': b *= 2.5; log += " | ⚡ U20"
                                elif g_db['Status'] == 'Under 22': b *= 2.0; log += " | ⚡ U22"
                                elif g_db['Status'] == 'Under 24': b *= 1.5; log += " | ⚡ U24"
                                if calcolo_per_coppa and not is_italiano: log += " 🌍(Str)"
                                    
                            fanta = voto_base + b - m
                            return voto_base, fanta, False, b, m, log

                        def crea_scontrino_riga(nome, ruolo_str, vb, fv, d_voto, log, extra_txt=""):
                            if d_voto['sv'] and d_voto['esp'] == 0 and d_voto['gol'] == 0 and d_voto['ass'] == 0:
                                return f"❌ [{ruolo_str}] {nome} (S.V.) {extra_txt}"
                            ic = ""
                            if d_voto['gol'] > 0: ic += "⚽"*d_voto['gol']
                            if d_voto['ass'] > 0: ic += "🎯"*d_voto['ass']
                            if d_voto['esp'] > 0: ic += "🟥"
                            if d_voto['aut'] > 0: ic += "💥"*d_voto['aut']
                            return f"[{ruolo_str}] {nome} {ic} {extra_txt} | Voto: {vb} ➡️ Fanta: {fv} {log}"

                        def conta_ruoli_classic(lista_nomi):
                            ruoli = {'P':0, 'D':0, 'C':0, 'A':0}
                            for n in lista_nomi: ruoli[df_team_voti[df_team_voti['Calciatore'] == n].iloc[0]['Ruolo_Classic']] += 1
                            return f"{ruoli['D']}-{ruoli['C']}-{ruoli['A']}"

                        def can_fill_mantra(players, slots):
                            if not players: return True
                            def solve(p_idx, used):
                                if p_idx == len(players): return True
                                p_roles = [r.strip() for r in str(df_team_voti[df_team_voti['Calciatore'] == players[p_idx]].iloc[0]['Ruolo_Mantra']).split(';')]
                                for i, s in enumerate(slots):
                                    if i not in used:
                                        s_roles = [r.strip() for r in s.split('/')]
                                        if any(pr in s_roles for pr in p_roles):
                                            used.add(i)
                                            if solve(p_idx + 1, used): return True
                                            used.remove(i)
                                return False
                            return solve(0, set())

                        def is_valid_any_mantra(players):
                            for mod, grid in MANTRA_MODULI.items():
                                slots = [s for row in grid for s in row]
                                if can_fill_mantra(players, slots): return True
                            return False

                        # CLASSIC
                        tot_c, scontrino_txt_c = 0.0, ""
                        if not is_finals_voti or (is_finals_voti and leg_finale == "Andata (Solo Classic)"):
                            panch_c_stats = {}
                            for p in pan_c:
                                vb, fv, sv, b, m, l = process_player(p, voti_inseriti[p], cap_c, cap_sec=cap2_c)
                                if not sv: panch_c_stats[p] = fv
                            valid_panch_c = sorted(panch_c_stats.keys(), key=lambda x: panch_c_stats[x], reverse=True)

                            titolari_c_finali = []
                            scontrino_c_righe = []
                            cambi_c = 0
                            usati_c = set()

                            for t in tit_c:
                                r_t = df_team_voti[df_team_voti['Calciatore'] == t].iloc[0]['Ruolo_Classic']
                                vb, fv, sv, b, m, l = process_player(t, voti_inseriti[t], cap_c, cap_sec=cap2_c)
                                
                                if not sv:
                                    titolari_c_finali.append(t)
                                    scontrino_c_righe.append(crea_scontrino_riga(t, r_t, vb, fv, voti_inseriti[t], l))
                                else:
                                    sub_fatto = False
                                    if cambi_c < 5:
                                        for p in valid_panch_c:
                                            if p not in usati_c and df_team_voti[df_team_voti['Calciatore'] == p].iloc[0]['Ruolo_Classic'] == r_t:
                                                titolari_c_finali.append(p)
                                                usati_c.add(p)
                                                cambi_c += 1
                                                vb_p, fv_p, _, _, _, l_p = process_player(p, voti_inseriti[p], cap_c, cap_sec=cap2_c)
                                                scontrino_c_righe.append(crea_scontrino_riga(t, r_t, 0, 0, voti_inseriti[t], ""))
                                                scontrino_c_righe.append(crea_scontrino_riga(p, r_t, vb_p, fv_p, voti_inseriti[p], l_p, f"(🔄 IN per {t})"))
                                                sub_fatto = True
                                                break
                                        if not sub_fatto:
                                            for p in valid_panch_c:
                                                if p not in usati_c:
                                                    test_11 = titolari_c_finali + [p] + [x for x in tit_c[tit_c.index(t)+1:] if not process_player(x, voti_inseriti[x], cap_c)[2]]
                                                    if conta_ruoli_classic(test_11) in MODULI_CLASSIC_AMMESSI:
                                                        r_p = df_team_voti[df_team_voti['Calciatore'] == p].iloc[0]['Ruolo_Classic']
                                                        titolari_c_finali.append(p)
                                                        usati_c.add(p)
                                                        cambi_c += 1
                                                        vb_p, fv_p, _, _, _, l_p = process_player(p, voti_inseriti[p], cap_c, cap_sec=cap2_c)
                                                        scontrino_c_righe.append(crea_scontrino_riga(t, r_t, 0, 0, voti_inseriti[t], ""))
                                                        scontrino_c_righe.append(crea_scontrino_riga(p, r_p, vb_p, fv_p, voti_inseriti[p], l_p, f"(🔄 IN per {t} - Cambio Mod.)"))
                                                        sub_fatto = True
                                                        break
                                    if not sub_fatto:
                                        scontrino_c_righe.append(f"❌ [{r_t}] {t} (S.V. - Nessun cambio)")

                            voti_dif_c, voto_por_c = [], None
                            for n in titolari_c_finali:
                                r = df_team_voti[df_team_voti['Calciatore'] == n].iloc[0]['Ruolo_Classic']
                                vb, fv, _, _, _, _ = process_player(n, voti_inseriti[n], cap_c, cap_sec=cap2_c)
                                tot_c += fv
                                if r == 'P': voto_por_c = vb
                                elif r == 'D': voti_dif_c.append(vb)
                                
                            mod_c, media_c = 0, 0.0
                            if len(voti_dif_c) >= 4 and voto_por_c is not None:
                                media_c = (voto_por_c + sum(sorted(voti_dif_c, reverse=True)[:3])) / 4
                                if media_c >= 7.00: mod_c = 6
                                elif media_c >= 6.75: mod_c = 4
                                elif media_c >= 6.50: mod_c = 3
                                elif media_c >= 6.25: mod_c = 2
                                elif media_c >= 6.00: mod_c = 1
                            tot_c += mod_c
                            
                            b_ingresso_txt = ""
                            if is_finals_voti and leg_finale == "Andata (Solo Classic)":
                                tot_c += bonus_ingresso
                                b_ingresso_txt = f"\nBONUS INGRESSO SEEDING: +{bonus_ingresso:.2f}\n"

                            tipo = "🏆 NEXTGEN CUP" if calcolo_per_coppa else "⚽ REGULAR SEASON"
                            if is_finals_voti: tipo = "🏟️ DUAL FINALS (Andata Classic)"
                            scontrino_txt_c = f"SQUADRA: {v_squadra} | GIORNATA: {v_giornata}\n[{tipo}]\n" + "-"*50 + "\n" + "\n".join(scontrino_c_righe) + "\n" + "-"*50 + f"\nMODIFICATORE DIFESA: +{mod_c} (Media: {media_c:.3f}){b_ingresso_txt}\n" + "="*50 + f"\nTOTALE CLASSIC: {tot_c} Punti"

                        # MANTRA
                        tot_m, scontrino_txt_m = 0.0, ""
                        if not is_finals_voti or (is_finals_voti and leg_finale == "Ritorno (Solo Mantra)"):
                            panch_m_stats = {}
                            for p in pan_m:
                                vb, fv, sv, b, m, l = process_player(p, voti_inseriti[p], cap_m, cap_sec=cap2_m)
                                if not sv: panch_m_stats[p] = fv
                            valid_panch_m = sorted(panch_m_stats.keys(), key=lambda x: panch_m_stats[x], reverse=True)

                            titolari_m_finali = []
                            scontrino_m_righe = []
                            cambi_m = 0
                            usati_m = set()
                            
                            flatten_slots = [item for sublist in MANTRA_MODULI[mod_m_originale] for item in sublist]
                            playing_tits_m = [t for t in tit_m if not process_player(t, voti_inseriti[t], cap_m)[2]]
                            
                            for i, t in enumerate(tit_m):
                                r_t = str(df_team_voti[df_team_voti['Calciatore'] == t].iloc[0]['Ruolo_Mantra'])
                                vb, fv, sv, b, m, l = process_player(t, voti_inseriti[t], cap_m, cap_sec=cap2_m)
                                
                                if not sv:
                                    titolari_m_finali.append(t)
                                    scontrino_m_righe.append(crea_scontrino_riga(t, r_t, vb, fv, voti_inseriti[t], l))
                                else:
                                    sub_fatto = False
                                    target_slot = flatten_slots[i]
                                    
                                    if cambi_m < 5:
                                        for p in valid_panch_m:
                                            if p not in usati_m and can_fill_mantra([p], [target_slot]):
                                                titolari_m_finali.append(p)
                                                usati_m.add(p)
                                                cambi_m += 1
                                                vb_p, fv_p, _, _, _, l_p = process_player(p, voti_inseriti[p], cap_m, cap_sec=cap2_m)
                                                scontrino_m_righe.append(crea_scontrino_riga(t, r_t, 0, 0, voti_inseriti[t], ""))
                                                scontrino_m_righe.append(crea_scontrino_riga(p, str(df_team_voti[df_team_voti['Calciatore'] == p].iloc[0]['Ruolo_Mantra']), vb_p, fv_p, voti_inseriti[p], l_p, f"(🔄 IN Diretto per {t})"))
                                                sub_fatto = True
                                                break
                                        
                                        if not sub_fatto:
                                            for p in valid_panch_m:
                                                if p not in usati_m and is_valid_any_mantra(playing_tits_m + titolari_m_finali + [p]):
                                                    titolari_m_finali.append(p)
                                                    usati_m.add(p)
                                                    cambi_m += 1
                                                    vb_p, fv_p, _, _, _, l_p = process_player(p, voti_inseriti[p], cap_m, cap_sec=cap2_m)
                                                    scontrino_m_righe.append(crea_scontrino_riga(t, r_t, 0, 0, voti_inseriti[t], ""))
                                                    scontrino_m_righe.append(crea_scontrino_riga(p, str(df_team_voti[df_team_voti['Calciatore'] == p].iloc[0]['Ruolo_Mantra']), vb_p, fv_p, voti_inseriti[p], l_p, f"(🔄 IN Cambio Mod. per {t})"))
                                                    sub_fatto = True
                                                    break
                                                    
                                        if not sub_fatto:
                                            for p in valid_panch_m:
                                                if p not in usati_m:
                                                    titolari_m_finali.append(p)
                                                    usati_m.add(p)
                                                    cambi_m += 1
                                                    vb_p, fv_p, _, _, _, l_p = process_player(p, voti_inseriti[p], cap_m, is_adattato=True, cap_sec=cap2_m)
                                                    scontrino_m_righe.append(crea_scontrino_riga(t, r_t, 0, 0, voti_inseriti[t], ""))
                                                    scontrino_m_righe.append(crea_scontrino_riga(p, str(df_team_voti[df_team_voti['Calciatore'] == p].iloc[0]['Ruolo_Mantra']), vb_p, fv_p, voti_inseriti[p], l_p + " | ⚠️ ADATTATO (-1)", f"(🔄 IN Adattato per {t})"))
                                                    sub_fatto = True
                                                    break
                                                    
                                    if not sub_fatto:
                                        scontrino_m_righe.append(f"❌ [{r_t}] {t} (S.V. - Nessun cambio)")

                            voti_dif_m, voto_por_m = [], None
                            for n in titolari_m_finali:
                                r = str(df_team_voti[df_team_voti['Calciatore'] == n].iloc[0]['Ruolo_Mantra']).split(';')
                                is_adattato = any(n in riga and "⚠️ ADATTATO" in riga for riga in scontrino_m_righe)
                                vb, fv, _, _, _, _ = process_player(n, voti_inseriti[n], cap_m, is_adattato=is_adattato, cap_sec=cap2_m)
                                tot_m += fv
                                if any(x.strip() == 'Por' for x in r): voto_por_m = vb
                                elif any(x.strip() in ['Dc', 'Dd', 'Ds', 'E'] for x in r): voti_dif_m.append(vb)
                                
                            mod_m, media_m = 0, 0.0
                            if len(voti_dif_m) >= 4 and voto_por_m is not None:
                                media_m = (voto_por_m + sum(sorted(voti_dif_m, reverse=True)[:3])) / 4
                                if media_m >= 7.00: mod_m = 6
                                elif media_m >= 6.75: mod_m = 4
                                elif media_m >= 6.50: mod_m = 3
                                elif media_m >= 6.25: mod_m = 2
                                elif media_m >= 6.00: mod_m = 1
                            tot_m += mod_m

                            tipo = "🏆 NEXTGEN CUP" if calcolo_per_coppa else "⚽ REGULAR SEASON"
                            if is_finals_voti: tipo = "🏟️ DUAL FINALS (Ritorno Mantra)"
                            scontrino_txt_m = f"SQUADRA: {v_squadra} | GIORNATA: {v_giornata}\n[{tipo}]\n" + "-"*50 + "\n" + "\n".join(scontrino_m_righe) + "\n" + "-"*50 + f"\nMODIFICATORE DIFESA: +{mod_m} (Media: {media_m:.3f})\n" + "="*50 + f"\nTOTALE MANTRA: {tot_m} Punti"
                        
                        return tot_c, scontrino_txt_c, tot_m, scontrino_txt_m

                    # --- ESECUZIONE DEL MOTORE ---
                    tot_c_reg, sco_c_reg, tot_m_reg, sco_m_reg = esegui_algoritmo(calcolo_per_coppa=False)
                    
                    tot_ng = 0.0
                    sco_c_ng, sco_m_ng = "", ""
                    if is_nextgen_cup and not is_finals_voti:
                        tot_c_ng, sco_c_ng, tot_m_ng, sco_m_ng = esegui_algoritmo(calcolo_per_coppa=True)
                        tot_ng = (tot_c_ng + tot_m_ng) / 2
                    
                    if usa_2x2x2:
                        df_powerups.loc[df_powerups['Squadra'] == v_squadra, 'Doppio_Cap'] -= 1
                        df_powerups.to_csv(POWERUPS_FILE, index=False)
                    
                    # --- SALVATAGGIO IN ARCHIVIO ---
                    nuovo_salvataggio = pd.DataFrame([{
                        "Giornata": v_giornata, "Squadra": v_squadra, 
                        "Totale_Classic": tot_c_reg, "Scontrino_Classic": sco_c_reg,
                        "Totale_Mantra": tot_m_reg, "Scontrino_Mantra": sco_m_reg,
                        "NextGen_Attiva": is_nextgen_cup,
                        "Totale_NextGen": tot_ng, "Scontrino_NG_C": sco_c_ng, "Scontrino_NG_M": sco_m_ng,
                        "Fase_Finals": is_finals_voti
                    }])
                    
                    if os.path.exists(STORICO_FILE):
                        df_storico = pd.read_csv(STORICO_FILE)
                        df_storico = df_storico[~((df_storico['Giornata'] == v_giornata) & (df_storico['Squadra'] == v_squadra))]
                        df_storico = pd.concat([df_storico, nuovo_salvataggio], ignore_index=True)
                    else: df_storico = nuovo_salvataggio
                    df_storico.to_csv(STORICO_FILE, index=False)
                    
                    st.success("✅ Calcolo completato e salvato in Archivio!")
                    
                    if is_finals_voti:
                        if leg_finale == "Andata (Solo Classic)": st.info(sco_c_reg.replace("\n", "  \n"))
                        else: st.warning(sco_m_reg.replace("\n", "  \n"))
                    else:
                        st.markdown("### ⚽ RISULTATI REGULAR SEASON")
                        c1, c2 = st.columns(2)
                        with c1: st.info(sco_c_reg.replace("\n", "  \n"))
                        with c2: st.warning(sco_m_reg.replace("\n", "  \n"))
                        
                        if is_nextgen_cup:
                            st.markdown("---")
                            st.markdown("### 🏆 RISULTATI NEXTGEN CUP")
                            st.metric("PUNTEGGIO FINALE DI COPPA DELLA SQUADRA", f"{tot_ng:.2f} Punti")
                            c3, c4 = st.columns(2)
                            with c3: st.info(sco_c_ng.replace("\n", "  \n"))
                            with c4: st.warning(sco_m_ng.replace("\n", "  \n"))

        # --- TAB 3: ARCHIVIO ---
        with tab3:
            st.markdown("### 🗄️ Archivio Ufficiale Scontrini")
            if os.path.exists(STORICO_FILE):
                df_storico = pd.read_csv(STORICO_FILE)
                filtro = st.selectbox("Filtra per Squadra:", ["Tutte"] + NOMI_SQUADRE)
                if filtro != "Tutte": df_storico = df_storico[df_storico['Squadra'] == filtro]
                
                for _, row in df_storico.iterrows():
                    testo_espander = f"Giornata: {row['Giornata']} | {row['Squadra']} | Classic: {row['Totale_Classic']} pt | Mantra: {row['Totale_Mantra']} pt"
                    if row.get('NextGen_Attiva', False):
                        testo_espander += f" | 🏆 NextGen Cup: {row.get('Totale_NextGen', 0):.2f} pt"
                    if row.get('Fase_Finals', False):
                        testo_espander = f"🏟️ {row['Giornata']} | {row['Squadra']} | Punteggio Gara: {max(row['Totale_Classic'], row['Totale_Mantra'])} pt"
                        
                    with st.expander(testo_espander):
                        c1, c2 = st.columns(2)
                        if row.get('Fase_Finals', False):
                            if row['Totale_Classic'] > 0: c1.markdown(str(row['Scontrino_Classic']).replace("\n", "  \n"))
                            if row['Totale_Mantra'] > 0: c2.markdown(str(row['Scontrino_Mantra']).replace("\n", "  \n"))
                        else:
                            st.markdown("#### ⚽ Regular Season")
                            c1.markdown(str(row['Scontrino_Classic']).replace("\n", "  \n"))
                            c2.markdown(str(row['Scontrino_Mantra']).replace("\n", "  \n"))
                            
                            if row.get('NextGen_Attiva', False):
                                st.markdown("---")
                                st.markdown(f"#### 🏆 NextGen Cup (Punteggio Finale: **{row.get('Totale_NextGen', 0):.2f} pt**)")
                                c3, c4 = st.columns(2)
                                c3.markdown(str(row.get('Scontrino_NG_C', '')).replace("\n", "  \n"))
                                c4.markdown(str(row.get('Scontrino_NG_M', '')).replace("\n", "  \n"))
            else:
                st.info("L'archivio è ancora vuoto.")

# =========================================================
# CLASSIFICHE, COMPETIZIONI E GENERATORE REPORT
# =========================================================
elif menu == "🏆 Classifiche e Competizioni":
    st.subheader("🏆 Classifiche Ufficiali, Tabellone e Report")
    
    df_ng_cup = pd.DataFrame(columns=['Squadra', 'Punteggio Cumulato', 'Gettoni Giocati'])
    
    if not os.path.exists(STORICO_FILE) or not os.path.exists(CALENDARIO_CLASSIC_FILE) or not os.path.exists(CALENDARIO_MANTRA_FILE):
        st.warning("⚠️ Mancano i dati dell'archivio o i calendari. Calcola almeno una giornata.")
    else:
        df_storico = pd.read_csv(STORICO_FILE)
        df_cal_c = pd.read_csv(CALENDARIO_CLASSIC_FILE)
        df_cal_m = pd.read_csv(CALENDARIO_MANTRA_FILE)
        
        def get_goals(fantapunti):
            if fantapunti < 66: return 0
            return math.floor((fantapunti - 66) / 6) + 1

        def calcola_classifiche_fino_a(giornata_limite_num):
            f1_pts_temp = {s: 0 for s in NOMI_SQUADRE}
            h2h_c_pts_temp = {s: 0 for s in NOMI_SQUADRE}
            h2h_m_pts_temp = {s: 0 for s in NOMI_SQUADRE}
            ng_pts_temp = {s: 0.0 for s in NOMI_SQUADRE}
            ng_played_temp = {s: 0 for s in NOMI_SQUADRE}
            
            # SCUDO ANTI-ERRORE: Inizializza i vecchi team "fantasma" presenti nello storico per evitare crash
            for team_storico in df_storico['Squadra'].unique():
                if team_storico not in f1_pts_temp:
                    f1_pts_temp[team_storico] = 0; h2h_c_pts_temp[team_storico] = 0; h2h_m_pts_temp[team_storico] = 0
                    ng_pts_temp[team_storico] = 0.0; ng_played_temp[team_storico] = 0
                    
            for team_cal in df_cal_c['Squadra_Casa'].unique().tolist() + df_cal_c['Squadra_Trasferta'].unique().tolist():
                if team_cal not in f1_pts_temp:
                    f1_pts_temp[team_cal] = 0; h2h_c_pts_temp[team_cal] = 0; h2h_m_pts_temp[team_cal] = 0
                    ng_pts_temp[team_cal] = 0.0; ng_played_temp[team_cal] = 0

            giornate_calcolate = df_storico['Giornata'].unique()
            for gg in giornate_calcolate:
                match_g = re.search(r'\d+', gg)
                gg_num = int(match_g.group()) if match_g else 0
                
                if "Finale" in gg or "Preliminare" in gg or "Quarti" in gg or "Semifinale" in gg: continue
                if gg_num > giornata_limite_num: continue
                    
                df_g = df_storico[df_storico['Giornata'] == gg]
                
                df_c_sort = df_g.sort_values(by='Totale_Classic', ascending=False).reset_index(drop=True)
                for i, row in df_c_sort.iterrows():
                    f1_pts_temp[row['Squadra']] += [15, 12, 10, 8, 6, 4][i] if i < 6 else 0
                    
                df_m_sort = df_g.sort_values(by='Totale_Mantra', ascending=False).reset_index(drop=True)
                for i, row in df_m_sort.iterrows():
                    f1_pts_temp[row['Squadra']] += [6, 5, 4, 3, 2, 1][i] if i < 6 else 0
                    
                df_g['Tot_Combo'] = df_g['Totale_Classic'] + df_g['Totale_Mantra']
                max_combo = df_g['Tot_Combo'].max()
                for t in df_g[df_g['Tot_Combo'] == max_combo]['Squadra']:
                    f1_pts_temp[t] += 1
                    
                matches_c = df_cal_c[df_cal_c['Giornata'] == gg]
                for _, match in matches_c.iterrows():
                    casa, trasferta = match['Squadra_Casa'], match['Squadra_Trasferta']
                    dati_casa = df_g[df_g['Squadra'] == casa]
                    dati_trasf = df_g[df_g['Squadra'] == trasferta]
                    if not dati_casa.empty and not dati_trasf.empty:
                        gol_c_casa = get_goals(dati_casa.iloc[0]['Totale_Classic'])
                        gol_c_trasf = get_goals(dati_trasf.iloc[0]['Totale_Classic'])
                        if gol_c_casa > gol_c_trasf: h2h_c_pts_temp[casa] += 3
                        elif gol_c_casa < gol_c_trasf: h2h_c_pts_temp[trasferta] += 3
                        else: h2h_c_pts_temp[casa] += 1; h2h_c_pts_temp[trasferta] += 1
                            
                matches_m = df_cal_m[df_cal_m['Giornata'] == gg]
                for _, match in matches_m.iterrows():
                    casa, trasferta = match['Squadra_Casa'], match['Squadra_Trasferta']
                    dati_casa = df_g[df_g['Squadra'] == casa]
                    dati_trasf = df_g[df_g['Squadra'] == trasferta]
                    if not dati_casa.empty and not dati_trasf.empty:
                        gol_m_casa = get_goals(dati_casa.iloc[0]['Totale_Mantra'])
                        gol_m_trasf = get_goals(dati_trasf.iloc[0]['Totale_Mantra'])
                        if gol_m_casa > gol_m_trasf: h2h_m_pts_temp[casa] += 3
                        elif gol_m_casa < gol_m_trasf: h2h_m_pts_temp[trasferta] += 3
                        else: h2h_m_pts_temp[casa] += 1; h2h_m_pts_temp[trasferta] += 1

                for _, row in df_g.iterrows():
                    s = row['Squadra']
                    if row.get('NextGen_Attiva', False) and s in ng_pts_temp:
                        ng_pts_temp[s] += row.get('Totale_NextGen', 0.0)
                        ng_played_temp[s] += 1
                        
            df_g_ret = pd.DataFrame(list(f1_pts_temp.items()), columns=['Squadra', 'Punti F1']).sort_values(by='Punti F1', ascending=False)
            df_c_ret = pd.DataFrame(list(h2h_c_pts_temp.items()), columns=['Squadra', 'Punti H2H Classic']).sort_values(by='Punti H2H Classic', ascending=False)
            df_m_ret = pd.DataFrame(list(h2h_m_pts_temp.items()), columns=['Squadra', 'Punti H2H Mantra']).sort_values(by='Punti H2H Mantra', ascending=False)
            df_ng_ret = pd.DataFrame({"Squadra": list(ng_pts_temp.keys()), "Punteggio Cumulato": list(ng_pts_temp.values()), "Gettoni Giocati": list(ng_played_temp.values())}).sort_values(by='Punteggio Cumulato', ascending=False)
            return df_g_ret, df_c_ret, df_m_ret, df_ng_ret

        # Calcolo Totale fino all'ultima giornata per mostrare l'interfaccia
        df_gen, df_c_h2h, df_m_h2h, df_ng_cup = calcola_classifiche_fino_a(999)

        tab_g, tab_c, tab_m, tab_ng, tab_seed, tab_finals, tab_report = st.tabs(["🥇 Gen", "🛡️ Cla", "🎯 Man", "🏆 NG Cup", "📊 Seed", "🏟️ Finals", "📄 Report"])
        
        with tab_g:
            st.markdown("### 🥇 Classifica Generale (Sistema F1)")
            df_g_show = df_gen.reset_index(drop=True)
            df_g_show.index += 1
            st.dataframe(df_g_show, use_container_width=True)
            
        with tab_c:
            st.markdown("### 🛡️ Classifica Classic (Scontri Diretti)")
            df_c_show = df_c_h2h.reset_index(drop=True)
            df_c_show.index += 1
            st.dataframe(df_c_show, use_container_width=True)
            
        with tab_m:
            st.markdown("### 🎯 Classifica Mantra (Scontri Diretti)")
            df_m_show = df_m_h2h.reset_index(drop=True)
            df_m_show.index += 1
            st.dataframe(df_m_show, use_container_width=True)
            
        with tab_ng:
            st.markdown("### 🏆 Classifica NextGen Cup")
            
            df_ng_cup_f1 = df_ng_cup.copy()
            st.markdown("#### Classifica Ufficiale")
            df_ng_show = df_ng_cup_f1[df_ng_cup_f1['Gettoni Giocati'] > 0].reset_index(drop=True)
            if df_ng_show.empty:
                st.info("Nessuna squadra ha ancora utilizzato un gettone NextGen Cup.")
            else:
                df_ng_show.index += 1
                st.dataframe(df_ng_show, use_container_width=True)

            st.markdown("#### Fase 2: Gironi Eliminatori (Da Formare a Giornata 11)")
            if len(df_ng_show) >= 6:
                sq_seed = df_ng_show['Squadra'].tolist()
                c_ga, c_gb = st.columns(2)
                with c_ga:
                    st.success(f"**GIRONE A:** 1. {sq_seed[0]} | 2. {sq_seed[3]} | 3. {sq_seed[5]}")
                with c_gb:
                    st.info(f"**GIRONE B:** 1. {sq_seed[1]} | 2. {sq_seed[2]} | 3. {sq_seed[4]}")

        with tab_seed:
            st.markdown("### 📊 Griglia di Partenza Finals (Seeding Ufficiale)")
            
            seeds = {1: "TBD", 2: "TBD", 3: "TBD", 4: "TBD", 5: "TBD", 6: "TBD"}
            giornate_calcolate = df_storico['Giornata'].unique()
            if len([g for g in giornate_calcolate if "Final" not in g]) > 0:
                seed_1 = df_gen.iloc[0]['Squadra']
                pool = [s for s in df_gen['Squadra'] if s != seed_1]
                
                miglior_c = next((s for s in df_c_h2h['Squadra'] if s in pool), None)
                miglior_m = next((s for s in df_m_h2h['Squadra'] if s in pool), None)
                
                vinc_ng = None
                df_ng_filtrato = df_ng_cup[df_ng_cup['Gettoni Giocati'] > 0]
                if not df_ng_filtrato.empty: vinc_ng = df_ng_filtrato.iloc[0]['Squadra']
                
                seeds = {1: seed_1}
                if vinc_ng and vinc_ng in pool and (vinc_ng == miglior_c or vinc_ng == miglior_m):
                    seeds[2] = vinc_ng
                    pool.remove(vinc_ng)
                    curr_seed = 3
                    while curr_seed <= 6:
                        s = next(sq for sq in df_gen['Squadra'] if sq in pool)
                        seeds[curr_seed] = s
                        pool.remove(s)
                        curr_seed += 1
                else:
                    if miglior_c: seeds[2] = miglior_c; pool.remove(miglior_c)
                    if miglior_m and miglior_m in pool: seeds[3] = miglior_m; pool.remove(miglior_m)
                    if vinc_ng and vinc_ng in pool: seeds[4] = vinc_ng; pool.remove(vinc_ng)
                        
                    curr_seed = len(seeds) + 1
                    while curr_seed <= 6:
                        s = next(sq for sq in df_gen['Squadra'] if sq in pool)
                        seeds[curr_seed] = s
                        pool.remove(s)
                        curr_seed += 1

            col_seed1, col_seed2 = st.columns(2)
            with col_seed1:
                st.success(f"🥇 **Seed 1:** {seeds.get(1, 'TBD')} (Vincitore Generale)")
                st.info(f"🛡️ **Seed 2:** {seeds.get(2, 'TBD')} (Miglior Classic)")
                st.warning(f"🎯 **Seed 3:** {seeds.get(3, 'TBD')} (Miglior Mantra)")
            with col_seed2:
                st.error(f"🏆 **Seed 4:** {seeds.get(4, 'TBD')} (Vincitore NG Cup)")
                st.markdown(f"**Seed 5:** {seeds.get(5, 'TBD')} (Piazzamento Gen.)")
                st.markdown(f"**Seed 6:** {seeds.get(6, 'TBD')} (Piazzamento Gen.)")

        with tab_finals:
            st.markdown("### 🏟️ Tabellone Dual Finals (Playoff a Scalare)")
            st.markdown("---")
            c_f1, c_f2, c_f3, c_f4 = st.columns(4)
            with c_f1:
                st.markdown("#### 1️⃣ Preliminare")
                st.write(f"**Match A**\n\n🟢 {seeds.get(5, 'Seed 5')}\n\n🔴 {seeds.get(6, 'Seed 6')}")
            with c_f2:
                st.markdown("#### 2️⃣ Quarti di Finale")
                st.write(f"**Match B**\n\n🟢 {seeds.get(4, 'Seed 4')}\n\n🔴 Vincente Match A")
            with c_f3:
                st.markdown("#### 3️⃣ Semifinali")
                st.write(f"**Match C**\n\n🟢 {seeds.get(1, 'Seed 1')}\n\n🔴 Vincente Match B")
                st.write("---")
                st.write(f"**Match D**\n\n🟢 {seeds.get(2, 'Seed 2')}\n\n🔴 {seeds.get(3, 'Seed 3')}")
            with c_f4:
                st.markdown("#### 4️⃣ Finali")
                st.write(f"**FINALISSIMA (1°/2°)**\n\n🏆 Vincente Match C\n\n🏆 Vincente Match D")
        
        # --- TAB 7: GENERATORE REPORT DI GIORNATA ---
        with tab_report:
            st.markdown("### 📄 Generatore Bollettino di Giornata")
            st.write("Genera il riepilogo automatico con scontrini e classifiche. Scarica il file HTML, aprilo e premi **Stampa -> Salva come PDF**.")
            
            giornate_disponibili = sorted(df_storico['Giornata'].unique(), key=lambda x: int(re.search(r'\d+', x).group()) if re.search(r'\d+', x) else 0)
            if not giornate_disponibili:
                st.info("Nessuna giornata calcolata.")
            else:
                report_gio = st.selectbox("Seleziona la Giornata per il Report:", giornate_disponibili)
                
                if st.button("📝 Genera Report Ufficiale", type="primary"):
                    gg_num_report = int(re.search(r'\d+', report_gio).group()) if re.search(r'\d+', report_gio) else 0
                    df_g_report = df_storico[df_storico['Giornata'] == report_gio]
                    
                    # Costruzione F1 di giornata blindata
                    f1_giornata = {}
                    for s in df_g_report['Squadra'].unique():
                        if s not in f1_giornata: f1_giornata[s] = 0
                        
                    df_c_sort = df_g_report.sort_values(by='Totale_Classic', ascending=False).reset_index(drop=True)
                    for i, row in df_c_sort.iterrows():
                        if row['Squadra'] in f1_giornata:
                            f1_giornata[row['Squadra']] += [15, 12, 10, 8, 6, 4][i] if i < 6 else 0
                            
                    df_m_sort = df_g_report.sort_values(by='Totale_Mantra', ascending=False).reset_index(drop=True)
                    for i, row in df_m_sort.iterrows():
                        if row['Squadra'] in f1_giornata:
                            f1_giornata[row['Squadra']] += [6, 5, 4, 3, 2, 1][i] if i < 6 else 0
                            
                    df_g_report['Tot_Combo'] = df_g_report['Totale_Classic'] + df_g_report['Totale_Mantra']
                    max_combo = df_g_report['Tot_Combo'].max()
                    for t in df_g_report[df_g_report['Tot_Combo'] == max_combo]['Squadra']:
                        if t in f1_giornata: f1_giornata[t] += 1
                        
                    df_f1_gio = pd.DataFrame(list(f1_giornata.items()), columns=['Squadra', 'Punti di Giornata']).sort_values(by='Punti di Giornata', ascending=False).reset_index(drop=True)
                    df_f1_gio.index += 1
                    
                    df_gen_rep, df_c_rep, df_m_rep, df_ng_rep = calcola_classifiche_fino_a(gg_num_report)
                    df_gen_rep.index += 1
                    df_c_rep.index += 1
                    df_m_rep.index += 1
                    df_ng_rep.index += 1
                    
                    html_content = f"""
                    <html>
                    <head>
                        <meta charset="utf-8">
                        <style>
                            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; line-height: 1.6; padding: 20px; }}
                            h1 {{ color: #1f77b4; border-bottom: 2px solid #1f77b4; padding-bottom: 5px; }}
                            h2 {{ color: #2c3e50; margin-top: 30px; background-color: #f2f2f2; padding: 5px; }}
                            h3 {{ color: #1f77b4; }}
                            table {{ border-collapse: collapse; width: 100%; margin-bottom: 20px; }}
                            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; font-size: 14px; }}
                            th {{ background-color: #1f77b4; color: white; }}
                            .scontrino {{ background: #f8f9fa; border-left: 4px solid #28a745; padding: 15px; white-space: pre-wrap; font-family: monospace; font-size: 12px; margin-bottom: 20px; }}
                            .scontrino-ng {{ border-left: 4px solid #e74c3c; }}
                            .risultati-list {{ list-style-type: none; padding: 0; }}
                            .risultati-list li {{ padding: 5px 0; border-bottom: 1px dashed #ccc; }}
                        </style>
                    </head>
                    <body>
                        <h1>📄 Bollettino Ufficiale: {report_gio}</h1>
                        
                        <h2>1. Risultati Scontri Diretti</h2>
                        <h3>🛡️ Risultati Classic</h3>
                        <ul class="risultati-list">
                    """
                    
                    matches_c_rep = df_cal_c[df_cal_c['Giornata'] == report_gio]
                    for _, match in matches_c_rep.iterrows():
                        casa, trasf = match['Squadra_Casa'], match['Squadra_Trasferta']
                        d_casa = df_g_report[df_g_report['Squadra'] == casa]
                        d_trasf = df_g_report[df_g_report['Squadra'] == trasf]
                        
                        pts_casa = d_casa.iloc[0]['Totale_Classic'] if not d_casa.empty else 0
                        pts_trasf = d_trasf.iloc[0]['Totale_Classic'] if not d_trasf.empty else 0
                        gol_casa = get_goals(pts_casa) if not d_casa.empty else 0
                        gol_trasf = get_goals(pts_trasf) if not d_trasf.empty else 0
                        
                        html_content += f"<li><b>{casa}</b> {gol_casa} - {gol_trasf} <b>{trasf}</b> <i>({pts_casa} pt - {pts_trasf} pt)</i></li>"
                    
                    html_content += "</ul><h3>🎯 Risultati Mantra</h3><ul class='risultati-list'>"
                    
                    matches_m_rep = df_cal_m[df_cal_m['Giornata'] == report_gio]
                    for _, match in matches_m_rep.iterrows():
                        casa, trasf = match['Squadra_Casa'], match['Squadra_Trasferta']
                        d_casa = df_g_report[df_g_report['Squadra'] == casa]
                        d_trasf = df_g_report[df_g_report['Squadra'] == trasf]
                        
                        pts_casa = d_casa.iloc[0]['Totale_Mantra'] if not d_casa.empty else 0
                        pts_trasf = d_trasf.iloc[0]['Totale_Mantra'] if not d_trasf.empty else 0
                        gol_casa = get_goals(pts_casa) if not d_casa.empty else 0
                        gol_trasf = get_goals(pts_trasf) if not d_trasf.empty else 0
                        
                        html_content += f"<li><b>{casa}</b> {gol_casa} - {gol_trasf} <b>{trasf}</b> <i>({pts_casa} pt - {pts_trasf} pt)</i></li>"
                        
                    html_content += f"""
                        </ul>
                        <h2>2. Punti Assegnati in questa Giornata (Sistema F1)</h2>
                        {df_f1_gio.to_html(classes="table", index=True)}
                        
                        <h2>3. Classifiche Aggiornate</h2>
                        <h3>🥇 Classifica Generale</h3>
                        {df_gen_rep.to_html(classes="table", index=True)}
                        <h3>🛡️ Classifica Classic</h3>
                        {df_c_rep.to_html(classes="table", index=True)}
                        <h3>🎯 Classifica Mantra</h3>
                        {df_m_rep.to_html(classes="table", index=True)}
                    """
                    
                    df_ng_show_rep = df_ng_rep[df_ng_rep['Gettoni Giocati'] > 0]
                    if not df_ng_show_rep.empty:
                        html_content += f"""
                        <h3>🏆 Classifica NextGen Cup</h3>
                        {df_ng_show_rep.to_html(classes="table", index=True)}
                        """

                    html_content += "<h2>4. Resoconti Squadre e Punteggi Giocatori</h2>"
                    
                    for _, row in df_g_report.iterrows():
                        sq = row['Squadra']
                        html_content += f"<h3>🛡️ {sq}</h3>"
                        html_content += f"<h4>⚽ Scontrino Classic: {row['Totale_Classic']} pt</h4>"
                        html_content += f"<div class='scontrino'>{row['Scontrino_Classic']}</div>"
                        html_content += f"<h4>🎯 Scontrino Mantra: {row['Totale_Mantra']} pt</h4>"
                        html_content += f"<div class='scontrino'>{row['Scontrino_Mantra']}</div>"
                        
                        if row.get('NextGen_Attiva', False):
                            html_content += f"<h4>🏆 Gettone NextGen Cup Speso! (Punteggio Ricalcolato: {row.get('Totale_NextGen', 0):.2f} pt)</h4>"
                            html_content += f"<div class='scontrino scontrino-ng'>{row.get('Scontrino_NG_C', '')}</div>"
                            html_content += f"<div class='scontrino scontrino-ng'>{row.get('Scontrino_NG_M', '')}</div>"
                            
                    html_content += "</body></html>"
                    
                    st.download_button(
                        label="📥 Clicca qui per scaricare il Report HTML",
                        data=html_content,
                        file_name=f"Report_DNGL_{report_gio}.html",
                        mime="text/html",
                        type="primary"
                    )

# =========================================================
# DRAFT LOTTERY (POWER-UP E SORTEGGIO)
# =========================================================
elif menu == "🎰 Draft Lottery":
    st.subheader("🎰 Draft Lottery & Power-Up")
    
    if not os.path.exists(STORICO_FILE):
        st.warning("⚠️ L'archivio risultati è vuoto. Calcola almeno una giornata per visualizzare le quote.")
    else:
        df_storico = pd.read_csv(STORICO_FILE)
        f1_pts = {s: 0 for s in NOMI_SQUADRE}
        ng_pts = {s: 0.0 for s in NOMI_SQUADRE}
        ng_played = {s: 0 for s in NOMI_SQUADRE}
        
        giornate_calcolate = df_storico['Giornata'].unique()
        for gg in giornate_calcolate:
            if "Finale" in gg or "Preliminare" in gg or "Quarti" in gg or "Semifinale" in gg:
                continue
            df_g = df_storico[df_storico['Giornata'] == gg]
            df_c_sort = df_g.sort_values(by='Totale_Classic', ascending=False).reset_index(drop=True)
            for i, row in df_c_sort.iterrows():
                if row['Squadra'] in f1_pts: f1_pts[row['Squadra']] += [15, 12, 10, 8, 6, 4][i] if i < 6 else 0
            df_m_sort = df_g.sort_values(by='Totale_Mantra', ascending=False).reset_index(drop=True)
            for i, row in df_m_sort.iterrows():
                if row['Squadra'] in f1_pts: f1_pts[row['Squadra']] += [6, 5, 4, 3, 2, 1][i] if i < 6 else 0
            df_g['Tot_Combo'] = df_g['Totale_Classic'] + df_g['Totale_Mantra']
            max_combo = df_g['Tot_Combo'].max()
            for t in df_g[df_g['Tot_Combo'] == max_combo]['Squadra']:
                if t in f1_pts: f1_pts[t] += 1
            for _, row in df_g.iterrows():
                s = row['Squadra']
                if row.get('NextGen_Attiva', False) and s in ng_pts:
                    ng_pts[s] += row.get('Totale_NextGen', 0.0)
                    ng_played[s] += 1
                    
        df_gen = pd.DataFrame(list(f1_pts.items()), columns=['Squadra', 'Punti F1']).sort_values(by='Punti F1', ascending=False).reset_index(drop=True)
        df_ng_cup = pd.DataFrame({"Squadra": list(ng_pts.keys()), "Punteggio Cumulato": list(ng_pts.values()), "Gettoni Giocati": list(ng_played.values())}).sort_values(by='Punteggio Cumulato', ascending=False)
        
        vinc_ng = None
        df_ng_filtrato = df_ng_cup[df_ng_cup['Gettoni Giocati'] > 0]
        if not df_ng_filtrato.empty:
            vinc_ng = df_ng_filtrato.iloc[0]['Squadra']

        quote_base_perc = [3, 7, 11, 18, 26, 35]
        quote_dict = {}
        for i, row in df_gen.iterrows():
            quota = quote_base_perc[i] if i < 6 else 0
            quote_dict[row['Squadra']] = {"Quota_Base": quota, "Quota_Finale": float(quota), "NG_Winner": False}
            
        if vinc_ng and vinc_ng in quote_dict:
            q_vinc = quote_dict[vinc_ng]["Quota_Base"]
            quote_dict[vinc_ng]["Quota_Finale"] = float(q_vinc * 2)
            quote_dict[vinc_ng]["NG_Winner"] = True
            
            for s in quote_dict:
                if s != vinc_ng:
                    old_q = quote_dict[s]["Quota_Base"]
                    if q_vinc < 100:
                        new_q = old_q - (q_vinc * (old_q / (100 - q_vinc)))
                    else:
                        new_q = 0
                    quote_dict[s]["Quota_Finale"] = new_q

        dati_tabella = []
        for s, info in quote_dict.items():
            dati_tabella.append({
                "Squadra": s + (" 🏆" if info["NG_Winner"] else ""),
                "Quota Base": f"{info['Quota_Base']}%",
                "Effetto NextGen": "Raddoppia" if info["NG_Winner"] else f"-{(info['Quota_Base'] - info['Quota_Finale']):.2f}%" if vinc_ng else "-",
                "Quota Finale": f"{info['Quota_Finale']:.2f}%"
            })
            
        df_quote = pd.DataFrame(dati_tabella).sort_values(by="Quota Finale", ascending=False, key=lambda col: col.str.rstrip('%').astype(float)).reset_index(drop=True)
        st.dataframe(df_quote, use_container_width=True)

        st.markdown("---")
        col_btn, col_res = st.columns([1, 2])
        with col_btn:
            if st.button("🎲 Esegui Sorteggio Simulato", type="primary"):
                squadre_sort = list(quote_dict.keys())
                pesi_sort = [quote_dict[s]["Quota_Finale"] for s in squadre_sort]
                vincitore_sorteggio = random.choices(squadre_sort, weights=pesi_sort, k=1)[0]
                with col_res:
                    st.success(f"🎉 **PICK #1 ASSEGNATA A:** {vincitore_sorteggio}!")

        st.markdown("---")
        st.markdown("### 🎁 I 6 Power-Up a disposizione")
        
        c_pow1, c_pow2 = st.columns(2)
        with c_pow1:
            st.markdown("💰 **Il Tesoretto**\n> Aggiunge +50 Crediti immediati al budget disponibile per l'Asta di Riparazione.")
            st.markdown("🥇 **Lo Svincolo d'Oro**\n> Consente di recuperare il 100% del Valore Delta Assoluto su un singolo giocatore tagliato in Serie A.")
            st.markdown("💸 **Il Cashback (30%)**\n> Dopo un'asta vinta, garantisce il rimborso del 30% dei crediti spesi.")
        with c_pow2:
            st.markdown("©️ **Il 2x2x2 (Doppio Capitano)**\n> Per un massimo di due volte in stagione, permette di schierare due Capitani nella stessa giornata.")
            st.markdown("🚑 **L'Assicurazione Medica**\n> Sostituzione gratuita di uno svincolato al posto di un proprio infortunato grave.")
            st.markdown("🧠 **L'Intuito del Mister**\n> Permette un cambio retroattivo il lunedì mattina scambiando un titolare con un panchinaro.")