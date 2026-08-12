import os
import re
import pypdf
import docx

### cleaning
# ---
def cln_txt(t):
    if len(t) == 0:
        return ""
    t = re.sub(r'\s+', ' ', t)
    return t.strip()

### chunking buyoqda
# ---
def make_chunks(txt, src, pg, ch_sz=200, ovlap=50):
    cln = cln_txt(txt)
    words = cln.split()
    
    chunks = []
    m_data = []
    
    step = ch_sz - ovlap
    if step <= 0:
        step = ch_sz
        
    i = 0
    while i < len(words):
        ch_words = words[i:i + ch_sz]
        
        if len(ch_words) > 0:
            ch_str = " ".join(ch_words)
            chunks.append(ch_str)
            
            m_dict = {}
            m_dict["source"] = src
            m_dict["page"] = str(pg)
            m_data.append(m_dict)
            
        i = i + step
        
    return chunks, m_data

### parse docs
# ---
def parse_doc(f_path, f_name):
    chunks = []
    m_data = []
    
    # get ext
    tmp = os.path.splitext(f_name)
    ext = tmp[1].lower()
    
    try:
        if ext == ".pdf":
            f = open(f_path, "rb")
            reader = pypdf.PdfReader(f)
            
            i = 0
            while i < len(reader.pages):
                pg = reader.pages[i]
                txt = pg.extract_text()
                
                if txt and len(txt) > 0:
                    c, m = make_chunks(txt, f_name, i + 1)
                    
                    # extend manual loop
                    j = 0
                    while j < len(c):
                        chunks.append(c[j])
                        m_data.append(m[j])
                        j += 1
                        
                i += 1
            f.close()
            
        elif ext == ".docx":
            doc = docx.Document(f_path)
            c_pg = 1
            c_txt = ""
            
            i = 0
            while i < len(doc.paragraphs):
                p = doc.paragraphs[i]
                c_txt = c_txt + p.text + "\n"
                
                if (i + 1) % 20 == 0:
                    c, m = make_chunks(c_txt, f_name, c_pg)
                    
                    j = 0
                    while j < len(c):
                        chunks.append(c[j])
                        m_data.append(m[j])
                        j += 1
                        
                    c_pg += 1
                    c_txt = ""
                i += 1
                
            if len(c_txt.strip()) > 0:
                c, m = make_chunks(c_txt, f_name, c_pg)
                j = 0
                while j < len(c):
                    chunks.append(c[j])
                    m_data.append(m[j])
                    j += 1
                    
        elif ext == ".txt" or ext == ".md":
            f = open(f_path, "r", encoding="utf-8")
            txt = f.read()
            f.close()
            
            c, m = make_chunks(txt, f_name, 1)
            j = 0
            while j < len(c):
                chunks.append(c[j])
                m_data.append(m[j])
                j += 1
        else:
            print("Error: unsupported file")
            
    except Exception as e:
        print("Error: parser:", e)
        
    return chunks, m_data
