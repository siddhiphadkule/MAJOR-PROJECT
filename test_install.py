import sys

print("Python location:", sys.executable)
print("\nTrying to import streamlit...")

try:
    import streamlit as st
    print("✅ Streamlit is installed!")
    print(f"Version: {st.__version__}")
except ImportError:
    print("❌ Streamlit is NOT installed")
    print("\nRun: pip install streamlit")