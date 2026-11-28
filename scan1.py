import re
from types import SimpleNamespace
from app.generators.registry import generate_problem_for_node
import app.generators.algebraic.exponents_scientific
def strs(o,path=""):
    if isinstance(o,str): yield path,o
    elif isinstance(o,dict):
        for k,v in o.items(): yield from strs(v,path+"."+str(k))
    elif isinstance(o,(list,tuple)):
        for i,v in enumerate(o): yield from strs(v,path+f"[{i}]")
issues={}
for nid in ["gr8_nor_012","gr9_nor_009","gr9_nor_010"]:
    for kp in range(1,5):
        for seed in range(150):
            b=generate_problem_for_node(SimpleNamespace(id=nid),cognitive_level=kp,seed=seed,is_placement_mc=False)
            d=b.model_dump()
            skip=("seed_parameters","canonical","expected_sub","correct_option")
            ans=set(b.canonical_expr_strings)
            for p,s in strs(d):
                if any(x in p for x in skip): continue
                for name,rx in [("chain=",None),("arrow",r"\u21d2|\\Rightarrow|\\implies|\u2192"),("star",r"\*\*"),("coeff",r"(?i)coefficient|reciprocal|normalis|re-normal"),("dot",r"\u00b7|\\cdot"),("caps",r"\b[A-Z]{3,}\b")]:
                    if name=="chain=":
                        hit = any(seg.count("=")>1 for seg in re.split(r"\n",s)) and "faded" not in p or s.count("=")>1
                    else: hit=re.search(rx,s)
                    if hit: issues.setdefault((nid,kp,name,re.sub(r"\d+","N",s)[:150],re.sub(r"\.[^.]*$","",p.split("[")[0]) if False else p.split(".misc")[0]),0); issues[(nid,kp,name,re.sub(r"\d+","N",s)[:150],p.split(".misc")[0])]+=1
            # leak: step0 hint (and hint text) containing canonical forms or intermediate
            for i,st in enumerate(b.socratic_steps):
                h=st.hint_sa_latex
                for a in st.expected_sub_answer_exprs:
                    t=a.replace("*10**"," \\times 10^").replace("(","{").replace(")","}")
                    plain=a.replace("*10**(","").replace("*10**","")
                    if i==0 and (a in h or re.search(r"(?<![\d,])"+re.escape(a)+r"(?![\d,])",h)):
                        issues.setdefault((nid,kp,"leak0",h[:120],""),0)
                if i==1:
                    for a in st.expected_sub_answer_exprs:
                        pass
for k in sorted(issues): print(k, issues[k])
print(len(issues))

