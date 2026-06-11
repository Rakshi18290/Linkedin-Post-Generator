import sys
import os

print("=== VERIFYING LINKEDIN POST GENERATOR BACKEND ===")

# Test imports
try:
    import numpy as np
    print("[OK] NumPy imported successfully!")
except ImportError as e:
    print(f"[FAIL] Failed to import NumPy: {e}")
    sys.exit(1)

try:
    import pypdf
    print("[OK] PyPDF imported successfully!")
except ImportError as e:
    print(f"[FAIL] Failed to import PyPDF: {e}")
    sys.exit(1)

try:
    import google.generativeai as genai
    print("[OK] google-generativeai imported successfully!")
except ImportError as e:
    print(f"[FAIL] Failed to import google-generativeai: {e}")
    sys.exit(1)

try:
    import streamlit as st
    print("[OK] Streamlit imported successfully!")
except ImportError as e:
    print(f"[FAIL] Failed to import Streamlit: {e}")
    sys.exit(1)

# Test engine initializations
try:
    import llm_engine
    import rag_engine
    print("[OK] Local engines loaded successfully!")
    
    rag = rag_engine.RAGEngine()
    print(f"[OK] RAGEngine initialized. Loaded {len(rag.default_templates)} default viral templates.")
except Exception as e:
    print(f"[FAIL] Engine initialization failed: {e}")
    sys.exit(1)

print("\nALL LOCAL IMPORTS AND HELPER ENGINES ARE INTEGRATED AND READY!")
sys.exit(0)
