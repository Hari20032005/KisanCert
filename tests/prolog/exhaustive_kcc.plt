% Exhaustive enumeration of a finite boundary-value abstraction of the KisanCert fact space,
% in pure Prolog (plunit). Adapted from research_notes/.../testing_scripts/exhaustive_kcc.plt.
%
% Run from the repo root (tests/test_prolog_exhaustive.py does this):
%   swipl -q -g "consult('src/rules/kcc_psl.pl'),consult('tests/prolog/exhaustive_kcc.plt'),run_tests" -t "halt(0)"
% `-l`/`-s` are not used: on SWI-Prolog 9 they load the files into the wrong module.
%
% Checks, for EVERY combination: controlling_clause/3 has exactly one solution (total and
% deterministic), and unlawful_denial/2 implies the bank denied and the lawful outcome is
% not 'deny'. It is verification by exhaustion over this finite abstraction, not a proof
% about the whole input space. 537,600 cases; clauses COLL-10, MH-ADV and the registry-gap
% clause are not reached by it.
%
% With the flag kisancert_reduced_grid set, a small grid is used instead. The test suite
% uses it to show the check fails when a rule is broken, without paying for the full run.
:- use_module(library(plunit)).
:- use_module(library(aggregate)).

:- if(current_prolog_flag(kisancert_reduced_grid, true)).
dom(occupation,   [farmer]).
dom(category,     [owner_cultivator, tenant_farmer]).
dom(activity,     [crop_production]).
dom(landholding,  [0.0, 4.9423]).
dom(loan,         [100000, 300001]).
dom(credit,       [599, 600]).
dom(prior,        [0, 1]).
dom(dti,          [0.6, 0.61]).
dom(bank,         [approve, deny_landholding]).
dom(state,        ['Karnataka']).
dom(collateral,   [0]).
dom(date,         ['2026-09-01']).
:- else.
dom(occupation,   [farmer, salaried]).
dom(category,     [owner_cultivator, tenant_farmer, oral_lessee, share_cropper, shg_member, jlg_member, other]).
dom(activity,     [crop_production, fisheries, non_farm]).
dom(landholding,  [0.0, 2.4710, 2.4712, 4.9423]).           % both sides of 1 ha and 2 ha in acres
dom(loan,         [100000, 200001, 250001, 300000, 300001]). % both sides of the Rs 2L / 2.5L / 3L thresholds
dom(credit,       [599, 600]).
dom(prior,        [0, 1]).
dom(dti,          [0.6, 0.61]).                              % either side of the 0.60 ceiling
dom(bank,         [approve, deny_credit_score, deny_landholding, deny_other]).
dom(state,        ['Karnataka', 'Bihar']).
dom(collateral,   [0, 1]).
dom(date,         ['2019-02-07', '2024-12-31', '2025-04-01', '2026-09-01', '2027-01-01']).
:- endif.

facts_pred([occupation, farmer_category, kcc_registered, crop, activity, landholding, loan_amount, credit_score,
            prior_default, dti, bank_decision, deny_driver, collateral_demanded, rate_charged, repaid_on_time,
            state, decision_date]).

clear :- facts_pred(Ps), forall(member(P, Ps), retractall_(P)).
retractall_(P) :- functor(H, P, 2), retractall(H).

load(Occ, Cat, Act, Land, Loan, Cr, Pr, Dti, Bank, St, Col, Dt) :-
    assertz(occupation(app, Occ)), assertz(farmer_category(app, Cat)), assertz(kcc_registered(app, 1)),
    assertz(crop(app, paddy)), assertz(activity(app, Act)), assertz(landholding(app, Land)),
    assertz(loan_amount(app, Loan)), assertz(credit_score(app, Cr)), assertz(prior_default(app, Pr)),
    assertz(dti(app, Dti)), assertz(collateral_demanded(app, Col)), assertz(rate_charged(app, 9.0)),
    assertz(repaid_on_time(app, 1)), assertz(state(app, St)), assertz(decision_date(app, Dt)),
    ( Bank == approve -> assertz(bank_decision(app, approve))
    ; assertz(bank_decision(app, deny)),
      ( Bank == deny_credit_score -> assertz(deny_driver(app, credit_score))
      ; Bank == deny_landholding  -> assertz(deny_driver(app, landholding))
      ; assertz(deny_driver(app, gibberish)) ) ).

:- dynamic counter/2, bad/2.

check_case(Args) :-
    Args = [Occ, Cat, Act, Land, Loan, Cr, Pr, Dti, Bank, St, Col, Dt],
    clear, load(Occ, Cat, Act, Land, Loan, Cr, Pr, Dti, Bank, St, Col, Dt),
    findall(D-C, controlling_clause(app, D, C), L),
    ( L = [_-Clause] -> bump(clause(Clause))
    ; assertz(bad(not_exactly_one(L), Args)) ),
    ( unlawful_denial(app, _) ->
        ( Bank \== approve, L = [Lawful-_], Lawful \== deny -> true
        ; assertz(bad(unlawful_denial_inconsistent, Args)) )
    ; true ),
    bump(cases).

bump(K) :- ( retract(counter(K, N)) -> N1 is N + 1 ; N1 = 1 ), assertz(counter(K, N1)).

run_grid(Bad) :-
    retractall(counter(_, _)), retractall(bad(_, _)),
    forall(( dom(occupation, Os), member(O, Os), dom(category, Cs), member(C, Cs), dom(activity, As), member(A, As),
             dom(landholding, Ls), member(L, Ls), dom(loan, Ms), member(M, Ms), dom(credit, Rs), member(R, Rs),
             dom(prior, Ps), member(P, Ps), dom(dti, Ds), member(D, Ds), dom(bank, Bs), member(B, Bs),
             dom(state, Ss), member(S, Ss), dom(collateral, Ks), member(K, Ks), dom(date, Ts), member(T, Ts) ),
           check_case([O, C, A, L, M, R, P, D, B, S, K, T])),
    counter(cases, N), format("cases checked: ~d~n", [N]),
    findall(Cl-Cnt, counter(clause(Cl), Cnt), Reach), msort(Reach, Sorted),
    forall(member(Cl-Cnt, Sorted), format("  reached ~w: ~d~n", [Cl, Cnt])),
    aggregate_all(count, bad(_, _), Bad),
    ( Bad > 0 -> forall(limit(3, bad(W, Args)), format("VIOLATION: ~w ~w~n", [W, Args])) ; true ).

:- begin_tests(exhaustive_boundary_grid, [cleanup(clear)]).

test(controlling_clause_total_deterministic_and_gate_consistent, [true(Bad == 0)]) :-
    run_grid(Bad).

:- end_tests(exhaustive_boundary_grid).

%  The grid's summary is printed from inside the test body above, and SWI-Prolog 10's
%  plunit captures the output of a test that passes, so on 10.x nothing reaches stdout.
%  The counters survive the run, so the same summary is printed here, after run_tests,
%  where nothing captures it. On 9.x the test body prints it too and this is a second
%  copy of the same lines.
grid_report :-
    ( counter(cases, N) -> true ; N = 0 ),
    format("cases checked: ~d~n", [N]),
    findall(Cl-Cnt, counter(clause(Cl), Cnt), Reach), msort(Reach, Sorted),
    forall(member(Cl-Cnt, Sorted), format("  reached ~w: ~d~n", [Cl, Cnt])).
