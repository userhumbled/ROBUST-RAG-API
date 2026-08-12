from core.vector_store import VecStore
from core.embedders import GoogleEmb, LocalEmb
from core.llms import GeminiLLM, OpenAILLM

### global conf
# ---
class GConf:
    def __init__(self):
        self.gem_key = ""
        self.oai_key = ""
        self.or_key = ""
        self.llm_prov = "Gemini"
        self.gem_mod = "gemini-2.5-flash"
        self.emb_prov = "Local"
        self.r_mode = "simple"
        self.thresh = 0.35
        self.temp = 0.7
        self.vec_store = VecStore()

    def get_emb(self):
        if self.emb_prov == "Google":
            if len(self.gem_key) == 0:
                raise ValueError("Error: gemini key yo'q")
            return GoogleEmb(api_key=self.gem_key)
        
        return LocalEmb()

    def get_llm(self):
        if self.llm_prov == "Gemini":
            if len(self.gem_key) == 0:
                raise ValueError("Error: gemini key yo'q")
            return GeminiLLM(api_key=self.gem_key, mod=self.gem_mod)
        
        if self.llm_prov == "OpenAI":
            if len(self.oai_key) == 0:
                raise ValueError("Error: oai key yo'q")
            return OpenAILLM(api_key=self.oai_key)
            
        if self.llm_prov == "OpenRouter":
            if len(self.or_key) == 0:
                raise ValueError("Error: or key yo'q")
            return OpenAILLM(api_key=self.or_key, mod="gpt-4o-mini", b_url="https://openrouter.ai/api/v1")
            
        raise ValueError("Unknown LLM Provider")

### singleton init
# ---
g_conf = GConf()
