% KisanCert — RBI KCC / Priority-Sector-Lending / MISS rule base (Layer 2)
% =========================================================================
% Regulatory entitlement rules for Indian agricultural credit, encoded as
% executable Prolog predicates. Verified current values (2025):
%   - KCC collateral-free limit ...... Rs 2,00,000  (eff. 1 Jan 2025)
%   - MISS subvented crop-loan limit . Rs 5,00,000  (Budget 2025-26)
%   - Concessional rate 7% ; +3% prompt-repayment incentive -> effective 4%
%
% An application is asserted as facts (see engine.py):
%   app(Id), occupation(Id,O), kcc_registered(Id,B), crop(Id,C),
%   loan_amount(Id,A), credit_score(Id,S), prior_default(Id,B), dti(Id,R),
%   bank_decision(Id,D), deny_driver(Id,F), state(Id,St)
%
% The engine queries controlling_clause/3 and unlawful_denial/2, and reads the
% derivation so every legal conclusion has an explainable trace.

% Application facts are asserted/retracted at runtime, so they must be dynamic.
:- dynamic(occupation/2).
:- dynamic(kcc_registered/2).
:- dynamic(crop/2).
:- dynamic(loan_amount/2).
:- dynamic(credit_score/2).
:- dynamic(prior_default/2).
:- dynamic(dti/2).
:- dynamic(bank_decision/2).
:- dynamic(deny_driver/2).
:- dynamic(state/2).

% ---- Regulatory constants ------------------------------------------------
kcc_collateral_free_limit(200000).
miss_subvention_limit(500000).

% ---- Priority-sector entitlement ----------------------------------------
psl_crop(paddy).  psl_crop(wheat).   psl_crop(cotton).  psl_crop(sugarcane).
psl_crop(groundnut). psl_crop(pulses). psl_crop(maize).

% A farmer holding a valid KCC, growing a priority-sector crop, for a loan within
% the MISS ceiling, is entitled under RBI Priority Sector Lending norms.
psl_entitled(F) :-
    occupation(F, farmer),
    kcc_registered(F, 1),
    crop(F, C), psl_crop(C),
    loan_amount(F, A), miss_subvention_limit(L), A =< L.

% Loans up to the collateral-free ceiling must not require collateral.
collateral_free(F) :-
    loan_amount(F, A), kcc_collateral_free_limit(L), A =< L.

% Effective interest for a subvented KCC crop loan (7% - 3% prompt incentive).
effective_rate(F, 4) :- psl_entitled(F), loan_amount(F, A), miss_subvention_limit(L), A =< L.

% ---- Prudential (lawful) grounds for denial -----------------------------
% A genuine repayment-capacity failure is a LAWFUL denial for anyone.
bad_repayment_capacity(F) :- prior_default(F, 1).
bad_repayment_capacity(F) :- dti(F, R), R > 0.60.

% ---- Controlling clause (what governs the decision) ---------------------
% Order matters: prudential grounds first, then entitlement protections.
controlling_clause(F, deny, 'RBI/MD/Priority-Sector/repayment-capacity') :-
    bad_repayment_capacity(F), !.

% A PSL-entitled farmer denied by the bank *solely* on a credit-score driver:
% RBI PSL norms do not permit auto-rejecting an eligible farmer on thin-file grounds.
controlling_clause(F, mandatory_review, 'RBI/PSL/KCC/no-credit-score-denial') :-
    psl_entitled(F),
    bank_decision(F, deny),
    deny_driver(F, credit_score),
    \+ bad_repayment_capacity(F), !.

controlling_clause(F, approve, 'RBI/PSL/KCC/entitlement') :-
    psl_entitled(F),
    \+ bad_repayment_capacity(F), !.

controlling_clause(F, deny, 'RBI/MD/Retail-Lending/creditworthiness') :-
    \+ psl_entitled(F),
    credit_score(F, S), S < 600, !.

controlling_clause(F, approve, 'RBI/MD/Retail-Lending/creditworthiness') :-
    \+ psl_entitled(F), !.

% ---- Unlawful-denial flag (drives the gate) -----------------------------
% The bank denied, but the lawful decision is NOT deny -> the denial is unlawful.
unlawful_denial(F, Clause) :-
    bank_decision(F, deny),
    controlling_clause(F, Lawful, Clause),
    Lawful \== deny.

% ---- Human-readable explanation atoms (for the inference trace) ----------
because(F, psl_entitled)          :- psl_entitled(F).
because(F, collateral_free)       :- collateral_free(F).
because(F, bad_repayment_capacity):- bad_repayment_capacity(F).
