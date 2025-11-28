import numpy as np
import plotly.graph_objects as go
from plotly.offline import plot

# --- VARIÁVEL DE CONFIGURAÇÃO (EDITÁVEL) ---
# True: Eixo do Gyros é fixo no espaço (Vertical/Inercial)
# False: Eixo do Gyros é radial (Gira com a Terra/Referencial Local)
EIXO_FIXO_INERCIAL = True 
# ---------------------------------------------

# --- Parâmetros da Simulação ---
R = 5.0    # Raio do "equador" da Terra
W = 0.05   # Velocidade Angular (radianos por frame)
G_length = 2.0 # Comprimento visual dos vetores

# Vetor do Eixo do Giroscópio (G) - Placeholder/Inicial
G_dx_initial = 0.0 * G_length
G_dy_initial = 1.0 * G_length 

# 0. Círculo da Terra (Base Estática)
theta_circle = np.linspace(0, 2 * np.pi, 100)
x_circle = R * np.cos(theta_circle)
y_circle = R * np.sin(theta_circle)

# --- Geração dos Frames de Dados e Anotações de Seta ---
num_frames = 150
frames = []
for k in range(num_frames):
    theta = W * k
    
    # Posição P (Referencial Local)
    x_P = R * np.cos(theta)
    y_P = R * np.sin(theta)
    
    # Vetor Velocidade (V) - Tangente (gira com P)
    V_magnitude = W * R
    # Multipliquei por 4 para que o tamanho do vetor fique visível
    V_MAGNITUDE_FACTOR = 4.0
    V_dx = -np.sin(theta) * V_MAGNITUDE_FACTOR * V_magnitude 
    V_dy = np.cos(theta) * V_MAGNITUDE_FACTOR * V_magnitude
    
    # --- LÓGICA CONDICIONAL PARA O EIXO DO GYROS (G) ---
    if EIXO_FIXO_INERCIAL:
        # Modo 1: Fixo no espaço inercial (Vertical)
        G_dx = G_dx_initial
        G_dy = G_dy_initial
        GYRO_LEGEND_TEXT = "🟢 Eixo Gyros (Fixo no espaço absoluto)"
    else:
        # Modo 2: Radialmente para fora, gira com a Terra (Local)
        G_dx = np.cos(theta) * G_length
        G_dy = np.sin(theta) * G_length
        GYRO_LEGEND_TEXT = "🟢 Eixo Gyros (Gira juntamente com a terra)"

    # Define as coordenadas do ponto final do Vetor V e G para as setas
    x_V_end = x_P + V_dx
    y_V_end = y_P + V_dy
    x_G_end = x_P + G_dx
    y_G_end = y_P + G_dy
    
    # Criação das anotações de seta (aparecem apenas no plot principal)
    frame_annotations = [
        # Seta do Vetor V (Azul) - ROTATIVA
        dict(
            ax=x_V_end, ay=y_V_end,  # Ponto final do vetor (ponta da seta)
            x=x_V_end - V_dx * 0.1, y=y_V_end - V_dy * 0.1, # Ponto inicial da seta
            xref='x', yref='y', showarrow=True, arrowhead=5, arrowsize=1, arrowwidth=2, arrowcolor='blue',
            standoff=0, text='', axref='x', ayref='y',
        ),
        
        # Anotação da Legenda do Eixo Gyros (ITEM DINÂMICO DA LEGENDA)
        dict(x=R + 1, y=R + 1.1, text=GYRO_LEGEND_TEXT, showarrow=False, bgcolor='rgba(255, 255, 255, 0.7)'),
    ]

    # Criação do frame de dados
    frame_data = [
        # 0. CÍRCULO DA TERRA
        go.Scatter(x=x_circle, y=y_circle, mode='lines', line=dict(color='black', width=1.5), name='Superfície da Terra', showlegend=False),
        # 1. Ponto P (Referencial Local)
        go.Scatter(x=[x_P], y=[y_P], mode='markers', marker=dict(color='red', size=10), name='Ponto P (Local)', showlegend=False),
        # 2. Vetor V (Velocidade Linear)
        go.Scatter(x=[x_P, x_P + V_dx], y=[y_P, y_P + V_dy], mode='lines', line=dict(color='blue', width=3), name='Vetor V', showlegend=False),
        # 3. Eixo do Gyros (G) - CORREÇÃO AQUI: Garante que não haja marcadores de texto
        go.Scatter(
            x=[x_P, x_P + G_dx], y=[y_P, y_P + G_dy], 
            mode='lines', # Apenas linha, sem marcadores de texto ou símbolo
            line=dict(color='green', width=3), 
            name='Eixo do Gyros', 
            showlegend=False,
            # marker=dict(symbol='none') # Também pode ser usado para forçar a ausência de marcador
        ),
    ]
    
    frames.append(go.Frame(data=frame_data, name=f'frame{k}', layout=go.Layout(annotations=frame_annotations)))

# --- Configuração Inicial e Layout ---

# As anotações de legenda ORIGINAIS, *exceto* o Eixo Gyros (que é dinâmico)
LEGEND_ANNOTATIONS_STATIC = [
    # Canto superior direito (Ponto P e Vetor V)
    dict(x=R + 1, y=R + 2.5, text="🔴 Ponto P (Local)\n", showarrow=False, bgcolor='rgba(255, 255, 255, 0.7)'),
    dict(x=R + 1, y=R + 1.8, text="🔵 Vetor V (Tangente)\n", showarrow=False, bgcolor='rgba(255, 255, 255, 0.7)'),
    # Canto inferior esquerdo (Descrições)
    dict(x=-(R + 6), y=R + 2.0, text="O vetor azul representa o referencial local que gira com a terra\n", showarrow=False, bgcolor='rgba(0, 0, 255, 0.4)', font=dict(weight='bold')), 
    dict(x=-(R + 6), y=R + 1.3, text="O ponto P representa a base do giroscópio que gira com a terra\n", showarrow=False, bgcolor='rgba(255, 0, 0, 0.4)', font=dict(weight='bold')), 
    dict(x=-(R + 6), y=R + 0.6, text="O eixo do rotor gira em relação ao referencial local" if EIXO_FIXO_INERCIAL else "O eixo do rotor é fixo no referencial local", showarrow=False, bgcolor='rgba(0, 255, 0, 0.4)', font=dict(weight='bold')) 
]

MODE_TITLE = f"Simulação do Giroscópio (MODO: {'EIXO FIXO NO ESPAÇO INERCIAL' if EIXO_FIXO_INERCIAL else 'PRECESSÃO APARENTE CORRIGIDA'})"

fig = go.Figure(
    data=frames[0].data,
    layout=go.Layout(
        # Combina as anotações dinâmicas do frame 0 (setas + Eixo Gyros) com as estáticas da legenda
        annotations=frames[0].layout.annotations + tuple(LEGEND_ANNOTATIONS_STATIC),
        
        # Ajusta os limites para acomodar as legendas
        xaxis=dict(range=[-(R + 6.5), R + 3], scaleanchor="y", scaleratio=1, title='Eixo X'),
        yaxis=dict(range=[-(R + 3), R + 3], title='Eixo Y'),


        # APLICAÇÃO DO NEGRITO NO TÍTULO AQUI
        title=dict(
            text=MODE_TITLE,
            font=dict(weight='bold', size=18) # Aplica negrito e um tamanho maior para destaque
        ),
        
        # Configurações do botão de Play
        updatemenus=[
            dict(
                type="buttons",
                buttons=[dict(label="▶️ Play", method="animate", args=[None, {"frame": {"duration": 50, "redraw": True}, "fromcurrent": True}] )]
            )
        ]
    ),
    frames=frames
)

# Exibir a figura (abre no navegador)
plot(fig, auto_open=True)