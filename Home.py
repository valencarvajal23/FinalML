import streamlit as st

st.set_page_config(
    page_title="Piedra, Papel o Tijera",
    page_icon="🎮",
    layout="centered"
)

# Estilos CSS del juego con letra más grande
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;  /* título mucho más grande */
        color: #FB5D92;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    .sub-header {
        font-size: 2rem;  /* subtítulo más grande */
        color: #6886BD;
        text-align: center;
        margin-bottom: 2rem;
    }
    .content-text {
        font-size: 1.5rem;  /* contenido más grande */
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)

# Título y subtítulo usando HTML con clases CSS
st.markdown('<div class="main-header">Piedra✊, Papel✋ o Tijera✌️</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Proyecto Final de Machine Learning</div>', unsafe_allow_html=True)

# Contenido normal con clase para letra más grande
st.markdown("""
<div class="content-text">
Bienvenido al juego Piedra, Papel o Tijera🎮.  

Este sistema usa visión por computadora para reconocer tus gestos de mano en tiempo real.  
1. **Juego interactivo** donde compites contra la IA usando tu cámara.  
</div>
""", unsafe_allow_html=True)
