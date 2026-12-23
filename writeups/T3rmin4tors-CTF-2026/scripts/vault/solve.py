#!/usr/bin/env python3
import re, struct, subprocess

# 1. disassemble once, index every instruction by address
out = subprocess.check_output(
    ['objdump', '-d', '-M', 'intel', '--no-show-raw-insn', 'vault']).decode()
ins, order = {}, []
for line in out.splitlines():
    m = re.match(r'\s+([0-9a-f]+):\t(.*)', line)
    if m:
        a = int(m.group(1), 16)
        ins[a] = m.group(2).strip()
        order.append(a)
data = open('vault', 'rb').read()

# 2. state -> handler address
#    (a) the cmp [rbp-4], STATE / je HANDLER chain in the dispatcher
st2addr = {}
for a in order:
    if 0x40119e <= a < 0x401664 and ins[a].startswith('cmp    DWORD PTR [rbp-0x4],'):
        state = int(ins[a].split(',')[1], 16)
        nxt = ins[order[order.index(a) + 1]]
        m = re.match(r'je\s+([0-9a-f]+)', nxt)
        if m:
            st2addr[state] = int(m.group(1), 16)
#    one state my pattern missed, handler found by hand
st2addr[0x204f] = 0x401b78
#    (b) states 0x1000..0x1004 go through a jump table in .rodata
for i in range(5):
    st2addr[0x1000 + i] = 0x402048 + struct.unpack_from('<i', data, 0x2048 + 4 * i)[0]

def block(addr, n=14):
    i = order.index(addr)
    return [ins[order[i + k]] for k in range(n)]

# 3. walk the chain from the entry state, recovering one key byte per handler
key, s, visited = {}, 0x1000, 0
while s not in (0x1001, 0x1002):          # success / denied
    b = block(st2addr[s])
    visited += 1
    if s == 0x1000:                        # strlen(argv[1]) == 48 check
        s = [int(x.split(',')[1], 16) for x in b
             if x.startswith('mov    eax,0x') and int(x.split(',')[1], 16) > 0x1002][0]
        continue

    # index = last `add rax, N` BEFORE the cmp (0 if there is none: first char!)
    off, cmpv = 0, None
    for x in b:
        m = re.match(r'add    rax,(0x[0-9a-f]+)', x)
        if m:
            off = int(m.group(1), 16)
        m = re.match(r'cmp    (al|BYTE PTR \[rbp-0x19\]),(0x[0-9a-f]+)', x)
        if m:
            cmpv = int(m.group(2), 16)
            break                          # stop at the cmp: this was the bug

    nxt = [int(x.split(',')[1], 16) for x in b if x.startswith('mov    eax,0x')][0]
    key[off] = (cmpv - off) & 0xff         # check is key[i] + i == K (mod 256)
    s = nxt

assert s == 0x1001 and sorted(key) == list(range(48)), (hex(s), len(key))
flag = ''.join(chr(key[i]) for i in range(48))
print(flag)
