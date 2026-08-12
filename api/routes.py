from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import shutil
import os
import tempfile

from core.parser import parse_doc
from core.rag import RagEng
from config import g_conf

### fast api route modeli
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(title="rag api")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ReqChat(BaseModel):
    question: str
    master_prompt: str | None = None

class CitMod(BaseModel):
    page: str
    source: str
    score: float

class ResChat(BaseModel):
    answer: str
    confidence: float
    citations: list[CitMod]

@app.post("/upload")
async def do_upl(file: UploadFile = File(...)):
    print("\n" + "="*50)
    print(f"[*] New API Request: Upload Document -> '{file.filename}'")
    tmp_p = ""
    try:
        t_spt = os.path.splitext(file.filename)
        ext = t_spt[1]
        
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
        shutil.copyfileobj(file.file, tmp)
        tmp_p = tmp.name
        tmp.close()
            
        print(f"[*] Segmentation and chunking started for: {file.filename}")
        chnks, m_dt = parse_doc(tmp_p, file.filename)
        
        if len(chnks) == 0:
            raise ValueError("Error: no text extracted from document")
            
        print(f"[*] Vectorisation started. Generated {len(chnks)} chunks.")
        e_obj = g_conf.get_emb()
        embs_in = e_obj.emb_docs(chnks)
        
        g_conf.vec_store.add_txt(chnks, m_dt, embs_in)
        print("[*] Document successfully vectorized and stored in memory.")
        
        return {"message": "Success " + str(len(chnks)) + " ta chunks"}
    except Exception as e:
        print(f"[!] Error during upload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if len(tmp_p) > 0:
            if os.path.exists(tmp_p):
                os.remove(tmp_p)

@app.post("/chat", response_model=ResChat)
async def do_cht(req: ReqChat):
    print("\n" + "="*50)
    print("[*] New API Request: Chat Inference")
    print(f"[*] Query: '{req.question[:60]}...'")
    try:
        e_obj = g_conf.get_emb()
        l_obj = g_conf.get_llm()
        
        r_eng = RagEng(
            v_str=g_conf.vec_store,
            emb=e_obj,
            llm=l_obj,
            m=g_conf.r_mode,
            thr=g_conf.threshold,
            tmp=g_conf.temperature
        )
        ans, cnf, cits = r_eng.d_run(req.question, req.master_prompt)
        print(f"[*] Inference complete. Confidence: {cnf:.2f}")
        
        return ResChat(answer=ans, confidence=cnf, citations=cits)
    except Exception as e:
        print(f"[!] Error during chat inference: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear_docs")
async def clr_docs():
    try:
        g_conf.vec_store.clr_str()
        return {"message": "Documents cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
