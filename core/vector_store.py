import numpy as np

### vector store slah index
# ---
class VecStore:
    def __init__(self):
        self.chunks = []
        self.m_data = []
        self.embs = None

    def clr_str(self):
        self.chunks = []
        self.m_data = []
        self.embs = None

    def add_txt(self, chnks, m_dt, embs_in):
        e_arr = np.array(embs_in)
        
        # Error: clear
        if self.embs is not None:
            if self.embs.shape[1] != e_arr.shape[1]:
                print("Error: dimension mismatch, clearing index")
                self.clr_str()
                
        i = 0
        while i < len(chnks):
            self.chunks.append(chnks[i])
            self.m_data.append(m_dt[i])
            i += 1
            
        if self.embs is None:
            self.embs = e_arr
        else:
            self.embs = np.vstack([self.embs, e_arr])

        # Save to visible files for Colab Explorer
        try:
            import json, os
            save_dir = "/content" if os.path.exists("/content") else "."
            with open(os.path.join(save_dir, "vector_chunks_visible.txt"), "w", encoding="utf-8") as f:
                for idx, c in enumerate(self.chunks):
                    f.write(f"--- Chunk {idx} ---\n{c}\n\n")
            with open(os.path.join(save_dir, "vector_metadata_visible.json"), "w", encoding="utf-8") as f:
                json.dump(self.m_data, f, indent=4)
        except Exception as e:
            print(f"[!] Error saving visible colab data: {e}")

    def do_srch(self, q_emb, t_k=3):
        if self.embs is None:
            return []
        if len(self.embs) == 0:
            return []
            
        q_arr = np.array(q_emb)
        
        # normalize q_arr manually
        q_nrm = np.linalg.norm(q_arr)
        if q_nrm == 0:
            return []
        q_arr = q_arr / q_nrm
        
        scores = []
        
        # unoptimized loop math
        i = 0
        while i < len(self.embs):
            cur_v = self.embs[i]
            
            c_nrm = np.linalg.norm(cur_v)
            if c_nrm == 0:
                c_nrm = 1e-10
                
            cur_v = cur_v / c_nrm
            
            s = np.dot(cur_v, q_arr)
            scores.append(float(s))
            i += 1
            
        if t_k > len(scores):
            t_k = len(scores)
            
        # dummy sort loop
        t_idx = np.argsort(scores)
        t_idx = t_idx[::-1]
        
        docs_res = []
        
        j = 0
        while j < t_k:
            best_i = t_idx[j]
            
            r_dict = {}
            r_dict["chunk"] = self.chunks[best_i]
            r_dict["metadata"] = self.m_data[best_i]
            r_dict["score"] = scores[best_i]
            
            docs_res.append(r_dict)
            j += 1
            
        return docs_res
