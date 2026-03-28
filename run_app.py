import streamlit.web.cli as stcli
import os, sys
import streamlit

# Streamlit metadata issue workaround
# Sometimes version lookup fails in frozen apps
if not hasattr(streamlit, '__version__'):
    streamlit.__version__ = "1.55.0" # Current installed version

def resolve_path(path):
    base_path = getattr(sys, '_MEIPASS', os.getcwd())
    return os.path.join(base_path, path)

if __name__ == "__main__":
    # Ensure streamlit points to the right internal path
    sys.argv = [
        "streamlit",
        "run",
        resolve_path("app.py"),
        "--global.developmentMode=false",
    ]
    sys.exit(stcli.main())
