p="app/generators/algebraic/exponents_scientific.py"
s=open(p,encoding="utf-8").read()
R=[
("rf\"Now add the exponents: ${_sum(m, n)} = {e}$, and write your answer as $a \\times 10^{{n}}$.\"","rf\"Now add the exponents: ${_sum(m, n)}$, and write your answer as $a \\times 10^{{n}}$.\""),
("rf\"Write ${p}$ as ${a} \\times 10^{{1}}$ and combine it with $10^{{{m + n}}}$.\"","\"Rewrite the product so there is 1 digit before the comma, then add the exponents of $10$.\""),
("rf\"Multiply the exponent by $2$: ${m} \\times 2 = {2 * m}$, then rewrite","rf\"Multiply the exponent ${m}$ by $2$, then rewrite"),
]
for a,b in R:
    if a not in s: print("MISSING",a[:60])
    s=s.replace(a,b)
open(p,"w",encoding="utf-8").write(s)
