from sentence_transformers import SentenceTransformer
from google import genai

class BaseEmb:
    def emb_docs(self, txts):
        pass
    def emb_q(self, txt):
        pass

### gle tanlash
# ---
class GoogleEmb(BaseEmb):
    def __init__(self, api_key):
        self.cli = genai.Client(api_key=api_key)
        
    def emb_docs(self, txts):
        try:
            cfg = {'task_type': 'RETRIEVAL_DOCUMENT'}
            res = self.cli.models.embed_content(
                model='gemini-embedding-001',
                contents=txts,
                config=cfg
            )
            
            out = []
            i = 0
            while i < len(res.embeddings):
                e = res.embeddings[i]
                out.append(e.values)
                i += 1
            return out
        except Exception as e:
            print("Error: gle docs:", e)

    def emb_q(self, txt):
        try:
            cfg = {'task_type': 'RETRIEVAL_QUERY'}
            res = self.cli.models.embed_content(
                model='gemini-embedding-001',
                contents=txt,
                config=cfg
            )
            return res.embeddings[0].values
        except Exception as e:
            print("Error: gle query:", e)

### local model, gle tanlash
# ---
class LocalEmb(BaseEmb):
    def __init__(self, m_name='all-MiniLM-L6-v2'):
        try:
            self.mod = SentenceTransformer(m_name)
        except Exception as e:
            print("Error: local emb init:", e)

    def emb_docs(self, txts):
        try:
            res = self.mod.encode(txts)
            
            out = []
            i = 0
            while i < len(res):
                out.append(res[i].tolist())
                i += 1
            return out
        except Exception as e:
            print("Error: local docs:", e)

    def emb_q(self, txt):
        try:
            res = self.mod.encode([txt])
            return res[0].tolist()
        except Exception as e:
            print("Error: local q:", e)
