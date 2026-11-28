import json,re,sys
from app.generators.registry import get_generator
import app.generators.algebraic.exponents_scientific
from app.generators import registry
print([x for x in dir(registry) if not x.startswith('_')])
