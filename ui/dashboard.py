import gradio as gr
import requests
import os
from config import g_conf

### ui conf up
# ---
def up_conf(g_key, o_key, or_key, l_prv, g_mod, e_prv, mode, thr, tmp):
    try:
        g_conf.gem_key = g_key.strip()
        g_conf.oai_key = o_key.strip()
        g_conf.or_key = or_key.strip()
        g_conf.llm_prov = l_prv
        g_conf.gem_mod = g_mod
        g_conf.emb_prov = e_prv
        g_conf.r_mode = mode.lower()
        g_conf.threshold = float(thr)
        g_conf.temperature = float(tmp)
        return "Yaxshi worked!"
    except Exception as e:
        return "Error: " + str(e)

def up_to_api(f_obj):
    if not f_obj:
        return "No file."
    try:
        f = open(f_obj, "rb")
        f_b = os.path.basename(f_obj)
        f_dict = {}
        f_dict["file"] = (f_b, f)
        
        r = requests.post("http://127.0.0.1:8000/upload", files=f_dict)
        f.close()
        
        if r.status_code == 200:
            d = r.json()
            if "message" in d:
                return "Yaxshi " + d["message"]
            return "Yaxshi Uploaded"
            
        return "Error: " + r.text
    except Exception as e:
        return "Error: " + str(e)

def ch_api(msg, hist, m_prmt=""):
    try:
        p_ld = {}
        p_ld["question"] = msg
        
        if m_prmt and len(m_prmt.strip()) > 0:
            p_ld["master_prompt"] = m_prmt.strip()
            
        r = requests.post("http://127.0.0.1:8000/chat", json=p_ld)
        if r.status_code == 200:
            d = r.json()
            
            a = ""
            if "answer" in d:
                a = d["answer"]
                
            c = 0.0
            if "confidence" in d:
                c = d["confidence"]
                
            ct = []
            if "citations" in d:
                ct = d["citations"]
            
            c_s = ""
            i = 0
            while i < len(ct):
                itm = ct[i]
                c_s = c_s + "- Page " + str(itm['page']) + " (" + str(itm['source']) + ") (Score: " + str(itm['score']) + ")\n"
                i += 1
                
            if len(c_s) > 0:
                return a + "\n\n**Confidence:** " + str(c) + "\n**Citations:**\n" + c_s
            else:
                return a + "\n\n**Confidence:** " + str(c)
                
        return "Error: " + r.text
    except Exception as e:
        return "Error: " + str(e)

### gradio demo buyoqda
# ---
def make_dash():
    demo = gr.Blocks(title="RAG Panel")
    
    with demo:
        with gr.Tab("Settings"):
            g_in = gr.Textbox(label="Gemini API Key", type="password")
            o_in = gr.Textbox(label="OpenAI API Key", type="password")
            or_in = gr.Textbox(label="OpenRouter API Key", type="password")
            
            l_dp = gr.Dropdown(choices=["Gemini", "OpenAI", "OpenRouter"], value="Gemini", label="LLM")
            gm_dp = gr.Dropdown(
                choices=[
                    "gemini-2.5-flash",
                    "gemini-3-flash-preview",
                    "gemini-3.5-flash",
                    "gemini-3.6-flash",
                    "gemini-3.5-flash-lite",
                    "gemini-2.5-flash-lite"
                ],
                value="gemini-2.5-flash",
                label="Gem Mod"
            )
            e_dp = gr.Dropdown(choices=["Google", "Local"], value="Local", label="Emb")
            
            m_rad = gr.Radio(choices=["Simple", "Advanced"], value="Simple", label="Mode")
            t_sld = gr.Slider(0.0, 1.0, value=0.35, step=0.01, label="Thresh")
            tm_sld = gr.Slider(0.0, 1.0, value=0.7, step=0.01, label="Temp")
            
            s_btn = gr.Button("Save")
            s_out = gr.Markdown()
            
            s_btn.click(
                up_conf,
                inputs=[g_in, o_in, or_in, l_dp, gm_dp, e_dp, m_rad, t_sld, tm_sld],
                outputs=[s_out]
            )
            
        with gr.Tab("Chat Upload"):
            with gr.Row():
                with gr.Column(scale=1):
                    f_up = gr.File(label="Upload", type="filepath")
                    u_btn = gr.Button("Send")
                    u_out = gr.Markdown()
                    u_btn.click(up_to_api, inputs=[f_up], outputs=[u_out])
                
                with gr.Column(scale=2):
                    m_in = gr.Textbox(label="Master Prompt", lines=2)
                    cb = gr.ChatInterface(fn=ch_api, additional_inputs=[m_in])
                    
    return demo
