def union(*ar):
    result = []
    for item in ar:
        for x in item:
            if x not in result:
                result.append(x)
    return result

print(union('HAN', 'EGG'))

print( union('HAN', 'EGG', 'SMAN'))


g = lambda x, y: x + y

print(g(1,2))

print((lambda x: x * x)(3))
