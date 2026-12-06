"""What-If Academic Advisor - Expert System (Python engine). Run: python server.py -> http://localhost:8000
Stdlib only. Same REST API as the Prolog engine (server.pl)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

D = Path(__file__).parent
KB = json.loads((D / 'kb.json').read_text(encoding='utf-8'))   # Knowledge Base
C, MAX, TERMS = KB['courses'], 6, 14                           # C[code] = [name, offered, prereqs]

def dep(cs, c):
    """Number of courses that (transitively) require c -> used as a priority/criticality measure."""
    seen, stack = set(), [c]
    while stack:
        x = stack.pop()
        for d in cs:
            if x in C[d][2] and d not in seen:
                seen.add(d); stack.append(d)
    return len(seen)

def infer(prog, acts):
    """Forward-chaining inference engine. Working memory = removed/postponed/failed/blocked/passed facts."""
    cs = KB['programs'][prog]
    removed = {a['course'] for a in acts if a['type'] == 'remove'}
    post = {a['course']: int(a['term']) for a in acts if a['type'] == 'postpone'}
    fail = {(a['course'], int(a['term'])) for a in acts if a['type'] == 'fail'}
    passed, plan, log, blocked = {}, {}, [], set()
    changed = True
    while changed:                                   # R1 (cascade): fire until fixpoint
        changed = False
        for c in cs:
            if c not in removed | blocked and any(p in removed | blocked for p in C[c][2]):
                blocked.add(c); changed = True
                log.append("R1: %s is blocked because a prerequisite is unavailable" % c)
    for t in range(1, TERMS + 1):
        season = 'f' if t % 2 else 's'
        # R2: eligible(c,t) if offered, prerequisites passed, not removed/blocked/postponed
        el = [c for c in cs if c not in passed and c not in removed and c not in blocked
              and C[c][1] in (season, 'b') and t >= post.get(c, 0) and all(p in passed for p in C[c][2])]
        el.sort(key=lambda c: -dep(cs, c))           # R3 conflict resolution: critical path first
        for c in el[:MAX]:
            plan.setdefault(t, []).append(c)
            if (c, t) in fail:
                log.append("T%d: %s FAILED -> it will be retaken in its next offering" % (t, c))
            else:
                passed[c] = t
                log.append("T%d: %s scheduled (prerequisites %s passed, offered in %s)" %
                           (t, c, C[c][2] or 'none', 'fall' if season == 'f' else 'spring'))
        if all(c in passed or c in removed or c in blocked for c in cs):
            break
    return passed, plan, log, blocked, removed

def simulate(prog, acts):
    cs, b, s = KB['programs'][prog], infer(prog, []), infer(prog, acts)
    pack = lambda r: {'plan': sorted([t, v] for t, v in r[1].items()), 'grad': max(r[0].values()) if r[0] else None}
    notdone = [{'course': c, 'name': C[c][0],
                'reason': 'removed from the plan' if c in s[4] else
                          'blocked by an unavailable prerequisite' if c in s[3] else
                          'not completed within the time horizon'} for c in cs if c not in s[0]]
    advice = ["%s is a critical course: %d other courses depend on it" % (a['course'], dep(cs, a['course']))
              for a in acts if dep(cs, a['course']) >= 3]
    return {'baseline': pack(b), 'scenario': pack(s), 'graduates': not notdone, 'notdone': notdone,
            'delayed': [{'course': c, 'name': C[c][0], 'from': b[0][c], 'to': s[0][c]}
                        for c in cs if c in s[0] and s[0][c] > b[0][c]],
            'advice': advice, 'log': s[2]}

class H(BaseHTTPRequestHandler):
    def reply(self, body, ct='application/json'):
        b = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(200); self.send_header('Content-Type', ct + '; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_OPTIONS(self):
        self.send_response(204); self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type'); self.end_headers()
    def do_GET(self):
        if self.path == '/api/info':
            self.reply({'engine': 'Python engine', 'programs': {p: [[c, C[c][0]] for c in l] for p, l in KB['programs'].items()}})
        else:
            self.reply((D / 'index.html').read_bytes(), 'text/html')
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.reply(simulate(d['program'], d['actions']))

if __name__ == '__main__':
    print('Python expert system on http://localhost:8000')
    HTTPServer(('', 8000), H).serve_forever()
