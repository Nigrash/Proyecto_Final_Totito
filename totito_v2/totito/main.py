#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════╗
║          TOTITO — Tres en Raya con Aprendizaje IA        ║
║  Universidad Mariano Gálvez · Programación III · 2026    ║
╚══════════════════════════════════════════════════════════╝

Punto de entrada principal.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import main

if __name__ == "__main__":
    main()
