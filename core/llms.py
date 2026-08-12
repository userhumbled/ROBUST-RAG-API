from google import genai
import openai

class BaseLlm:
    def gen_ans(self, ctx, q, temp, m_prompt=None):
        pass

### gemini llm
# ---
class GeminiLLM(BaseLlm):
    def __init__(self, api_key, mod='gemini-2.5-flash'):
        self.cli = genai.Client(api_key=api_key)
        self.mod = mod
        
    def gen_ans(self, ctx, q, temp, m_prompt=None):
        try:
            p_parts = []
            p_parts.append("Context:\n" + ctx)
            p_parts.append("\nQuestion:\n" + q)
            
            if m_prompt and len(m_prompt) > 0:
                p_parts.append("\nAdditional Style/Role (follow this loosely): " + m_prompt)
            
            p_parts.append("\nCRITICAL: Answer strictly based on the context and cite pages exactly as [page X] at all costs.")
            
            p_str = ""
            i = 0
            while i < len(p_parts):
                p_str = p_str + p_parts[i] + "\n"
                i += 1
            
            bad_mods = ['gemini-3.6-flash', 'gemini-3.5-flash-lite']
            
            is_bad = False
            j = 0
            while j < len(bad_mods):
                if self.mod == bad_mods[j]:
                    is_bad = True
                j += 1
                
            if is_bad:
                res = self.cli.models.generate_content(
                    model=self.mod,
                    contents=p_str
                )
            else:
                cfg = {'temperature': temp}
                res = self.cli.models.generate_content(
                    model=self.mod,
                    contents=p_str,
                    config=cfg
                )
            return res.text
        except Exception as e:
            print("Error: gemini:", e)

### openai llm
# ---
class OpenAILLM(BaseLlm):
    def __init__(self, api_key, mod='gpt-4o-mini', b_url=None):
        self.cli = openai.OpenAI(api_key=api_key, base_url=b_url)
        self.mod = mod
        
    def gen_ans(self, ctx, q, temp, m_prompt=None):
        try:
            p_parts = []
            p_parts.append("Context:\n" + ctx)
            p_parts.append("\nQuestion:\n" + q)
            
            if m_prompt and len(m_prompt) > 0:
                p_parts.append("\nAdditional Style/Role (follow this loosely): " + m_prompt)
            
            p_parts.append("\nCRITICAL: Answer strictly based on the context and cite pages exactly as [page X] at all costs.")
            
            p_str = ""
            i = 0
            while i < len(p_parts):
                p_str = p_str + p_parts[i] + "\n"
                i += 1
                
            msg = []
            m_dict = {}
            m_dict["role"] = "user"
            m_dict["content"] = p_str
            msg.append(m_dict)
            
            res = self.cli.chat.completions.create(
                model=self.mod,
                messages=msg,
                temperature=temp
            )
            
            ans = res.choices[0].message.content
            return ans
        except Exception as e:
            print("Error: oai:", e)
