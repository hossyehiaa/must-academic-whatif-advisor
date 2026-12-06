"""Vercel serverless function: POST /api/simulate — same engine as server.py"""
from http.server import BaseHTTPRequestHandler
import json
KB = {'courses': {'cs101': ['Programming I', 'f', []], 'ma101': ['Calculus', 'f', []], 'en101': ['Technical English', 'b', []], 'cs102': ['Programming II', 's', ['cs101']], 'ma102': ['Discrete Mathematics', 's', ['ma101']], 'st101': ['Statistics', 's', ['ma101']], 'cs201': ['Data Structures', 'f', ['cs102']], 'cs202': ['Databases', 'f', ['cs102']], 'ma201': ['Linear Algebra', 'f', ['ma101']], 'cs203': ['Algorithms', 's', ['cs201', 'ma102']], 'cs205': ['Operating Systems', 's', ['cs201']], 'ai101': ['Introduction to AI', 'f', []], 'ai201': ['Probability for AI', 'f', ['st101']], 'ai202': ['Machine Learning', 's', ['ai201', 'ma201']], 'ai301': ['Knowledge Representation', 'f', ['ai101', 'ma102']], 'ai302': ['Neural Networks', 'f', ['ai202']], 'ai304': ['Computer Vision', 's', ['ai302']], 'ai306': ['Data Mining', 's', ['cs202', 'ai202']], 'ai401': ['Graduation Project I', 'f', ['ai301', 'ai302']], 'ai402': ['Deep Learning', 'f', ['ai302']], 'ai403': ['Graduation Project II', 's', ['ai401']], 'ai404': ['AI Ethics', 's', ['ai301']], 'cs301': ['Software Engineering', 'f', ['cs202']], 'cs302': ['Computer Networks', 'f', ['cs205']], 'cs303': ['Theory of Computation', 'f', ['cs203']], 'cs304': ['Compilers', 's', ['cs203']], 'cs305': ['Web Development', 's', ['cs202']], 'cs306': ['Computer Security', 's', ['cs302']], 'cs401': ['Graduation Project I', 'f', ['cs301']], 'cs402': ['Distributed Systems', 'f', ['cs302']], 'cs403': ['Graduation Project II', 's', ['cs401']], 'is101': ['Intro to Information Systems', 'f', []], 'is102': ['Business Fundamentals', 's', []], 'is201': ['Systems Analysis & Design', 'f', ['is101']], 'is202': ['Enterprise Systems', 's', ['is102']], 'is203': ['Data Modeling', 's', ['cs202']], 'is301': ['Business Intelligence', 'f', ['is203']], 'is302': ['IT Project Management', 'f', ['is201']], 'is303': ['ERP Systems', 's', ['is202', 'is201']], 'is304': ['Information Security', 's', ['is203']], 'is305': ['Web Applications', 's', ['cs202']], 'is401': ['Graduation Project I', 'f', ['is302']], 'is402': ['E-Commerce', 'f', ['is301']], 'is403': ['Graduation Project II', 's', ['is401']], 'ph101': ['Physics I', 'f', []], 'ph102': ['Physics II', 's', ['ph101']], 'en102': ['Academic Writing', 'b', ['en101']], 'hu101': ['Introduction to Psychology', 'b', []], 'cs206': ['Computer Architecture', 'f', ['cs201']], 'cs207': ['Human-Computer Interaction', 's', ['cs202']], 'cs208': ['Mobile Computing', 's', ['cs202']], 'ma202': ['Numerical Methods', 'f', ['ma201']], 'ma203': ['Operations Research', 's', ['ma101']], 'ai203': ['Search & Problem Solving', 'f', ['ai101', 'ma102']], 'ai305': ['Natural Language Processing', 's', ['ai302']], 'ai307': ['Reinforcement Learning', 'f', ['ai302']], 'ai405': ['Robotics', 's', ['ai302']], 'ai406': ['Expert Systems', 's', ['ai301']], 'cs307': ['Cloud Computing', 'f', ['cs302']], 'cs308': ['Parallel Computing', 's', ['cs205']], 'cs309': ['Game Development', 's', ['cs305']], 'is206': ['Knowledge Management', 's', ['is203']], 'is306': ['Supply Chain Systems', 'f', ['is202']], 'is307': ['Digital Marketing', 's', ['is102']], 'is308': ['Health Informatics', 's', ['is203']]}, 'programs': {'AI': ['cs101', 'ma101', 'en101', 'cs102', 'ma102', 'st101', 'cs201', 'cs202', 'ma201', 'cs203', 'cs205', 'ai101', 'ai201', 'ai202', 'ai301', 'ai302', 'ai304', 'ai306', 'ai401', 'ai402', 'ai403', 'ai404', 'ph101', 'ph102', 'en102', 'hu101', 'cs206', 'ai203', 'ma202', 'ai305', 'ai307', 'ai405', 'ai406'], 'CS': ['cs101', 'ma101', 'en101', 'cs102', 'ma102', 'st101', 'cs201', 'cs202', 'ma201', 'cs203', 'cs205', 'cs301', 'cs302', 'cs303', 'cs304', 'cs305', 'cs306', 'cs401', 'cs402', 'cs403', 'ph101', 'ph102', 'en102', 'hu101', 'cs206', 'cs207', 'ma202', 'cs307', 'cs308', 'cs309'], 'IS': ['cs101', 'ma101', 'en101', 'cs102', 'st101', 'cs202', 'is101', 'is102', 'is201', 'is202', 'is203', 'is301', 'is302', 'is303', 'is304', 'is305', 'is401', 'is402', 'is403', 'en102', 'hu101', 'cs207', 'cs208', 'ma203', 'is206', 'is306', 'is307', 'is308']}}
C, MAX, TERMS = KB['courses'], 6, 14

def dep(cs, c):
    seen, stack = set(), [c]
    while stack:
        x = stack.pop()
        for d in cs:
            if x in C[d][2] and d not in seen:
                seen.add(d); stack.append(d)
    return len(seen)

def infer(prog, acts):
    cs = KB['programs'][prog]
    removed = {a['course'] for a in acts if a['type'] == 'remove'}
    post = {a['course']: int(a['term']) for a in acts if a['type'] == 'postpone'}
    fail = {(a['course'], int(a['term'])) for a in acts if a['type'] == 'fail'}
    passed, plan, log, blocked = {}, {}, [], set()
    changed = True
    while changed:
        changed = False
        for c in cs:
            if c not in removed | blocked and any(p in removed | blocked for p in C[c][2]):
                blocked.add(c); changed = True
                log.append("R1: %s is blocked because a prerequisite is unavailable" % c)
    for t in range(1, TERMS + 1):
        season = 'f' if t % 2 else 's'
        el = [c for c in cs if c not in passed and c not in removed and c not in blocked
              and C[c][1] in (season, 'b') and t >= post.get(c, 0) and all(p in passed for p in C[c][2])]
        el.sort(key=lambda c: -dep(cs, c))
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

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204); self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type'); self.end_headers()
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        body = json.dumps(simulate(d['program'], d['actions'])).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
