import nest_asyncio
import uvicorn
from pyngrok import ngrok
import threading
import time
import os
import sys

### start main
# ---
cur_d = os.path.dirname(os.path.abspath(__file__))
sys.path.append(cur_d)

from api.routes import app
from ui.dashboard import make_dash

def r_fapi():
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")

if __name__ == "__main__":
    nest_asyncio.apply()

    th = threading.Thread(target=r_fapi, daemon=True)
    th.start()

    time.sleep(2)

    try:
        ngrok.set_auth_token("Token")
        url_obj = ngrok.connect(8000)
        p_url = url_obj.public_url
        print("\n" + "="*50)
        print(f"FastAPI is running at: {p_url}")
        print(f"Swagger API Docs: {p_url}/docs")
        print("="*50 + "\n")
    except Exception as e:
        print("Error: ngrok:", e)

    d = make_dash()
    d.launch(share=True, debug=True)
