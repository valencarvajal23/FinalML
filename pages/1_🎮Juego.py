import streamlit as st
import cv2
import mediapipe as mp
import random
import numpy as np
import time
from PIL import Image

# Configuración de la página
st.set_page_config(
    page_title="PPT con Cámara",
    page_icon="🎮",
    layout="wide"
)

# Estilos CSS personalizados
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    .sub-header {
        font-size: 1.5rem;
        color: #4ECDC4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 0.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .result-card {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin: 1rem 0;
        font-size: 1.5rem;
        font-weight: bold;
        box-shadow: 0 6px 20px rgba(0,0,0,0.2);
    }
    .gesture-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        margin: 0.5rem;
        border: 3px solid #4ECDC4;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .camera-container {
        border: 5px solid #FFD93D;
        border-radius: 20px;
        padding: 10px;
        background: #1a1a2e;
        margin: 1rem 0;
    }
    .stButton>button {
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
        color: white;
        border: none;
        padding: 0.8rem 2rem;
        border-radius: 25px;
        font-size: 1.2rem;
        font-weight: bold;
        margin: 0.5rem;
        box-shadow: 0 4px 15px rgba(255,107,107,0.4);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 20px rgba(255,107,107,0.6);
    }
</style>
""", unsafe_allow_html=True)

# Título principal
st.markdown('<div class="main-header">🎮 Piedra, Papel o Tijera con Cámara</div>', unsafe_allow_html=True)

# Inicializar Mediapipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.5)

# Función para detectar gesto mejorada
def detectar_gesto(landmarks):
    dedos = []

    # Pulgar (comparación en eje X)
    if landmarks[4].x < landmarks[3].x:
        dedos.append(1)  # Pulgar abierto
    else:
        dedos.append(0)  # Pulgar cerrado

    # Otros dedos (comparación en eje Y)
    for tip, pip in [(8,6), (12,10), (16,14), (20,18)]:
        if landmarks[tip].y < landmarks[pip].y:
            dedos.append(1)  # Dedo abierto
        else:
            dedos.append(0)  # Dedo cerrado

    # Determinar gesto
    total_dedos_abiertos = sum(dedos)
    
    if total_dedos_abiertos == 0:
        return "✊ Piedra"
    elif total_dedos_abiertos == 5:
        return "✋ Papel"
    elif total_dedos_abiertos == 2 and dedos[1] == 1 and dedos[2] == 1:
        return "✌️ Tijera"
    else:
        return "❓ Gesto no reconocido"

# Función para determinar ganador
def determinar_ganador(usuario, maquina):
    if usuario == maquina:
        return "empate", "⚖️"
    elif (usuario == "✊ Piedra" and maquina == "✌️ Tijera") or \
         (usuario == "✋ Papel" and maquina == "✊ Piedra") or \
         (usuario == "✌️ Tijera" and maquina == "✋ Papel"):
        return "usuario", "🎉"
    else:
        return "maquina", "🤖"

# Inicializar estado de la sesión
if 'puntaje_usuario' not in st.session_state:
    st.session_state.puntaje_usuario = 0
if 'puntaje_maquina' not in st.session_state:
    st.session_state.puntaje_maquina = 0
if 'ronda_actual' not in st.session_state:
    st.session_state.ronda_actual = 1
if 'estado_juego' not in st.session_state:
    st.session_state.estado_juego = "esperando"  # esperando, detectando, resultado
if 'jugada_usuario' not in st.session_state:
    st.session_state.jugada_usuario = None
if 'jugada_maquina' not in st.session_state:
    st.session_state.jugada_maquina = None
if 'resultado' not in st.session_state:
    st.session_state.resultado = None

# Sidebar con información
with st.sidebar:
    st.markdown("### 📊 Puntuación Actual")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="score-card">
            <h3>👤 Tú</h3>
            <h1>{st.session_state.puntaje_usuario}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="score-card">
            <h3>🤖 IA</h3>
            <h1>{st.session_state.puntaje_maquina}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown(f"### 🔢 Ronda: {st.session_state.ronda_actual}")
    

# Contenedor principal
col1, col2 = st.columns([2, 1])

with col1:
    # Área de la cámara
    st.markdown("### 📷 Cámara en Tiempo Real")
    
    if st.button("🎬 Iniciar Detección", key="iniciar"):
        st.session_state.estado_juego = "detectando"
        st.session_state.jugada_usuario = None
        st.session_state.jugada_maquina = None
        st.session_state.resultado = None

    if st.session_state.estado_juego == "detectando":
        # Inicializar cámara
        cap = cv2.VideoCapture(0)
        frame_placeholder = st.empty()
        countdown_placeholder = st.empty()
        
        # Countdown de 3 segundos
        for i in range(3, 0, -1):
            countdown_placeholder.markdown(f"""
            <div style='text-align: center; padding: 2rem;'>
                <h1 style='font-size: 4rem; color: #FF6B6B;'>⏳ {i}</h1>
                <p style='font-size: 1.5rem;'>Preparando detección...</p>
            </div>
            """, unsafe_allow_html=True)
            time.sleep(1)
        
        countdown_placeholder.empty()
        
        # Detectar durante 3 segundos
        start_time = time.time()
        gestos_detectados = []
        
        while time.time() - start_time < 3:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            resultados = hands.process(rgb)
            
            # Dibujar landmarks si se detecta mano
            if resultados.multi_hand_landmarks:
                for hand_landmarks in resultados.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                                            mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                                            mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2))
                    
                    gesto = detectar_gesto(hand_landmarks.landmark)
                    gestos_detectados.append(gesto)
                    
                    # Mostrar gesto detectado
                    cv2.putText(frame, f"Gesto: {gesto}", (50, 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Mostrar tiempo restante
            tiempo_restante = 7 - (time.time() - start_time)
            cv2.putText(frame, f"Tiempo: {tiempo_restante:.1f}s", (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            
            # ✅ CORRECCIÓN: Cambiar use_column_width por use_container_width
            frame_placeholder.image(frame, channels="BGR", use_container_width=True)
        
        cap.release()
        
        # Determinar gesto más común
        if gestos_detectados:
            gesto_final = max(set(gestos_detectados), key=gestos_detectados.count)
            if "❓" not in gesto_final:
                st.session_state.jugada_usuario = gesto_final
                st.session_state.estado_juego = "ia_jugando"
            else:
                st.session_state.estado_juego = "esperando"
                st.error("❌ No se pudo detectar un gesto válido. Intenta nuevamente.")
        else:
            st.session_state.estado_juego = "esperando"
            st.error("❌ No se detectó ninguna mano. Intenta nuevamente.")

with col2:
    # Área de resultados
    st.markdown("### 🎯 Resultados")
    
    if st.session_state.estado_juego == "ia_jugando":
        # IA hace su jugada con animación
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h3 style='color: #4ECDC4;'>🤖 IA pensando...</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Simular pensamiento de la IA
        thinking_placeholder = st.empty()
        opciones = ["✊ Piedra", "✋ Papel", "✌️ Tijera"]
        
        for i in range(5):
            thinking_placeholder.markdown(f"""
            <div style='text-align: center; padding: 1rem;'>
                <h1 style='font-size: 3rem;'>{random.choice(['✊', '✋', '✌️'])}</h1>
                <p>IA eligiendo...</p>
            </div>
            """, unsafe_allow_html=True)
            time.sleep(0.3)
        
        # IA elige definitivamente
        st.session_state.jugada_maquina = random.choice(opciones)
        st.session_state.estado_juego = "mostrando_resultado"
        st.rerun()
    
    if st.session_state.estado_juego == "mostrando_resultado":
        # Mostrar jugadas
        col_j1, col_j2 = st.columns(2)
        
        with col_j1:
            st.markdown(f"""
            <div class="gesture-card">
                <h3>👤 Tu Jugada</h3>
                <h1 style='font-size: 4rem;'>{st.session_state.jugada_usuario.split()[0]}</h1>
                <p style='font-size: 1.2rem;'>{st.session_state.jugada_usuario}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col_j2:
            st.markdown(f"""
            <div class="gesture-card">
                <h3>🤖 IA Jugada</h3>
                <h1 style='font-size: 4rem;'>{st.session_state.jugada_maquina.split()[0]}</h1>
                <p style='font-size: 1.2rem;'>{st.session_state.jugada_maquina}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Determinar resultado
        ganador, emoji = determinar_ganador(st.session_state.jugada_usuario, st.session_state.jugada_maquina)
        
        # Mostrar resultado con estilo
        if ganador == "empate":
            color = "#FFD93D"
            mensaje = "⚖️ ¡Empate!"
        elif ganador == "usuario":
            color = "#4ECDC4"
            mensaje = "🎉 ¡Ganaste!"
            st.session_state.puntaje_usuario += 1
        else:
            color = "#FF6B6B"
            mensaje = "🤖 ¡La IA gana!"
            st.session_state.puntaje_maquina += 1
        
        st.markdown(f"""
        <div class="result-card" style="background: linear-gradient(135deg, {color} 0%, #{''.join([f'{max(0, min(255, int(c*0.7))):02x}' for c in tuple(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))])} 100%);">
            <h1>{emoji}</h1>
            <h2>{mensaje}</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.session_state.ronda_actual += 1
        st.session_state.estado_juego = "esperando"
        
        # Botón para siguiente ronda
        if st.button("🔄 Jugar Otra Ronda", key="siguiente"):
            st.session_state.jugada_usuario = None
            st.session_state.jugada_maquina = None
            st.session_state.resultado = None
            st.rerun()

# Mensaje inicial
if st.session_state.estado_juego == "esperando" and not st.session_state.jugada_usuario:
    st.markdown("""
    <div style='text-align: center; padding: 3rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 20px; color: white; margin: 2rem 0;'>
        <h1>🎮 ¡Listo para Jugar!</h1>
        <p style='font-size: 1.2rem;'>Presiona "Iniciar Detección" para comenzar una nueva ronda</p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("🎮 **Juego de Piedra, Papel o Tijera con Cámara** | Creado con Streamlit y MediaPipe")