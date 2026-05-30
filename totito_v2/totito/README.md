# TOTITO — Tres en Raya con Aprendizaje Supervisado

Universidad Mariano Gálvez · Facultad de Ingeniería en Sistemas  
Programación III · Primer Semestre 2026 · Sede Naranjo

---

## Integrantes

| # | Nombre | Carnet | Sección | Participación |
|---|--------|--------|---------|---------------|
| 1 | Integrante 1 | 0000-00-000 | A | 25% |
| 2 | Integrante 2 | 0000-00-001 | A | 25% |
| 3 | Integrante 3 | 0000-00-002 | A | 25% |
| 4 | Integrante 4 | 0000-00-003 | A | 25% |

> ⚠️ Actualiza los nombres, carnets y porcentajes antes de entregar.

---

## Requisitos

- Python 3.8 o superior
- Graphviz instalado en el sistema (para visualizaciones)

### Instalar Graphviz en el sistema

**Windows:** Descargar desde https://graphviz.org/download/ y agregar al PATH  
**Linux:** `sudo apt install graphviz`  
**macOS:** `brew install graphviz`

### Instalar dependencias Python

```bash
pip install -r requirements.txt
```

---

## Estructura del Proyecto

```
totito/
├── main.py                  ← Punto de entrada
├── requirements.txt
├── structures/
│   ├── nodes.py             ← Nodos base de todas las estructuras
│   ├── linear.py            ← LinkedList, Stack, Queue propias
│   ├── game_tree.py         ← Árbol n-ario de movimientos con pesos
│   └── btree.py             ← Árbol B para historial (grado configurable)
├── game/
│   └── engine.py            ← Motor del juego, aprendizaje, entrenador automático
├── ui/
│   └── app.py               ← Interfaz gráfica Tkinter
└── utils/
    └── visualizer.py        ← Generación de visualizaciones con Graphviz
```

---

## Cómo Ejecutar

```bash
cd totito
python main.py
```

---

## Características

- **Juego Humano vs IA** con aprendizaje por pesos
- **Entrenamiento Manual**: juega contra la IA y ajusta sus pesos partida a partida
- **Entrenamiento Automático**: simula N partidas con reporte detallado
- **Historial** almacenado en Árbol B con grado configurable
- **Visualizaciones** con Graphviz del árbol de juego y del Árbol B
- **Estructuras de datos propias** (sin listas/arreglos nativos de Python)
- Interfaz gráfica oscura y moderna con **Tkinter**
