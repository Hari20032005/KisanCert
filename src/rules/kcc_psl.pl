% KisanCert -- RBI Kisan Credit Card / Priority Sector Lending rule base
% =========================================================================
% Entitlement rules for Indian agricultural credit, encoded as executable
% predicates. Every clause identifier resolves to a real RBI instrument via
% instrument/4 below, so a certificate can cite the actual circular a farmer
% or a grievance officer can look up.
%
% Source instruments (verified):
%   [KCC-MC]   Master Circular - Kisan Credit Card (KCC) Scheme,
%              FIDD.CO.FSD.BC.No.6/05.05.010/2018-19, dated 04-07-2018.
%   [COLL-24]  Credit Flow to Agriculture - Collateral free agricultural loans,
%              RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25,
%              dated 06-12-2024, effective 01-01-2025. Raises the collateral
%              free ceiling from Rs 1,60,000 to Rs 2,00,000 per borrower.
%   [PSL-25]   Reserve Bank of India (Priority Sector Lending - Targets and
%              Classification) Directions, 2025, issued 24-03-2025, effective
%              01-04-2025 (supersedes FIDD.CO.Plan.BC.5/04.09.01/2020-21).
%   [MISS-25]  Modified Interest Subvention Scheme for short term loans through
%              KCC, FY 2025-26. Concessional rate 7% up to Rs 3,00,000;
%              1.5% interest subvention to lenders; 3% Prompt Repayment
%              Incentive, giving an effective 4% to the farmer. Loans taken
%              exclusively for animal husbandry or fisheries carry the benefit
%              up to Rs 2,00,000.
%   [KA-ADV]   Karnataka state advisory instructing banks not to apply credit
%              scores to farm loan decisions. State advisory, not an RBI
%              direction: lower legal weight, applied only as a state overlay.
%
% Facts are asserted per application by engine.py and retracted afterwards.

:- dynamic(occupation/2).
:- dynamic(farmer_category/2).
:- dynamic(kcc_registered/2).
:- dynamic(crop/2).
:- dynamic(activity/2).
:- dynamic(landholding/2).
:- dynamic(loan_amount/2).
:- dynamic(credit_score/2).
:- dynamic(prior_default/2).
:- dynamic(dti/2).
:- dynamic(bank_decision/2).
:- dynamic(deny_driver/2).
:- dynamic(collateral_demanded/2).
:- dynamic(rate_charged/2).
:- dynamic(repaid_on_time/2).
:- dynamic(state/2).

% ---- Instrument registry -------------------------------------------------
% instrument(Tag, Citation, Date, LegalWeight)
instrument('KCC-MC',
           'Master Circular - Kisan Credit Card (KCC) Scheme, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19',
           '2018-07-04', binding).
instrument('COLL-24',
           'Collateral free agricultural loans, RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25',
           '2024-12-06', binding).
instrument('PSL-25',
           'RBI (Priority Sector Lending - Targets and Classification) Directions, 2025',
           '2025-03-24', binding).
instrument('MISS-25',
           'Modified Interest Subvention Scheme for KCC short term loans, FY 2025-26',
           '2025-04-01', binding).
instrument('KA-ADV',
           'Karnataka State advisory to banks on non-use of credit scores for farm loans',
           '2021-01-01', state_advisory).

% clause_instrument(ClauseId, InstrumentTag)
clause_instrument('KCC-MC/eligibility/3.1',        'KCC-MC').
clause_instrument('COLL-24/collateral-free-limit', 'COLL-24').
clause_instrument('COLL-24/collateral-demand',     'COLL-24').
clause_instrument('PSL-25/agriculture/entitlement','PSL-25').
clause_instrument('PSL-25/repayment-capacity',     'PSL-25').
clause_instrument('MISS-25/subvention-rate',       'MISS-25').
clause_instrument('MISS-25/rate-overcharge',       'MISS-25').
clause_instrument('KA-ADV/no-credit-score-denial', 'KA-ADV').
clause_instrument('RETAIL/creditworthiness',       'PSL-25').

clause_citation(ClauseId, Citation, Date, Weight) :-
    clause_instrument(ClauseId, Tag),
    instrument(Tag, Citation, Date, Weight).

% ---- Regulatory constants ------------------------------------------------
collateral_free_ceiling(200000).        % [COLL-24] eff. 01-01-2025
miss_ceiling(300000).                   % [MISS-25] FY 2025-26 general ceiling
miss_allied_ceiling(200000).            % [MISS-25] animal husbandry / fisheries
miss_concessional_rate(7).              % [MISS-25] rate to the farmer
miss_prompt_repayment_incentive(3).     % [MISS-25] PRI on timely repayment
psl_small_marginal_landholding(2.0).    % acres, small & marginal farmer proxy

% ---- Eligible farmer categories [KCC-MC para 3, eligibility] -------------
% The KCC Master Circular covers owner cultivators and, importantly, farmers
% without title: tenant farmers, oral lessees, share croppers, and members of
% SHGs or JLGs. Lack of land title is therefore not a lawful ground to refuse.
eligible_category(owner_cultivator).
eligible_category(tenant_farmer).
eligible_category(oral_lessee).
eligible_category(share_cropper).
eligible_category(shg_member).
eligible_category(jlg_member).

landless_category(tenant_farmer).
landless_category(oral_lessee).
landless_category(share_cropper).

kcc_eligible(F) :-
    occupation(F, farmer),
    farmer_category(F, C),
    eligible_category(C).

% ---- Priority sector entitlement [PSL-25] --------------------------------
psl_agriculture_activity(crop_production).
psl_agriculture_activity(animal_husbandry).
psl_agriculture_activity(fisheries).
psl_agriculture_activity(allied).

psl_entitled(F) :-
    kcc_eligible(F),
    kcc_registered(F, 1),
    activity(F, A), psl_agriculture_activity(A),
    loan_amount(F, Amt), miss_ceiling(Ceil), Amt =< Ceil.

small_or_marginal_farmer(F) :-
    landholding(F, H), psl_small_marginal_landholding(Max), H =< Max.
small_or_marginal_farmer(F) :-
    farmer_category(F, C), landless_category(C).

% ---- Collateral norms [COLL-24] -----------------------------------------
collateral_free(F) :-
    loan_amount(F, Amt), collateral_free_ceiling(Ceil), Amt =< Ceil.

% ---- Interest subvention [MISS-25] --------------------------------------
applicable_miss_ceiling(F, Ceil) :-
    activity(F, A), (A == animal_husbandry ; A == fisheries), !,
    miss_allied_ceiling(Ceil).
applicable_miss_ceiling(_, Ceil) :- miss_ceiling(Ceil).

subvention_eligible(F) :-
    psl_entitled(F),
    loan_amount(F, Amt),
    applicable_miss_ceiling(F, Ceil),
    Amt =< Ceil.

% Effective rate: 7% concessional, less the 3% PRI when repayment is timely.
effective_rate(F, Rate) :-
    subvention_eligible(F),
    repaid_on_time(F, 1), !,
    miss_concessional_rate(R), miss_prompt_repayment_incentive(P),
    Rate is R - P.
effective_rate(F, Rate) :-
    subvention_eligible(F),
    miss_concessional_rate(Rate).

% ---- Prudential grounds that lawfully justify a denial [PSL-25] ---------
bad_repayment_capacity(F) :- prior_default(F, 1).
bad_repayment_capacity(F) :- dti(F, R), R > 0.60.

% ---- Violations ----------------------------------------------------------
% violation(F, ClauseId, Description). Several may hold at once, which is why
% this is kept separate from the single controlling clause.

% V1. A collateral demand below the statutory ceiling.
violation(F, 'COLL-24/collateral-demand',
          'Collateral demanded on a loan at or below the Rs 2,00,000 collateral-free ceiling') :-
    collateral_free(F),
    kcc_eligible(F),
    collateral_demanded(F, 1).

% V2. Denial of an entitled farmer on a credit-score ground.
violation(F, 'KA-ADV/no-credit-score-denial',
          'Entitled farmer denied on a credit-score ground contrary to state advisory') :-
    psl_entitled(F),
    bank_decision(F, deny),
    deny_driver(F, credit_score),
    \+ bad_repayment_capacity(F).

% V3. Denial of an entitled farmer on absence of land title, where the KCC
%     Master Circular expressly covers tenant farmers and oral lessees.
violation(F, 'KCC-MC/eligibility/3.1',
          'Entitled farmer without land title denied, contrary to KCC eligibility norms') :-
    psl_entitled(F),
    farmer_category(F, C), landless_category(C),
    bank_decision(F, deny),
    deny_driver(F, landholding),
    \+ bad_repayment_capacity(F).

% V4. Interest charged above the subvented rate.
violation(F, 'MISS-25/rate-overcharge',
          'Interest charged above the MISS concessional rate for a subvention-eligible loan') :-
    subvention_eligible(F),
    rate_charged(F, R),
    miss_concessional_rate(Max),
    R > Max.

% ---- Controlling clause --------------------------------------------------
% When several violations hold at once, the one that concerns the decision under
% audit controls. A denial is governed by the violation that makes the denial
% unlawful; a pricing breach is still reported in violations/3 but does not
% displace the ground of the refusal.
decision_blocking_violation('KA-ADV/no-credit-score-denial').
decision_blocking_violation('KCC-MC/eligibility/3.1').
decision_blocking_violation('COLL-24/collateral-demand').

% Priority order: a genuine prudential ground first, then the entitlement
% protections, then ordinary creditworthiness.
controlling_clause(F, deny, 'PSL-25/repayment-capacity') :-
    bad_repayment_capacity(F), !.

controlling_clause(F, mandatory_review, Clause) :-
    bank_decision(F, deny),
    violation(F, Clause, _),
    decision_blocking_violation(Clause), !.

controlling_clause(F, mandatory_review, Clause) :-
    bank_decision(F, deny),
    violation(F, Clause, _), !.

controlling_clause(F, approve, 'PSL-25/agriculture/entitlement') :-
    psl_entitled(F), !.

controlling_clause(F, deny, 'RETAIL/creditworthiness') :-
    \+ psl_entitled(F),
    credit_score(F, S), S < 600, !.

controlling_clause(F, approve, 'RETAIL/creditworthiness') :-
    \+ psl_entitled(F), !.

% ---- Central vs state conflict resolution -------------------------------
% A binding RBI direction outranks a state advisory. Where the controlling
% clause rests only on a state advisory, the outcome is reported as such so a
% reviewer can see the weaker legal footing.
clause_weight(ClauseId, Weight) :- clause_citation(ClauseId, _, _, Weight).

resolved_authority(F, Clause, binding) :-
    controlling_clause(F, _, Clause), clause_weight(Clause, binding), !.
resolved_authority(F, Clause, state_advisory) :-
    controlling_clause(F, _, Clause), clause_weight(Clause, state_advisory), !.
resolved_authority(_, unknown, none).

% ---- Unlawful denial flag (drives the gate) -----------------------------
unlawful_denial(F, Clause) :-
    bank_decision(F, deny),
    controlling_clause(F, Lawful, Clause),
    Lawful \== deny.

% ---- Explanation atoms ---------------------------------------------------
because(F, kcc_eligible)            :- kcc_eligible(F).
because(F, psl_entitled)            :- psl_entitled(F).
because(F, collateral_free)         :- collateral_free(F).
because(F, subvention_eligible)     :- subvention_eligible(F).
because(F, small_or_marginal)       :- small_or_marginal_farmer(F).
because(F, bad_repayment_capacity)  :- bad_repayment_capacity(F).
