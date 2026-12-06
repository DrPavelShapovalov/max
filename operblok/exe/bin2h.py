"""Встраивает pult.html в исходник запускателя как массив байтов (замена xxd -i)."""
import sys
data=open(sys.argv[1],'rb').read()
with open(sys.argv[2],'w') as f:
    f.write('unsigned char pult_html[] = {\n')
    for i in range(0,len(data),20): f.write(','.join(str(b) for b in data[i:i+20])+',\n')
    f.write('};\nunsigned int pult_html_len = %d;\n' % len(data))
