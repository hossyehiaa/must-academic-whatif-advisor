%% What-If Academic Advisor - Expert System (SWI-Prolog engine)
%% Run:  swipl server.pl   ->  http://localhost:8001
:- use_module(library(http/thread_httpd)).
:- use_module(library(http/http_dispatch)).
:- use_module(library(http/http_json)).
:- use_module(library(http/json)).
:- use_module(library(lists)).

:- prolog_load_context(directory, D), assertz(base_dir(D)).

%% ---- Knowledge Base (loaded from kb.json as facts) + Working Memory ----
:- dynamic course/3, prereq/2, in_prog/2.                    % static knowledge
:- dynamic cur/1, passed/2, taken/2, removed/1, postponed/2, failed/2, logline/1.  % working memory

load_kb :-
    base_dir(D), directory_file_path(D, 'kb.json', F),
    setup_call_cleanup(open(F, read, S, [encoding(utf8)]),
                       json_read_dict(S, KB, [value_string_as(atom)]), close(S)),
    dict_pairs(KB.courses, _, Cs),
    forall(member(C-[N,O,Pre], Cs),
           ( assertz(course(C,N,O)), forall(member(P,Pre), assertz(prereq(C,P))) )),
    dict_pairs(KB.programs, _, Ps),
    forall(member(P-L, Ps), forall(member(C,L), assertz(in_prog(P,C)))).

%% ---- Inference rules ----
inp(C) :- cur(P), in_prog(P, C).
offered(b, _).
offered(f, T) :- T mod 2 =:= 1.
offered(s, T) :- T mod 2 =:= 0.
requires(D, P) :- prereq(D, P).
requires(D, P) :- prereq(D, X), requires(X, P).
blocked(C) :- prereq(C, P), ( removed(P) ; blocked(P) ), !.                % R1 cascade
eligible(C, T) :-                                                         % R2
    inp(C), \+ passed(C,_), \+ removed(C), \+ blocked(C),
    course(C,_,O), offered(O,T), \+ ( postponed(C,X), T < X ),
    forall(prereq(C,P), passed(P,_)).
dep(C, N) :- ( setof(D, (inp(D), requires(D,C)), L) -> length(L,N) ; N = 0 ).
remaining :- inp(C), \+ passed(C,_), \+ removed(C), \+ blocked(C), !.

%% ---- Forward-chaining loop: match -> resolve (critical path first) -> act ----
sim(T) :-
    (   ( T > 14 ; \+ remaining ) -> true
    ;   findall(K-C, (eligible(C,T), dep(C,N), K is -N), Ps),            % R3
        keysort(Ps, S), pairs_values(S, Cs),
        ( append(Sel, _, Cs), length(Sel, 6) -> true ; Sel = Cs ),
        forall(member(C, Sel),
               (   assertz(taken(C,T)),
                   findall(P, prereq(C,P), Pre),
                   (   failed(C,T)
                   ->  format(atom(L), 'T~w: ~w FAILED -> it will be retaken in its next offering', [T,C])
                   ;   assertz(passed(C,T)),
                       format(atom(L), 'T~w: ~w scheduled (prerequisites ~w passed)', [T,C,Pre]) ),
                   assertz(logline(L)) )),
        T1 is T + 1, sim(T1) ).

act(A) :- get_dict(type,A,Ty), get_dict(course,A,C),
          ( get_dict(term,A,T) -> true ; T = 0 ), act(Ty, C, T).
act(remove,   C, _) :- assertz(removed(C)).
act(postpone, C, T) :- assertz(postponed(C,T)).
act(fail,     C, T) :- assertz(failed(C,T)).

run(P, Acts, r(Plan,G,Passed,Log,Not)) :-
    retractall(cur(_)), retractall(passed(_,_)), retractall(taken(_,_)), retractall(removed(_)),
    retractall(postponed(_,_)), retractall(failed(_,_)), retractall(logline(_)),
    assertz(cur(P)), forall(member(A,Acts), act(A)), sim(1),
    findall([T,Cs], (between(1,14,T), findall(C,taken(C,T),Cs), Cs \== []), Plan),
    findall(T, passed(_,T), Ts), ( Ts == [] -> G = null ; max_list(Ts, G) ),
    findall(C-T, passed(C,T), Passed), findall(L, logline(L), Log),
    findall(C-R, (inp(C), \+ passed(C,_), reason(C,R)), Not).

reason(C, 'removed from the plan')                      :- removed(C), !.
reason(C, 'blocked by an unavailable prerequisite')     :- blocked(C), !.
reason(_, 'not completed within the time horizon').

%% ---- REST API (same contract as server.py) ----
:- http_handler(root(.),            serve_index, []).
:- http_handler(root('api/info'),   api_info,    []).
:- http_handler(root('api/simulate'), api_sim,   []).

serve_index(_) :- base_dir(D), directory_file_path(D,'index.html',F),
                  read_file_to_string(F, HTML, []),
                  format('Content-type: text/html; charset=utf-8~n~n~s', [HTML]).

reply_json_cors(Dict) :-
    with_output_to(string(JSON), json_write_dict(current_output, Dict)),
    format('Content-type: application/json; charset=utf-8~nAccess-Control-Allow-Origin: *~nAccess-Control-Allow-Methods: GET, POST, OPTIONS~nAccess-Control-Allow-Headers: Content-Type~n~n~s', [JSON]).

reply_options :-
    format('Content-type: text/plain; charset=utf-8~nAccess-Control-Allow-Origin: *~nAccess-Control-Allow-Methods: GET, POST, OPTIONS~nAccess-Control-Allow-Headers: Content-Type~n~n').

api_info(Req) :-
    memberchk(method(options), Req), !, reply_options.
api_info(_) :-
    setof(P, C^in_prog(P,C), Ps),
    findall(P-L, (member(P,Ps), findall([C,N], (in_prog(P,C), course(C,N,_)), L)), Pairs),
    dict_pairs(Progs, _, Pairs),
    reply_json_cors(_{engine:'Prolog engine (SWI-Prolog)', programs:Progs}).

api_sim(Req) :-
    memberchk(method(options), Req), !, reply_options.
api_sim(Req) :-
    http_read_json_dict(Req, D, [value_string_as(atom)]),
    get_dict(program,D,P), get_dict(actions,D,Acts),
    run(P, [], r(BPlan,BG,BPass,_,_)),
    run(P, Acts, r(SPlan,SG,SPass,SLog,Not)),
    findall(_{course:C,name:N,from:F,to:T},
            ( member(C-F,BPass), member(C-T,SPass), T > F, course(C,N,_) ), Del),
    findall(_{course:C,name:N,reason:R}, ( member(C-R,Not), course(C,N,_) ), NotD),
    findall(A, ( member(Ac,Acts), get_dict(course,Ac,C), dep(C,K), K >= 3,
                 format(atom(A), '~w is a critical course: ~w other courses depend on it', [C,K]) ), Adv),
    ( Not == [] -> Gr = true ; Gr = false ),
    reply_json_cors(_{baseline:_{plan:BPlan,grad:BG}, scenario:_{plan:SPlan,grad:SG},
                      graduates:Gr, notdone:NotD, delayed:Del, advice:Adv, log:SLog}).

:- initialization((
    load_kb,
    ( getenv('PORT', PS) -> atom_number(PS, Port), Block = true ; Port = 8001, Block = false ),
    http_server(http_dispatch, [port(Port)]),
    format('Prolog expert system on http://localhost:~w~n', [Port]),
    ( Block -> thread_get_message(_) ; true )
)).
