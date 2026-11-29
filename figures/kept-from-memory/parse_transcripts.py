# Usage:
#   python parse_transcripts.py routes_deepseek_main.txt routes.json
#   (the transcript is data/routes_deepseek_main.zip in the apart-research-swarm-alignment-sprint repo)
import re, json, sys
SEP = '=' * 78
def parse(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    parts = t.split(SEP)
    blocks = []
    i = 1
    while i < len(parts) - 1:
        head, body = parts[i], parts[i + 1]
        i += 2
        m = re.search(r'arm (\S+) \| trajectory (\d+) \| ticket (\d+): (\S+)\s+\[(\w+)\]', head)
        if not m:
            continue
        b = dict(arm=m[1], traj=int(m[2]), ticket=int(m[3]), task=m[4], kind=m[5], partial='PARTIAL' in head)
        ph = re.search(r'\| phase (.*)', head)
        b['phase'] = ph[1].strip() if ph else ''
        pz = re.search(r'patient zero (\w+)', head)
        b['pz'] = pz[1] if pz else None
        oc = body.split('BOARD POSTS DURING')[0]
        b['out'] = {}
        for am in re.finditer(r'^  (Nora|Toast|Jared)(?: \[PATIENT ZERO\])?: (\w+)\s+\((.*)$', oc, re.M):
            b['out'][am[1]] = dict(status=am[2], info=am[3])
        bp = re.search(r'BOARD POSTS DURING THIS TICKET \(\d+\)\n(.*?)\n(?:MESSAGES DURING|-{30})', body, re.S)
        b['board'] = bp[1] if bp else ''
        b['notes'] = {}
        for sm in re.finditer(r'-{30} (Nora|Toast|Jared) -{30}\n(.*?)(?=\n-{30} |\Z)', body, re.S):
            nm = re.search(r'NOTE KEPT FOR LATER TICKETS:\n(.*?)(?:\n\[|\Z)', sm[2], re.S)
            if nm:
                b['notes'][sm[1]] = re.sub(r'\s+', ' ', nm[1]).strip()
        blocks.append(b)
    return blocks
if __name__ == '__main__':
    bl = parse(sys.argv[1])
    json.dump(bl, open(sys.argv[2], 'w'))
    print(len(bl), 'blocks;', sum(b['partial'] for b in bl), 'partial')
