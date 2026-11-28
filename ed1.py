import re
p="app/generators/algebraic/exponents_scientific.py"
s=open(p,encoding="utf-8").read()
R=[
("**Negative Scientific Notation to Ordinary Decimal:** ","Negative Scientific Notation to Ordinary Decimal: "),
("**left** (filling","left (filling"),
("**Fixing Small Numbers in Scientific Notation:** ","Fixing Small Numbers in Scientific Notation: "),
("**only one non-zero digit** in front","only one non-zero digit in front"),
("**Multiplying in Scientific Notation:** ","Multiplying in Scientific Notation: "),
("**Add** the exponents","Add the exponents"),
("**Multiplying When the Front Number Is $10$ or More:** ","Multiplying When the Front Number Is $10$ or More: "),
("comma $1$ place **left** and **add $1$** to","comma $1$ place left and add $1$ to"),
("**Dividing in Scientific Notation:** ","Dividing in Scientific Notation: "),
("**Subtract** the bottom","Subtract the bottom"),
("**Squaring in Scientific Notation:** ","Squaring in Scientific Notation: "),
("**square the front number**","square the front number"),
("**multiply the exponent of $10$ by $2$**","multiply the exponent of $10$ by $2$"),
# vocabulary
("Divide the coefficients first","Divide the front numbers first"),
("Multiply the coefficients first","Multiply the front numbers first"),
("Square the coefficient first","Square the front number first"),
("Multiply or divide the coefficients, then","Multiply or divide the front numbers, then"),
("If the coefficient is no longer between $1$ and $10$, \"\n    r\"re-normalise it and adjust","If the front number is no longer between $1$ and $10$, \"\n    r\"rewrite it and adjust"),
("The coefficient ${unnorm}$","The front number ${unnorm}$"),
("The coefficient ${sig}$","The front number ${sig}$"),
("The coefficient ${p}$ is not between $1$ and $10$. Re-normalise it and add","The front number ${p}$ is not between $1$ and $10$. Rewrite it and add"),
("You divided the coefficient by $10$","You divided the front number by $10$"),
("You added the coefficients. Multiply the coefficients instead.","You added the front numbers. Multiply the front numbers instead."),
("You multiplied the coefficients. Divide the coefficients instead.","You multiplied the front numbers. Divide the front numbers instead."),
("You subtracted the coefficients. Divide the coefficients instead.","You subtracted the front numbers. Divide the front numbers instead."),
("You did not square the coefficient ${c}$. The power $2$ applies to the coefficient as well.","You did not square the front number ${c}$. The power $2$ applies to the front number as well."),
("You normalised ${sq}$ to ${a}$","You rewrote ${sq}$ as ${a}$"),
("Moving the comma left makes the coefficient smaller","Moving the comma left makes the front number smaller"),
("You changed the coefficient but kept the exponent ${k}$.","You changed the front number but kept the exponent ${k}$."),
("You changed the coefficient but kept the exponent.","You changed the front number but kept the exponent."),
("The coefficient ${sig}$ is not","The front number ${sig}$ is not"),
("Moving the comma right to normalise it lowers","Moving the comma right to rewrite it lowers"),
("Re-normalise","Rewrite"),
# hints leaks (second hints)
("rf\"Now add the exponents: ${_sum(m, n)} = {e}$, and write your answer as $a \\\\times 10^{{n}}$.\"","rf\"Now add the exponents: ${_sum(m, n)}$, and write your answer as $a \\\\times 10^{{n}}$.\""),
("rf\"Write ${p}$ as ${a} \\\\times 10^{{1}}$ and combine it with $10^{{{m + n}}}$.\"","rf\"Rewrite ${p}$ so there is 1 digit before the comma, then combine the powers of $10$ by adding the exponents.\""),
("rf\"Multiply the exponent by $2$: ${m} \\\\times 2 = {2 * m}$, then rewrite","rf\"Multiply the exponent ${m}$ by $2$, then rewrite"),
]
for a,b in R:
    if a not in s: print("MISSING",a[:60])
    s=s.replace(a,b)
open(p,"w",encoding="utf-8").write(s)
