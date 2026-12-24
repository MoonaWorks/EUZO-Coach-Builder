import re
def sales(text,relative):
    targets=['cabin/121h4.sii', 'engine/d2676_324.sii', 'engine/d2676_353.sii', 'engine/d2676_382.sii', 'transmission/tm_1226dd.sii', 'transmission/tm_1226ddr.sii']
    if relative.as_posix() not in targets:return text
    for key,value in [('price','1'),('unlock','0')]:
        text,n=re.subn(r'(?m)^([ \t]*'+key+r':[ \t]*)[0-9]+(?=[ \t]*(?:#.*)?$)',lambda match:match[1]+value,text)
        if n!=1:raise ValueError('Ambiguous '+key)
    return text

