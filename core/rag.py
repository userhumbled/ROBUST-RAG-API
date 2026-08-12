### rag dvijok
# ---
class RagEng:
    def __init__(self, v_str, emb, llm, m="simple", thr=0.35, tmp=0.7):
        self.v_str = v_str
        self.emb = emb
        self.llm = llm
        self.m = m.lower()
        self.thr = thr
        self.tmp = tmp

    def d_run(self, q_str, m_prmt=None):
        q_e = self.emb.emb_q(q_str)
        docs_res = self.v_str.do_srch(q_e, t_k=3)
        
        if len(docs_res) == 0:
            return "No context available.", 0.0, []

        t_score = docs_res[0]["score"]
        if self.m == "advanced":
            if t_score < self.thr:
                return "Information not found in the provided documents.", t_score, []

        c_parts = []
        cits = []
        
        i = 0
        while i < len(docs_res):
            r = docs_res[i]
            
            p_n = "unknown"
            if "page" in r["metadata"]:
                p_n = r["metadata"]["page"]
                
            s_n = "unknown"
            if "source" in r["metadata"]:
                s_n = r["metadata"]["source"]
                
            p_str = "[page " + p_n + "] (Source: " + s_n + ")\n" + r["chunk"]
            c_parts.append(p_str)
            
            c_dict = {}
            c_dict["page"] = p_n
            c_dict["source"] = s_n
            c_dict["score"] = float(r["score"])
            cits.append(c_dict)
            
            i += 1
        
        c_str = ""
        j = 0
        while j < len(c_parts):
            c_str = c_str + c_parts[j] + "\n\n"
            j += 1
            
        t_val = self.tmp
        if self.m == "advanced":
            t_val = 0.0
            
        try:
            ans = self.llm.gen_ans(c_str, q_str, t_val, m_prmt)
        except Exception as e:
            ans = "Error: " + str(e)
            
        return ans, float(t_score), cits
