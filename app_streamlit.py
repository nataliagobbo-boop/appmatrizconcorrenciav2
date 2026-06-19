import streamlit as st
import pandas as pd
import json
from datetime import datetime

# Configuração da página
st.set_page_config(
    page_title="Matriz de Concorrência - Benefícios Corporativos",
    page_icon="🎯",
    layout="wide"
)

# Carregar dados
@st.cache_data
def load_data():
    with open('players_database.json', 'r', encoding='utf-8') as f:
        players = json.load(f)
    with open('scoring_weights.json', 'r', encoding='utf-8') as f:
        weights = json.load(f)
    with open('simulador_questions.json', 'r', encoding='utf-8') as f:
        questions = json.load(f)
    return players, weights, questions

players_db, weights_config, simulador_questions = load_data()

# Título
st.title("🎯 Matriz de Concorrência - Benefícios Corporativos")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Matriz Completa", "🔍 Comparador", "🎮 Simulador", "ℹ️ Sobre"])

# TAB 1: Matriz Completa
with tab1:
    st.header("Matriz Completa de Players")
    
    # Criar DataFrame
    data = []
    for player_id, player_data in players_db.items():
        row = {
            'Player': player_data['nome'],
            'Score': player_data['score_total'],
            'Segmento': player_data['segmento'],
            'Presença BR': player_data['presenca_brasil']
        }
        data.append(row)
    
    df = pd.DataFrame(data)
    df = df.sort_values('Score', ascending=False)
    
    # Filtros
    col1, col2 = st.columns(2)
    with col1:
        segmentos = ['Todos'] + sorted(df['Segmento'].unique().tolist())
        filtro_segmento = st.selectbox("Filtrar por Segmento", segmentos)
    
    with col2:
        filtro_presenca = st.selectbox("Presença no Brasil", ['Todos', 'Nacional', 'Regional'])
    
    # Aplicar filtros
    df_filtrado = df.copy()
    if filtro_segmento != 'Todos':
        df_filtrado = df_filtrado[df_filtrado['Segmento'] == filtro_segmento]
    if filtro_presenca != 'Todos':
        df_filtrado = df_filtrado[df_filtrado['Presença BR'] == filtro_presenca]
    
    # Mostrar tabela
    st.dataframe(df_filtrado, use_container_width=True, height=400)
    
    # Gráfico
    st.subheader("📈 Top 10 Players por Score")
    top10 = df_filtrado.nlargest(10, 'Score')
    st.bar_chart(top10.set_index('Player')['Score'])

# TAB 2: Comparador
with tab2:
    st.header("Comparador de Players")
    
    players_list = [p['nome'] for p in players_db.values()]
    
    col1, col2 = st.columns(2)
    with col1:
        player1 = st.selectbox("Selecione Player 1", players_list, key='p1')
    with col2:
        player2 = st.selectbox("Selecione Player 2", players_list, key='p2')
    
    if player1 and player2:
        # Encontrar dados
        p1_data = next(p for p in players_db.values() if p['nome'] == player1)
        p2_data = next(p for p in players_db.values() if p['nome'] == player2)
        
        # Comparação
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(player1, f"{p1_data['score_total']:.1f}")
        with col2:
            st.metric("Diferença", f"{abs(p1_data['score_total'] - p2_data['score_total']):.1f}")
        with col3:
            st.metric(player2, f"{p2_data['score_total']:.1f}")
        
        # Detalhes
        st.subheader("Detalhes Comparativos")
        comp_data = {
            'Aspecto': ['Segmento', 'Presença BR', 'Score Total'],
            player1: [p1_data['segmento'], p1_data['presenca_brasil'], f"{p1_data['score_total']:.1f}"],
            player2: [p2_data['segmento'], p2_data['presenca_brasil'], f"{p2_data['score_total']:.1f}"]
        }
        st.table(pd.DataFrame(comp_data))

# TAB 3: Simulador
with tab3:
    st.header("🎮 Simulador de Novo Player")
    
    st.write("Responda as perguntas abaixo para calcular o score de um novo player:")
    
    respostas = {}
    
    for categoria, perguntas in simulador_questions.items():
        st.subheader(f"📋 {categoria}")
        for pergunta in perguntas:
            if pergunta['tipo'] == 'select':
                respostas[pergunta['id']] = st.selectbox(
                    pergunta['pergunta'],
                    pergunta['opcoes'],
                    key=pergunta['id']
                )
            elif pergunta['tipo'] == 'multiselect':
                respostas[pergunta['id']] = st.multiselect(
                    pergunta['pergunta'],
                    pergunta['opcoes'],
                    key=pergunta['id']
                )
            elif pergunta['tipo'] == 'number':
                respostas[pergunta['id']] = st.number_input(
                    pergunta['pergunta'],
                    min_value=0,
                    max_value=100,
                    value=50,
                    key=pergunta['id']
                )
    
    if st.button("Calcular Score", type="primary"):
        # Cálculo simplificado
        score = sum([
            len(respostas.get('canais', [])) * 10,
            len(respostas.get('beneficios', [])) * 5,
            respostas.get('empresas', 0) / 10,
            50 if respostas.get('presenca') == 'Nacional' else 25
        ])
        
        st.success(f"✅ Score Estimado: **{score:.1f}**")
        
        # Comparação com mercado
        scores_mercado = [p['score_total'] for p in players_db.values()]
        media = sum(scores_mercado) / len(scores_mercado)
        
        if score > media:
            st.info(f"🎯 Acima da média do mercado ({media:.1f})")
        else:
            st.warning(f"⚠️ Abaixo da média do mercado ({media:.1f})")

# TAB 4: Sobre
with tab4:
    st.header("ℹ️ Sobre a Matriz")
    
    st.markdown("""
    ### 🎯 Objetivo
    Esta ferramenta analisa o mercado de benefícios corporativos no Brasil, 
    comparando diferentes players através de um sistema de scoring.
    
    ### 📊 Metodologia
    O score é calculado com base em:
    - **Presença de Mercado**: Alcance geográfico e base de clientes
    - **Portfólio**: Variedade de benefícios oferecidos
    - **Canais**: Diversidade de canais de distribuição
    - **Inovação**: Tecnologia e diferenciação
    
    ### 🔢 Dados
    - **Total de Players Analisados**: {total}
    - **Última Atualização**: {data}
    - **Score Médio**: {media:.1f}
    
    ### 👨‍💼 Desenvolvido por
    Time de Análise de Mercado
    """.format(
        total=len(players_db),
        data=datetime.now().strftime("%d/%m/%Y"),
        media=sum(p['score_total'] for p in players_db.values()) / len(players_db)
    ))

# Footer
st.divider()
st.caption("© 2024 Matriz de Concorrência - Benefícios Corporativos")
