import sys
base_fn, rep_fn, out_fn = sys.argv[1:4]
base={}
for line in open(base_fn, errors='ignore'):
    p=line.rstrip('\n').split()
    if len(p)>=7: base[p[0]]=' '.join(p[1:])
changed=[]; new=[]
for line in open(rep_fn, errors='ignore'):
    p=line.rstrip('\n').split()
    if len(p)<7: continue
    if p[0] not in base: new.append(p[0])
    elif base[p[0]] != ' '.join(p[1:]): changed.append(p[0])
print('base',len(base),'new',len(new),'changed',len(changed))
open(out_fn,'w').write('\n'.join(changed+new)+'\n')
