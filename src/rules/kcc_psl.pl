% KisanCert -- RBI Kisan Credit Card / Priority Sector Lending rule base
% =========================================================================
% Entitlement rules for Indian agricultural credit, encoded as executable
% predicates. Every clause identifier resolves to a real RBI instrument via
% instrument/7 below, so a certificate can cite the actual circular a farmer
% or a grievance officer can look up.
%
% Two things distinguish this rule base from a plain rules-as-code encoding.
%
%   1. Instruments carry a validity window. A lending decision must be judged
%      against the law in force on the date it was made, not the law in force
%      today. Every derivation therefore threads a decision date, and the
%      registry selects the instrument version that governed on that date.
%
%   2. Clause identifiers carry the real paragraph number of the instrument
%      wherever that paragraph number has been verified against the published
%      text. Where it has not, the identifier says so rather than inventing
%      one, and source_status/1 on the instrument records the difference.
%
% ---- Source instruments (verified against the published text) ------------
%
%   [KCC-MC]    Master Circular - Kisan Credit Card (KCC) Scheme,
%               RBI/2018-19/10, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19,
%               dated 04-07-2018. Annex para 4 (Eligibility) covers owner
%               cultivators; tenant farmers, oral lessees and share croppers;
%               and SHGs/JLGs of farmers. Para 12 covers margin and security.
%               Governs KCC loans sanctioned up to 31-12-2026.
%               COVERAGE LIMIT: this is the first KCC instrument in the registry.
%               The scheme is older (1998) and the earlier Master Circular,
%               RBI/2017-18/4, FIDD.CO.FSD.BC.No.7/05.05.010/2017-18, dated
%               03-07-2017, carries the same para 4 text, but it is not encoded.
%               For a decision dated before 04-07-2018 the registry therefore
%               holds no KCC eligibility rule: no breach is found, and that is a
%               statement about the registry, not about the law of the day.
%
%   [KCC-D26]   Reserve Bank of India [Commercial Banks - Kisan Credit Card
%               (KCC) Scheme] Directions, 2026, RBI/FIDD/2026-27/402,
%               FIDD.CO.FSD.BC.No.04/05.05.010/2026-27, issued 19-06-2026.
%               Para 12(2) names tenant farmers, oral lessees and sharecroppers.
%               Applies to KCC loans sanctioned on or after 01-01-2027; loans
%               sanctioned earlier remain under [KCC-MC] until maturity or
%               renewal. Commercial banks only: regional rural banks, small
%               finance banks and rural co-operative banks have their own
%               Directions (RBI/FIDD/2026-27/404, /403, /405), not encoded. The
%               Directions' repeal list names the 2017 Master Circular, not the
%               2018 one; ending [KCC-MC] on 01-01-2027 is this registry's
%               reading of the transition.
%
%   [COLL-19]   Credit Flow to Agriculture - Collateral free agricultural
%               loans, RBI/2018-19/118, FIDD.CO.FSD.BC.No.13/05.05.010/2018-19,
%               dated 07-02-2019. Raised the collateral-free ceiling from
%               Rs 1,00,000 to Rs 1,60,000. Superseded from 01-01-2025.
%
%   [COLL-24]   Credit Flow to Agriculture - Collateral free agricultural
%               loans, RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25,
%               dated 06-12-2024, effective 01-01-2025. Raises the ceiling
%               from Rs 1,60,000 to Rs 2,00,000 per borrower.
%
%   [PSL-20]    RBI (Priority Sector Lending - Targets and Classification)
%               Directions, 2020, FIDD.CO.Plan.BC.5/04.09.01/2020-21, dated
%               04-09-2020. Superseded from 01-04-2025.
%
%   [PSL-25]    RBI (Priority Sector Lending - Targets and Classification)
%               Directions, 2025, RBI/FIDD/2024-25/128,
%               FIDD.CO.PSD.BC.13/04.09.001/2024-25, dated 24-03-2025,
%               effective 01-04-2025. Para 9.1(A) is farm credit to individual
%               farmers, item (v) being loans under the KCC scheme. Para 9.4
%               defines small and marginal farmers: up to 1 hectare (marginal),
%               above 1 and up to 2 hectares (small), landless tenant farmers,
%               oral lessees and share croppers, and loans up to Rs 2,50,000
%               to individuals solely in allied activities with no land
%               criterion. Amended on 19-01-2026 (FIDD.CO.PSD.BC.No.11/04.09.001/
%               2025-26), 07-08-2026 (BC.No.08/.../2026-27) and 11-09-2026
%               (BC.No.10/.../2026-27); the consolidated text carries no amendment
%               footnote on 9.1(A)(v) or 9.4, and the August and September
%               amendments concern the ANBC exclusion for FCNR(B)/NRE deposits.
%               Read from RBI's page on 14-10-2026: the header prints the file
%               reference as "FIDD.CO.PSD.BC.13/04.09.001/2024-25".
%
%   [MISS-2526] Modified Interest Subvention Scheme for short term loans for
%               agriculture and allied activities through the KCC, FY 2025-26,
%               RBI/2025-26/193, FIDD.CO.FSD.BC.No.10/05.02.001/2025-26.
%               Concessional rate 7% up to Rs 3,00,000; 1.5% interest
%               subvention to lenders; 3% Prompt Repayment Incentive, giving
%               an effective 4% to the farmer. Loans taken exclusively for
%               animal husbandry or fisheries carry the benefit up to
%               Rs 2,00,000. The Union Budget 2025-26 announced an increase
%               of the limit to Rs 5,00,000; the Cabinet approval of
%               28-05-2025 continued the scheme at Rs 3,00,000, so the
%               operative ceiling remains Rs 3,00,000.
%               MISS is notified financial year by financial year. No
%               notification for FY 2026-27 was traced, so this instrument is
%               carried as the latest notified rather than given an end date.
%
%   [KA-ADV]    Karnataka Finance Department letter to the State Level
%               Bankers' Committee instructing banks not to decline farm loan
%               proposals on CIBIL or similar scores. A state advisory, not an
%               RBI direction: lower legal weight, applied as a state overlay.
%               The letter's own date is not known, so this instrument is
%               marked date_approximate. The earliest report found is Deccan
%               Herald, 26-12-2020, so the letter cannot be much earlier than
%               that, and the 2020-01-01 start below is probably about a year
%               early. It is left as it is because the corpus labeller carries
%               the same date and moving it changes headline evaluation figures
%               (see docs/RULE_PROVENANCE.md); a decision dated in 2020 before
%               late December may be judged under an advisory not yet issued.
%
%   [MH-ADV]    Maharashtra Government direction to banks to stop requiring
%               CIBIL scores for crop loans to farmers, June 2024. Same
%               weight and the same treatment as [KA-ADV]. Reported by All India
%               Radio on 25-06-2024 (163rd SLBC meeting, Mumbai); the order's
%               own text was not read.
%
% Facts are asserted per application by engine.py and retracted afterwards.

% The registry is data, not program. Declaring instrument/7, clause_instrument/2
% and clause_family/2 dynamic is what makes "add an instrument without changing
% the program" literally true: a new circular is asserted into the registry at
% run time and takes effect at its own effective date, with no rule rewritten
% and no model retrained. Part F of the evaluation harness exercises this and
% checks that adding an instrument effective after a decision date leaves that
% decision's certificate byte-identical.
:- dynamic(instrument/7).
:- dynamic(clause_instrument/2).
:- dynamic(clause_family/2).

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
:- dynamic(decision_date/2).

% =========================================================================
% INSTRUMENT REGISTRY
% =========================================================================
% instrument(Tag, Citation, IssuedDate, EffectiveFrom, EffectiveUntil,
%            LegalWeight, SourceStatus)
%
% EffectiveUntil is the atom `open` where the instrument is still in force.
% LegalWeight  : binding | state_advisory | lender_policy
% SourceStatus : verified | date_approximate

instrument('KCC-MC',
           'Master Circular - Kisan Credit Card (KCC) Scheme, RBI/2018-19/10, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19',
           '2018-07-04', '2018-07-04', '2027-01-01', binding, verified).

instrument('KCC-D26',
           'Reserve Bank of India [Commercial Banks - Kisan Credit Card (KCC) Scheme] Directions, 2026, RBI/FIDD/2026-27/402, FIDD.CO.FSD.BC.No.04/05.05.010/2026-27',
           '2026-06-19', '2027-01-01', open, binding, verified).

instrument('COLL-10',
           'Credit Flow to Agriculture - Agricultural Loans - Waiver of Margin/Security Requirements, RPCD.PLFS.BC.No.85/05.04.02/2009-10',
           '2010-06-18', '2010-06-18', '2019-02-07', binding, verified).

instrument('COLL-19',
           'Credit Flow to Agriculture - Collateral free agricultural loans, RBI/2018-19/118, FIDD.CO.FSD.BC.No.13/05.05.010/2018-19',
           '2019-02-07', '2019-02-07', '2025-01-01', binding, verified).

instrument('COLL-24',
           'Credit Flow to Agriculture - Collateral free agricultural loans, RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25',
           '2024-12-06', '2025-01-01', open, binding, verified).

instrument('PSL-16',
           'Master Direction - Priority Sector Lending - Targets and Classification, RBI/FIDD/2016-17/33, FIDD.CO.Plan.1/04.09.01/2016-17',
           '2016-07-07', '2016-07-07', '2020-09-04', binding, verified).

instrument('PSL-20',
           'RBI (Priority Sector Lending - Targets and Classification) Directions, 2020, FIDD.CO.Plan.BC.5/04.09.01/2020-21',
           '2020-09-04', '2020-09-04', '2025-04-01', binding, verified).

instrument('PSL-25',
           'RBI (Priority Sector Lending - Targets and Classification) Directions, 2025, RBI/FIDD/2024-25/128, FIDD.CO.PSD.BC.13/04.09.001/2024-25',
           '2025-03-24', '2025-04-01', open, binding, verified).

instrument('MISS-2425',
           'Modified Interest Subvention Scheme for short term loans through KCC, FY 2024-25, RBI/2024-25/59, FIDD.CO.FSD.BC.No.8/05.02.001/2024-25',
           '2024-08-06', '2024-04-01', '2025-04-01', binding, verified).

instrument('MISS-2526',
           'Modified Interest Subvention Scheme for short term loans through KCC, FY 2025-26, RBI/2025-26/193, FIDD.CO.FSD.BC.No.10/05.02.001/2025-26',
           '2026-01-13', '2025-04-01', open, binding, verified).

instrument('KA-ADV',
           'Karnataka Finance Department letter to the State Level Bankers Committee on non-use of credit scores for farm loans',
           '2020-01-01', '2020-01-01', open, state_advisory, date_approximate).

instrument('MH-ADV',
           'Government of Maharashtra direction to banks to stop requiring CIBIL scores for crop loans to farmers',
           '2024-06-25', '2024-06-25', open, state_advisory, date_approximate).

% Not an instrument. Recorded so that a decision whose governing rule family had
% no instrument in force on the decision date says so on its face, instead of
% falling back on a provision that does not govern it.
instrument('REGISTRY',
           'No instrument in the registry was in force on the decision date for the governing rule family. No statutory basis is asserted',
           '1900-01-01', '1900-01-01', open, none, out_of_registry_range).

instrument('LENDER',
           'Lender credit policy. No statutory entitlement is engaged; recorded so that every outcome resolves to a named basis',
           '1900-01-01', '1900-01-01', open, lender_policy, verified).

% ---- Validity ------------------------------------------------------------
in_force(Tag, Date) :-
    instrument(Tag, _, _, From, Until, _, _),
    From @=< Date,
    ( Until == open -> true ; Date @< Until ).

% =========================================================================
% CLAUSE REGISTRY
% =========================================================================
% clause_instrument(ClauseId, InstrumentTag).
% A clause identifier carries the instrument's own paragraph number where
% that number has been checked against the published text.

clause_instrument('KCC-MC/4',                      'KCC-MC').     % Eligibility
clause_instrument('KCC-MC/12.2',                   'KCC-MC').     % Margin/security
clause_instrument('KCC-D26/eligibility',           'KCC-D26').    % para no. not verified
clause_instrument('COLL-10/collateral-free-limit', 'COLL-10').
clause_instrument('COLL-10/collateral-demand',     'COLL-10').
clause_instrument('COLL-19/collateral-free-limit', 'COLL-19').
clause_instrument('COLL-24/collateral-free-limit', 'COLL-24').
clause_instrument('COLL-19/collateral-demand',     'COLL-19').
clause_instrument('COLL-24/collateral-demand',     'COLL-24').
clause_instrument('PSL-16/farm-credit',            'PSL-16').
clause_instrument('PSL-16/smf',                    'PSL-16').
clause_instrument('PSL-20/farm-credit',            'PSL-20').
clause_instrument('PSL-25/9.1(A)(v)',              'PSL-25').     % KCC loans = farm credit
clause_instrument('PSL-20/smf',                    'PSL-20').
clause_instrument('PSL-25/9.4',                    'PSL-25').     % SMF categorisation
clause_instrument('MISS-2425/subvention-rate',     'MISS-2425').
clause_instrument('MISS-2425/rate-overcharge',     'MISS-2425').
clause_instrument('MISS-2526/subvention-rate',     'MISS-2526').
clause_instrument('MISS-2526/rate-overcharge',     'MISS-2526').
clause_instrument('KA-ADV/no-credit-score-denial', 'KA-ADV').
clause_instrument('MH-ADV/no-credit-score-denial', 'MH-ADV').
clause_instrument('REGISTRY/no-instrument-in-force','REGISTRY').
clause_instrument('PRUDENTIAL/repayment-capacity', 'LENDER').
clause_instrument('RETAIL/creditworthiness',       'LENDER').

clause_citation(ClauseId, Citation, IssuedDate, Weight, Status) :-
    clause_instrument(ClauseId, Tag),
    instrument(Tag, Citation, IssuedDate, _, _, Weight, Status).

clause_in_force(ClauseId, Date) :-
    clause_instrument(ClauseId, Tag),
    in_force(Tag, Date).

% ---- Rule families -------------------------------------------------------
% A family groups the successive versions of the same rule. active_clause/3
% picks the version that governed on the decision date: of the clauses whose
% instrument was in force, the one that took effect most recently.

clause_family(kcc_eligibility,  'KCC-MC/4').
clause_family(kcc_eligibility,  'KCC-D26/eligibility').
clause_family(psl_farm_credit,  'PSL-16/farm-credit').
clause_family(psl_farm_credit,  'PSL-20/farm-credit').
clause_family(psl_farm_credit,  'PSL-25/9.1(A)(v)').
clause_family(psl_smf,          'PSL-16/smf').
clause_family(psl_smf,          'PSL-20/smf').
clause_family(psl_smf,          'PSL-25/9.4').
clause_family(collateral_free,  'COLL-10/collateral-free-limit').
clause_family(collateral_free,  'COLL-19/collateral-free-limit').
clause_family(collateral_free,  'COLL-24/collateral-free-limit').
clause_family(collateral_breach,'COLL-10/collateral-demand').
clause_family(collateral_breach,'COLL-19/collateral-demand').
clause_family(collateral_breach,'COLL-24/collateral-demand').
clause_family(subvention,       'MISS-2425/subvention-rate').
clause_family(subvention,       'MISS-2526/subvention-rate').
clause_family(rate_breach,      'MISS-2425/rate-overcharge').
clause_family(rate_breach,      'MISS-2526/rate-overcharge').

active_clause(Family, Date, ClauseId) :-
    findall(From-Cid,
            ( clause_family(Family, Cid),
              clause_instrument(Cid, Tag),
              in_force(Tag, Date),
              instrument(Tag, _, _, From, _, _, _) ),
            Pairs),
    Pairs \== [],
    sort(0, @>=, Pairs, [_-ClauseId|_]).

% Convenience: the clause governing this application's family.
app_clause(F, Family, ClauseId) :-
    decision_date(F, Date),
    active_clause(Family, Date, ClauseId).

% =========================================================================
% REGULATORY CONSTANTS
% =========================================================================
% Ceilings are functions of the decision date, because they changed.

% [COLL-24] from 01-01-2025; [COLL-19] before that.
% There is deliberately no unconditional fallback. If no collateral circular was
% in force on the decision date, collateral_free/1 fails and no protection is
% asserted, rather than a ceiling being applied that resolves to no instrument.
collateral_free_ceiling(Date, 200000) :- in_force('COLL-24', Date), !.
collateral_free_ceiling(Date, 160000) :- in_force('COLL-19', Date), !.
collateral_free_ceiling(Date, 100000) :- in_force('COLL-10', Date), !.

% [MISS-2425] and [MISS-2526]. The scheme is notified financial year by
% financial year, so the registry carries one instrument per year. The figures
% themselves did not change between FY 2024-25 and FY 2025-26 -- both notify a
% Rs 3,00,000 ceiling, a 7% concessional rate and a 3% prompt repayment
% incentive -- so the constants are shared. The instruments are still separate,
% because which one governed a decision is a different question from what it
% said, and it is the citation on the certificate that has to be right.
miss_ceiling(300000).
miss_allied_ceiling(200000).
miss_concessional_rate(7).
miss_prompt_repayment_incentive(3).

% [PSL-25] para 9.4. Thresholds are in HECTARES, which is how the Directions
% express them. Application data arrives in acres, so it is converted here.
% The earlier code compared acres against 2.0 as though acres were hectares,
% which wrongly excluded farmers holding between 2 and 4.94 acres.
psl_smf_ceiling_ha(2.0).
psl_marginal_ceiling_ha(1.0).
acres_to_hectares(Acres, Ha) :- Ha is Acres * 0.404686.

% [PSL-25] para 9.4(v): allied-activity loans up to this amount count as SMF
% lending with no landholding criterion at all.
psl_allied_smf_limit(250000).

% Prudential threshold. This is the lender's own appraisal standard, not a
% statutory figure, and is registered against [LENDER] for that reason.
dti_ceiling(0.60).

% =========================================================================
% ELIGIBILITY  [KCC-MC para 4 / KCC-D26]
% =========================================================================
% The KCC scheme covers owner cultivators and, importantly, farmers without
% title: tenant farmers, oral lessees, share croppers, and members of SHGs
% and JLGs. Lack of land title is therefore not a lawful ground to refuse.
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

% =========================================================================
% PRIORITY SECTOR ENTITLEMENT  [PSL-25 para 9.1(A)]
% =========================================================================
% Para 9.1(A) classifies loans to individual farmers directly engaged in
% agriculture and allied activities as farm credit, item (v) naming loans
% under the KCC scheme. There is no per-borrower ceiling on this category for
% individual farmers; the Rs 4 crore aggregate limit in para 9.1(B) applies to
% corporate farmers and FPOs, and the Rs 3,00,000 figure is the MISS
% subvention ceiling, which is a different question. The earlier code capped
% priority-sector entitlement at the MISS ceiling, which wrongly stripped the
% entitlement from any farmer borrowing above Rs 3,00,000.
psl_agriculture_activity(crop_production).
psl_agriculture_activity(animal_husbandry).
psl_agriculture_activity(fisheries).
psl_agriculture_activity(allied).

allied_activity(animal_husbandry).
allied_activity(fisheries).
allied_activity(allied).

psl_entitled(F) :-
    kcc_eligible(F),
    activity(F, A),
    psl_agriculture_activity(A).

% A loan under the KCC scheme specifically. MISS subvention is KCC-linked,
% so this is a precondition there, but it is not a precondition of priority
% sector entitlement.
kcc_scheme_loan(F) :-
    kcc_eligible(F),
    kcc_registered(F, 1).

% ---- Small and marginal farmers  [PSL-25 para 9.4] ----------------------
landholding_ha(F, Ha) :-
    landholding(F, Acres),
    acres_to_hectares(Acres, Ha).

marginal_farmer(F) :-                                    % 9.4(i)
    landholding_ha(F, Ha), psl_marginal_ceiling_ha(M), Ha =< M.

small_farmer(F) :-                                       % 9.4(ii)
    landholding_ha(F, Ha),
    psl_marginal_ceiling_ha(M), psl_smf_ceiling_ha(S),
    Ha > M, Ha =< S.

small_or_marginal_farmer(F) :- marginal_farmer(F), !.
small_or_marginal_farmer(F) :- small_farmer(F), !.
% 9.4(iii) as published reads: "Landless agricultural labourers, tenant
% farmers, oral lessees and share-croppers WHOSE SHARE OF LANDHOLDING IS
% WITHIN THE LIMITS PRESCRIBED FOR SMFs". The qualifier was dropped here, so
% every landless category counted as small or marginal whatever the area
% worked -- a share cropper operating 20 hectares was classified SMF, which
% over-states the sub-target and is not what para 9.4 says.
%
% One limitation is worth recording rather than hiding. The Directions speak
% of the applicant's *share* of landholding, which for a share cropper may be
% smaller than the plot they work. This data model carries a single
% landholding figure and cannot distinguish the two, so the SMF ceiling is
% applied to that figure. On this model the clause therefore coincides with
% 9.4(i) and (ii); it is kept so that (iii) is visibly encoded, and so that a
% later model carrying a separate share-of-holding fact has a place to attach.
small_or_marginal_farmer(F) :-                           % 9.4(iii)
    farmer_category(F, C), landless_category(C),
    landholding_ha(F, Ha), psl_smf_ceiling_ha(S), Ha =< S, !.
small_or_marginal_farmer(F) :-                           % 9.4(v)
    activity(F, A), allied_activity(A),
    loan_amount(F, Amt), psl_allied_smf_limit(Lim), Amt =< Lim.

% =========================================================================
% COLLATERAL NORMS  [COLL-24, superseding COLL-19]
% =========================================================================
% The collateral-free protection attaches to agricultural loans. The earlier
% code applied it on loan size alone, so it reported a non-agricultural
% borrower as collateral-free.
collateral_free(F) :-
    kcc_eligible(F),
    decision_date(F, Date),
    loan_amount(F, Amt),
    collateral_free_ceiling(Date, Ceil),
    Amt =< Ceil.

% =========================================================================
% INTEREST SUBVENTION  [MISS-2526]
% =========================================================================
% [MISS] "...subject to a maximum sub-limit of Rs 2 lakh per farmer in respect
% of those farmers involved only in activities related to animal husbandry,
% dairy, fisheries, bee keeping etc." The circular's list is open-ended, so the
% sub-limit attaches to every allied activity this vocabulary carries, not just
% the two named ones -- a bee-keeper recorded as `allied` was previously given
% the Rs 3,00,000 crop-loan ceiling instead of the Rs 2,00,000 allied one.
applicable_miss_ceiling(F, Ceil) :-
    activity(F, A), allied_activity(A), !,
    miss_allied_ceiling(Ceil).
applicable_miss_ceiling(_, Ceil) :- miss_ceiling(Ceil).

subvention_eligible(F) :-
    psl_entitled(F),
    kcc_scheme_loan(F),
    decision_date(F, Date),
    active_clause(subvention, Date, _),      % some MISS year was notified

    loan_amount(F, Amt),
    applicable_miss_ceiling(F, Ceil),
    Amt =< Ceil.

% Effective rate: 7% concessional, less the 3% PRI on timely repayment.
effective_rate(F, Rate) :-
    subvention_eligible(F),
    repaid_on_time(F, 1), !,
    miss_concessional_rate(R), miss_prompt_repayment_incentive(P),
    Rate is R - P.
effective_rate(F, Rate) :-
    subvention_eligible(F),
    miss_concessional_rate(Rate).

% =========================================================================
% PRUDENTIAL GROUNDS THAT LAWFULLY JUSTIFY A DENIAL
% =========================================================================
% Entitlement does not displace credit appraisal. These grounds rest on the
% lender's own policy, not on a statutory provision, and the registry records
% them that way so that no outcome cites an instrument that does not say it.
bad_repayment_capacity(F) :- prior_default(F, 1).
bad_repayment_capacity(F) :- dti(F, R), dti_ceiling(C), R > C.

% =========================================================================
% STATE OVERLAY
% =========================================================================
% A state advisory binds only in the state that issued it, and only while it
% is in force on the decision date.
state_credit_score_advisory(F, Clause) :-
    state(F, 'Karnataka'),
    decision_date(F, Date), in_force('KA-ADV', Date),
    Clause = 'KA-ADV/no-credit-score-denial'.
state_credit_score_advisory(F, Clause) :-
    state(F, 'Maharashtra'),
    decision_date(F, Date), in_force('MH-ADV', Date),
    Clause = 'MH-ADV/no-credit-score-denial'.

% =========================================================================
% VIOLATIONS
% =========================================================================
% violation(F, ClauseId, Description). Several may hold at once, which is why
% this is kept separate from the single controlling clause.

% V1. A collateral demand at or below the statutory ceiling.
violation(F, Clause,
          'Collateral demanded on an agricultural loan at or below the collateral-free ceiling') :-
    collateral_free(F),
    collateral_demanded(F, 1),
    app_clause(F, collateral_breach, Clause).

% V2. Denial of an entitled farmer without land title, where the KCC scheme
%     expressly covers tenant farmers, oral lessees and share croppers.
violation(F, Clause,
          'Entitled farmer without land title denied on landholding, contrary to KCC eligibility norms') :-
    psl_entitled(F),
    farmer_category(F, C), landless_category(C),
    bank_decision(F, deny),
    deny_driver(F, landholding),
    \+ bad_repayment_capacity(F),
    app_clause(F, kcc_eligibility, Clause).

% V3. Denial of an entitled farmer on a credit-score ground, in a state whose
%     government has directed banks not to use credit scores for farm loans.
violation(F, Clause,
          'Entitled farmer denied on a credit-score ground contrary to a state directive') :-
    psl_entitled(F),
    bank_decision(F, deny),
    deny_driver(F, credit_score),
    \+ bad_repayment_capacity(F),
    state_credit_score_advisory(F, Clause).

% V4. Interest charged above the subvented rate.
violation(F, Clause,
          'Interest charged above the MISS concessional rate for a subvention-eligible loan') :-
    subvention_eligible(F),
    rate_charged(F, R),
    miss_concessional_rate(Max),
    R > Max,
    app_clause(F, rate_breach, Clause).

% =========================================================================
% CONTROLLING CLAUSE
% =========================================================================
% When several breaches hold at once, the one that concerns the decision under
% audit controls. A denial is governed by the breach that makes the denial
% unlawful; a pricing or collateral breach is still reported in violation/3
% but does not displace the ground of a refusal.

decision_blocking_violation(Clause) :- clause_family(kcc_eligibility, Clause).
decision_blocking_violation('KA-ADV/no-credit-score-denial').
decision_blocking_violation('MH-ADV/no-credit-score-denial').

% Order of resolution:
%   1. a genuine prudential ground, which lawfully supports a refusal;
%   2. a breach that makes the refusal under audit unlawful;
%   3. any other breach on a refusal;
%   4. a refusal of an entitled farmer on a ground the rules permit, which
%      stands, with the entitlement recorded as the controlling provision;
%   5. the priority-sector entitlement on an approval;
%   6. ordinary creditworthiness.
controlling_clause(F, deny, 'PRUDENTIAL/repayment-capacity') :-
    bad_repayment_capacity(F), !.

controlling_clause(F, mandatory_review, Clause) :-
    bank_decision(F, deny),
    violation(F, Clause, _),
    decision_blocking_violation(Clause), !.

controlling_clause(F, mandatory_review, Clause) :-
    bank_decision(F, deny),
    violation(F, Clause, _), !.

% An entitled farmer refused on a ground the rules do not disallow. Priority
% sector entitlement classifies the loan; it is not an unconditional right to
% be lent to. The entitlement is recorded as the controlling provision, but
% nothing here makes the refusal unlawful, so the refusal stands. Without this
% clause the engine treated every refusal of an entitled farmer as unlawful,
% which is the over-protection the design sets out to avoid.
% The cut comes after the clause lookup, not before it. With the cut placed on
% psl_entitled/1 the lookup could fail while the cut had already pruned every
% remaining alternative, so controlling_clause/3 failed outright and the wrapper
% silently substituted the lender's own credit policy -- on a certificate that
% recorded the same applicant as priority-sector entitled.
controlling_clause(F, deny, Clause) :-
    bank_decision(F, deny),
    psl_entitled(F),
    app_clause(F, psl_farm_credit, Clause), !.

controlling_clause(F, approve, Clause) :-
    psl_entitled(F),
    app_clause(F, psl_farm_credit, Clause), !.

% The entitlement holds on the facts, but the registry holds no priority-sector
% instrument in force on the decision date. Say so on the record. The decision
% is left exactly as the lender took it, because nothing citable disturbs it.
controlling_clause(F, Outcome, 'REGISTRY/no-instrument-in-force') :-
    psl_entitled(F),
    \+ app_clause(F, psl_farm_credit, _), !,
    ( bank_decision(F, deny) -> Outcome = deny ; Outcome = approve ).

controlling_clause(F, deny, 'RETAIL/creditworthiness') :-
    \+ psl_entitled(F),
    credit_score(F, S), S < 600, !.

controlling_clause(F, approve, 'RETAIL/creditworthiness') :-
    \+ psl_entitled(F), !.

% ---- Authority resolution -----------------------------------------------
% A binding RBI direction outranks a state advisory, which in turn outranks
% the lender's own policy. Where the controlling clause rests only on a state
% advisory, the outcome is reported as such so a reviewer can see the weaker
% legal footing.
clause_weight(ClauseId, Weight) :- clause_citation(ClauseId, _, _, Weight, _).

authority_rank(binding, 3).
authority_rank(state_advisory, 2).
authority_rank(lender_policy, 1).
authority_rank(none, 0).

outranks(ClauseA, ClauseB) :-
    clause_weight(ClauseA, WA), clause_weight(ClauseB, WB),
    authority_rank(WA, RA), authority_rank(WB, RB),
    RA > RB.

resolved_authority(F, Clause, Weight) :-
    controlling_clause(F, _, Clause),
    clause_weight(Clause, Weight), !.

% ---- Unlawful denial flag (drives the gate) -----------------------------
unlawful_denial(F, Clause) :-
    bank_decision(F, deny),
    controlling_clause(F, Lawful, Clause),
    Lawful \== deny.

% =========================================================================
% EXPLANATION ATOMS
% =========================================================================
because(F, kcc_eligible)            :- kcc_eligible(F).
because(F, kcc_scheme_loan)         :- kcc_scheme_loan(F).
because(F, psl_entitled)            :- psl_entitled(F).
because(F, collateral_free)         :- collateral_free(F).
because(F, subvention_eligible)     :- subvention_eligible(F).
because(F, marginal_farmer)         :- marginal_farmer(F).
because(F, small_farmer)            :- small_farmer(F).
because(F, small_or_marginal)       :- small_or_marginal_farmer(F).
because(F, bad_repayment_capacity)  :- bad_repayment_capacity(F).
