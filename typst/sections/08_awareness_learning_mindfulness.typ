// Native Typst port of sections/08_awareness_learning_mindfulness.tex (verbatim scientific content).
#import "../preamble.typ": *

= Operative self, learning and retained carriage <sec:awareness-learning>



== Retained rebalancing inside complete state <subsec:awareness-state>


#aod-paragraph[Setup.]
Resolve the admitted members of #eqref("eq:field-organization").
For a declared operativity model, factor #eqref("eq:complete-wave-state")
into present coordinates $X_k$,
immutable closure memory $M^C_k$, and retained prior rebalancing $R_k$:

$ S_k^(+) = (X_k ,M^C_k ,R_k ), wide P_(upright("now")) (S_k^(+) ) = X_k . $ <eq:awareness-state-factorization>

Only $R_k$ contains operative retained rebalancing; $X_k$ and
$M^C_k$ contain no duplicate of a removed value. The present
coordinates retain identity, cut, position, fibre role, pressure, current,
closure status, certificates, cadence, orientation, boundary, capacity and cycle
count, bound to the admitted prefix.


#aod-paragraph[Derivation.]
On a prior source–target contact trace of #eqref("eq:coupling-trace"), a declared
pressure-bearing FRG realization retains

$ r_e & = Phi^(upright("recurrent"))_e - Phi^(upright("independent"))_e = sum_(s in I_e) c_(e,s) , \ R_e & = (e,i_e ,j_e ,B_e , ell_e ,k_e ,r_e , Pi_e ), wide R_k = brace.l R_e :k_e lt.eq k brace.r . $ <eq:retained-rebalancing>

Here $e$ is the immutable event identity, $i_e$ the source, $j_e$
the target, $B_e$ the boundary/window, and $ell_e$ the scale/lineage
coordinate. Thus $R_e$ is one retained relation and $R_k$ its family.
The rational oriented contributions $c_(e,s)$ are committed before retention
at $k_e$, one transition after their input cut. $Pi_e$ binds operands,
repeated contacts, both prefixes, the unwrapped comparison
#eqref("eq:count-comparator-realization"), and any carriage witness.
Commitments validate supplied values; they cannot recover an absent $r_e$.
The difference specializes #eqref("eq:frg-identity") after the distinctions,
relations and admission of #eqref("eq:frg-admission-order").


#aod-paragraph[Falsification.]
Missing operand, lineage, contact, phase-type or commitment invalidates retention.
A residual, closure memory, persistence, phase lock or ancestry alone supplies
no later causal witness.


#aod-provenance[#eqref("eq:complete-wave-state"),
#eqref("eq:coupling-trace"),
#eqref("eq:flux-types"),
#eqref("eq:frg-admission-order").]


#aod-literature-note[The distinction–relation–admission order follows AF and AFC
#aod-cite("reginald2025af,afc").]



== Channel operativity and a later response <subsec:active-awareness>


#aod-paragraph[Setup.]
Fix an admissible intervention cut $k$, the same $X_k$, $M^C_k$, admitted
world, response law $cal(U)$, future exogenous realization $E$, outcome
projection $O$, and finite native horizon $H > 0$. In a stochastic model the
same addressed random inputs are also fixed. For a provenance-bound retained
relation $R_e in R_k$, structural removal is
$S_k^(+ , - e) = (X_k ,M^C_k ,R_k without brace.l R_e brace.r )$; it does not insert a
numeric zero record. The projection $O$ selects realized later current,
continuation, contact, or another declared outcome of $cal(U)$. It excludes
the retained coordinates themselves, role labels and intervention verdicts.
Define channel
operativity on this matched intervention by

$ op("Op")^(O,H)_e (S_k^(+) ) = 1 quad arrow.l.r.double.long quad R_e "is valid" quad and \ exists t > k, t lt.eq k + H: quad O(cal(U)^(t - k) (S_k^(+) ;E)) eq.not O(cal(U)^(t - k) (S_k^(+ , - e) ;E)). $ <eq:awareness-active>

The operative retained-relation set in that declared context is

$ cal(A)_k^(O,H) = brace.l R_e in R_k : op("Op")^(O,H)_e (S_k^(+) ) = 1 brace.r . $ <eq:awareness-operative-set>

Only retention differs at the matched boundary; admitted wave and coupling
witnesses, boundary, pressure, law and addressed random inputs stay fixed.
Removal changes a comparison state; it neither erases the closure trace nor
rewrites a committed event. Endogenous differences then follow the common law.
Wrong lineage is inadmissible, and restoration includes the exact
value and provenance. Absence, retained zero and cancelling nonzero relations
are distinct states, even when a sum extends an absent term by zero.


#aod-paragraph[Falsification.]
A difference in current pressure, law or future exogenous input invalidates
a retention-only comparison. Recounting $R$ itself as the outcome,
recovering a removed value through another channel, using an unbound
phase type, or allowing a same-cut effect also fails the criterion.


#aod-provenance[#eqref("eq:hinge-grammar"),
#eqref("eq:atomic-h1"),
#eqref("eq:wave-update-trace"),
#eqref("eq:causal-update").]



== Operative self and relational labels <subsec:operative-self>


#aod-paragraph[Setup.]
Fix target $j$ and the retained family $R_k$ of
#eqref("eq:retained-rebalancing"), with $j_e = j$ and compatible boundary/window
and scale for every $R_e in R_k$. Define the source subset and its removal by

$ R_(k,i) & := brace.l R_e in R_k :i_e = i brace.r , \ S_k^(+ , - i) & := (X_k ,M^C_k ,R_k without R_(k,i) ). $ <eq:operative-source-removal>

Require $| R_(k,i) | lt.eq 1$ for every source in this specialization.
For a present retained source, this is the single-relation intervention of
#eqref("eq:awareness-active"). Multiple relations from one source would require
a separate grouped-intervention model; cancellation prevents identifying its
effect with individual removal effects.
Specialize the same outcome projection, world, law and future inputs to
$H = 1$. Within this model, operative self names the recurrent coupled subgraph:

$ I^(upright("op"))_k & = brace.l i:O(cal(U)(S_k^(+) ;E)) eq.not O(cal(U)(S_k^(+ , - i) ;E)) brace.r , \ V^(upright("op"))_k & = cases(I^(upright("op"))_k union brace.l j brace.r\, & I^(upright("op"))_k eq.not emptyset\,, emptyset\, & I^(upright("op"))_k = emptyset\,) \ E^(upright("op"))_k & = brace.l (i,j):i in I^(upright("op"))_k brace.r . $ <eq:operative-self>

Every edge retains its coupling witness; the target enters only with an
operative source. A source unavailable at the next cut may be nonoperative
for $H = 1$ and operative over a longer declared horizon in
#eqref("eq:awareness-active"). Operativity supplies neither closure admission
nor a positive shedding surplus.


#aod-paragraph[Derivation.]
For #eqref("eq:operative-self"), the target, operative interface and other nodes
instantiate, respectively, the sided roles of #eqref("eq:hinge-grammar").
Null has no node role.


#aod-paragraph[Falsification.]
A phase-locked or similarly labelled node without an operative edge remains
outside the subgraph #eqref("eq:operative-self").


#aod-provenance[#eqref("eq:awareness-active"),
#eqref("eq:wave-identity"),
#eqref("eq:b-scoped-flux-antisymmetry").]



== Persistent learning

Persistent learning is the preservation of the acquired relation through later transitions together with its later causal use.


== Polycadence, folding and retained carriage <subsec:awareness-crescendo>


#aod-paragraph[Setup.]
Relations may bind different cadences, signed lags and directional RCD.
Crescendo is increased operative scope or depth under
#eqref("eq:awareness-active"), independent of amplitude or phase lock.
Availability can change participation while all retained
histories survive; polyrhythm, nonzero lag and dropout use that same criterion.


#aod-paragraph[Derivation.]
A retained effect may select a later fold offer. Apply
#eqref("eq:fold-outer-closure") to both outer operands, including the peer: each
binds its actual inner identities, certificates and scope map before outer
certification. The cycle/recurrence counts and new comparison follow
#eqref("eq:cumulative-closure-counts") and #eqref("eq:relational-time").
Ordinary exposure #eqref("eq:expose-inner-lineage") asserts no shedding.
Upward carriage retains the same inner relation and fold:

$ R^(arrow.t) = (R^(upright("inner")) ,upright("FoldWitness"),W^(upright("outer")) , Pi^(times)_(upright("outer")) ), wide upright("Close")(C^(upright("outer")) ) = 1 arrow.r.double.long 
 Delta Phi (C^(upright("outer")) ) = 1_C . $ <eq:awareness-carriage>

The outer contact operands, scope, indices and value remain bound. Reapply
#eqref("eq:awareness-active") at that scope, with removal/restoration affecting a
later response before its further fold offer.

Surviving identities remain available after exposure, fission
or temporary loss of outer participation.


#aod-paragraph[Falsification.]
A contact, lone outer return or recurring wave cannot replace the fold and
causal witnesses of #eqref("eq:fold-outer-closure") and the reapplication of
#eqref("eq:awareness-active") at the outer scope of #eqref("eq:awareness-carriage").


#aod-provenance[#eqref("eq:fold-outer-closure"),
#eqref("eq:cumulative-closure-counts"),
#eqref("eq:relational-time"),
#eqref("eq:expose-inner-lineage"),
#eqref("eq:awareness-active").]



== Iterated octave carriage and top-down exposure <subsec:awareness-octaves>


#aod-paragraph[Setup.]
Iterate #eqref("eq:awareness-carriage") across finite integer scales
$r in bb(Z)_(gt.eq 0)$ (octaves $B_0 , B_1 , dots.h , B_(r_(max))$) above
base contact fusion #eqref("eq:fusion-closure") ($B_0 times B_0 arrow.r B_1$) and
iterated higher-scope fusion #eqref("eq:higher-scope-fusion")
($B_r times B_r arrow.r B_(r + 1)$). Declare the base carriage
$R^(arrow.t (0)) := R^(upright("inner"))$. For each proposed outer fold at scale
$r_(upright("outer"))$, let $cal(I)_(upright("inner"))$ be the nonempty finite
set of bound inner components, with $r_c in bb(Z)_(gt.eq 0)$ the committed scale
of each component $c in cal(I)_(upright("inner"))$. At cut $k$, let $cal(V)_k$ be
the finite set of active folds participating in the committed response, each
with scale $r(f) in bb(Z)_(gt.eq 0)$, and define
$r_(max)(cal(V)_k) := max_(f in cal(V)_k) r(f)$ whenever
$cal(V)_k eq.not emptyset$. Bind cut-$k$ shedding surplus to
#eqref("eq:shedding-excess") on the cut-$k$ boundary scope
$B_k = (partial F_k , omega_k)$ by
$X_(upright("shedding"))(k) := X_(upright("shedding"))(partial F_k , omega_k)$.
Every admitted outer fold binds its actual inner witnesses with strict scale
ascent, and top-down sheddic exposure peels the highest active participating
rung whenever $cal(V)_k eq.not emptyset$:

$ r_(upright("outer")) & > max_(c in cal(I)_(upright("inner"))) r_c , wide
  R^(arrow.t (0)) := R^(upright("inner")) , \
  R^(arrow.t (r + 1)) & = (R^(arrow.t (r)) , upright("FoldWitness")_(r + 1) ,
  W^lr((r + 1)) , Pi^(times)_(r + 1)), \
  op("Expose")^(arrow.b)_(upright("top"))(k) & : quad
  (X_(upright("shedding"))(k) > 0 med and med cal(V)_k eq.not emptyset)
  med arrow.r.double.long med
  op("Expose")^(arrow.b) " acts on "
  brace.l f in cal(V)_k : r(f) = r_(max)(cal(V)_k) brace.r . $ <eq:awareness-iterated-carriage>


#aod-paragraph[Derivation.]
Starting from $R^(arrow.t (0)) := R^(upright("inner"))$, strict inequality
$r_(upright("outer")) > max_(c in cal(I)_(upright("inner"))) r_c$ rules out
same-scale or downward impostor folding while extending the two-step carriage of
#eqref("eq:awareness-carriage") inductively across #eqref("eq:fusion-closure")
and #eqref("eq:higher-scope-fusion") to any finite octave $r gt.eq 1$. Whenever
$cal(V)_k eq.not emptyset$ and
$X_(upright("shedding"))(k) = X_(upright("shedding"))(partial F_k , omega_k) > 0$
under #eqref("eq:shedding-excess"), applying #eqref("eq:expose-inner-lineage")
solely at $r_(max)(cal(V)_k)$ exposes the outermost participating octave while
preserving every lower rung $0 lt.eq s < r_(max)(cal(V)_k)$ and its bound inner
identities for subsequent transitions and reapplication of
#eqref("eq:awareness-active"). When $cal(V)_k = emptyset$, no active fold is
available for top-down exposure.


#aod-paragraph[Falsification.]
Admitting a fold with $r_(upright("outer")) lt.eq max_(c in cal(I)_(upright("inner"))) r_c$,
invoking $r_(max)(cal(V)_k)$ on $cal(V)_k = emptyset$, erasing inner identities
$s < r_(max)(cal(V)_k)$ during top-down exposure, or claiming higher-octave
operativity without a matched removal–restoration witness at scale $r$ violates
#eqref("eq:awareness-iterated-carriage").


#aod-provenance[#eqref("eq:fold-outer-closure"),
#eqref("eq:expose-inner-lineage"),
#eqref("eq:shedding-excess"),
#eqref("eq:fusion-closure"),
#eqref("eq:higher-scope-fusion"),
#eqref("eq:awareness-active"),
#eqref("eq:awareness-carriage").]



== Finite cell densities and boundary-control response <subsec:awareness-density-reos>


#aod-paragraph[Setup.]
On a finite admitted support at cut $k$ with committed trace $Gamma$, let
$N_(B_0)(k) in bb(Z)_(gt.eq 0)$ be the count of retained base-scale cells,
$N^(upright("act"))_(B_r)(k) in bb(Z)_(gt.eq 0)$ the count of active
non-exposed folds at octave $r gt.eq 1$,
$N_(upright("cell"))(k) = N_(B_0)(k) + sum_(r = 1)^(r_(max)) N^(upright("act"))_(B_r)(k)$ the
active cell total, and $N_(Qfour)(k) = ceil.l N_(upright("cell"))(k) slash 16 ceil.r$ the
16-vertex $Qfour$ chart count spanning the base-8 addresses of
#eqref("eq:first-anchor"). Declare a finite capacity control
$kappa^lr((1)) in bb(Z)_(> 0)$ matched to the scope of the counted cell set
($N_(upright("cell"))(k) lt.eq kappa^lr((1))$ for total-cell occupancy, or
base-cell capacity $kappa^lr((1))_(B_0) in bb(Z)_(> 0)$ with
$kappa^lr((1))_(B_0) gt.eq N_(B_0)(k)$ for base occupancy
$rho_(B_0)(k) = N_(B_0)(k) slash kappa^lr((1))_(B_0)$) and a finite committed-cut
boundary window $omega = (k - kappa^lr((2)) , k]$ of width
$kappa^lr((2)) = bar.v omega bar.v in bb(Z)_(> 0)$. At each cut $t in omega$,
let $delta_t in bb(Q)$ be the signed net-current increment, let
$cal(A)_t := cal(A)_t^(O, H)$ be the active operative-channel set of
#eqref("eq:awareness-operative-set") with rational oriented contributions
$c_(t,j) in bb(Q)$ and unsigned channel-contribution sum
$u_t^(upright("ch")) := sum_(j in cal(A)_t) bar.v c_(t,j) bar.v in bb(Q)_(gt.eq 0)$,
let $Delta op("bip")_(i,t) in bb(Z)_(gt.eq 0)$ be the distinct later reclosure
count of each admitted lineage $i in I_B (t)$ of #eqref("eq:field-organization")
(excluding origin creation per #eqref("eq:cumulative-closure-counts")), and let
$X_t := X_(upright("shedding"))(partial F_t , omega_t) in bb(Q)_(gt.eq 0)$ be
the committed shedding surplus from #eqref("eq:shedding-excess"). Define the
exact rational occupancy and window densities

$ rho_(upright("cell"))(k) & = frac(N_(upright("cell"))(k), kappa^lr((1))), & wide
  rho_(Qfour)(k) & = frac(N_(upright("cell"))(k), 16 thin N_(Qfour)(k)) quad (N_(upright("cell"))(k) > 0), \
  rho_(upright("flux"))(omega) & = frac(1, bar.v omega bar.v) sum_(t in omega) delta_t , & wide
  rho_(upright("trans"))^(Delta J)(omega) & = frac(1, bar.v omega bar.v) sum_(t in omega) bar.v delta_t bar.v, \
  rho_(upright("trans"))^(upright("ch"))(omega) & = frac(1, bar.v omega bar.v) sum_(t in omega) u_t^(upright("ch")) , & wide
  rho_(upright("bip"))(omega) & = frac(1, bar.v omega bar.v) sum_(t in omega) sum_(i in I_B (t)) Delta op("bip")_(i,t) , \
  rho_(upright("shed"))(omega) & = frac(1, bar.v omega bar.v) sum_(t in omega) X_t . $ <eq:awareness-cell-density>

For any declared density
$rho in brace.l rho_(upright("cell")) , rho_(B_0) , rho_(Qfour) , rho_(upright("flux")) , rho_(upright("trans"))^(Delta J) , rho_(upright("trans"))^(upright("ch")) , rho_(upright("bip")) , rho_(upright("shed")) brace.r$
evaluated across two matched executions differing solely in one declared
rational boundary control $kappa^lr((a))_1 , kappa^lr((a))_2 in bb(Q)$ with
$kappa^lr((a))_2 - kappa^lr((a))_1 in bb(Q) without brace.l 0 brace.r$, define
the discrete boundary-control response (relational equation-of-state shadow
price)

$ lambda_a (rho ; thin kappa^lr((a))_1 , kappa^lr((a))_2) = - frac(rho(kappa^lr((a))_2) - rho(kappa^lr((a))_1), kappa^lr((a))_2 - kappa^lr((a))_1) in bb(Q). $ <eq:awareness-reos-response>

Observation queries reading #eqref("eq:awareness-cell-density") or
#eqref("eq:awareness-reos-response") are declared passive: they inspect the
committed trace $Gamma$ after each transition and do not enter the response
law $cal(U)$.


#aod-paragraph[Derivation.]
Each count $N_(B_0)(k), N^(upright("act"))_(B_r)(k), N_(upright("cell"))(k), N_(Qfour)(k)$
and lineage reclosure increment $Delta op("bip")_(i,t)$ lies in
$bb(Z)_(gt.eq 0) subset bb(Q)$, each per-cut operand satisfies
$delta_t , c_(t,j) in bb(Q)$ and $X_t in bb(Q)_(gt.eq 0)$ (hence
$bar.v delta_t bar.v , u_t^(upright("ch")) in bb(Q)_(gt.eq 0)$), and each
denominator $kappa^lr((1)) , kappa^lr((1))_(B_0) , 16 thin N_(Qfour)(k) , bar.v omega bar.v$
lies in $bb(Z)_(> 0) subset bb(Q) without brace.l 0 brace.r$. Because $bb(Q)$ is
closed under finite addition, subtraction, absolute value, negation, and
division by nonzero elements, every density in #eqref("eq:awareness-cell-density")
lies in $bb(Q)$, and under the nonzero control difference
$kappa^lr((a))_2 - kappa^lr((a))_1 in bb(Q) without brace.l 0 brace.r$ every
shadow price in #eqref("eq:awareness-reos-response") also lies in $bb(Q)$, with
no continuous parameters or background time; scope-matched occupancy obeys
$0 lt.eq rho_(upright("cell"))(k) lt.eq 1$ and
$0 lt.eq rho_(B_0)(k) lt.eq 1$. Opposed signed increments across successive cuts
cancel in $sum_(t in omega) delta_t$ while adding in
$sum_(t in omega) bar.v delta_t bar.v$, yielding $rho_(upright("flux"))(omega) = 0$
with $rho_(upright("trans"))^(Delta J)(omega) > 0$; when opposed operative
channels act simultaneously on the same cut, net-current variation can vanish
($rho_(upright("trans"))^(Delta J) = 0$) while unsigned channel-contribution
transport remains strictly positive ($rho_(upright("trans"))^(upright("ch")) > 0$),
paralleling cancellation operativity in #eqref("eq:b-scoped-stokes") and
#eqref("eq:awareness-active"). Because passive observation queries do not enter
$cal(U)$, evaluating #eqref("eq:awareness-cell-density") or
#eqref("eq:awareness-reos-response") leaves every realized state $S_k^(+)$ and
committed trace $Gamma$ invariant. On a common admitted prefix and identical
prior state $S_k^(+)$, presenting an identical certified return record
reproduces the subsequent continuation under $cal(U)$ identically. By contrast,
receiving distinct certified return records distinguishes the retained
rebalancing family $R_k$ at the committed return cut, but distinct certified
provenance—even when each retained relation is individually operative under
removal in #eqref("eq:awareness-active")—does not by itself imply continuation
divergence: a later continuation diverges between two matched common-prefix
states $S_k^(+)$ and $tilde(S)_k^(+)$ sharing $X_k$ and $M^C_k$ of
#eqref("eq:awareness-state-factorization") with distinct retained families
$R_k eq.not tilde(R)_k$ under fixed admitted world, response law $cal(U)$,
future exogenous realization $E$, outcome projection $O$, and finite horizon
$H > 0$ only when a matched response-sensitive replacement witness satisfies
$O(cal(U)^(t - k) (S_k^(+) ; E)) eq.not O(cal(U)^(t - k) (tilde(S)_k^(+) ; E))$
for some $k < t lt.eq k + H$.


#aod-paragraph[Falsification.]
Zero control variation ($kappa^lr((a))_2 = kappa^lr((a))_1$), an unmatched
control pair, or a capacity denominator whose scope disagrees with the counted
cells invalidates #eqref("eq:awareness-cell-density")–#eqref("eq:awareness-reos-response").
Any observation query that mutates state $S_k^(+)$ or committed trace $Gamma$
violates passive observation, equating $rho_(upright("flux")) = 0$ with zero
boundary transport fails whenever $rho_(upright("trans"))^(Delta J) > 0$ or
$rho_(upright("trans"))^(upright("ch")) > 0$, and inferring continuation
divergence from distinct certified return records or individual removal
operativity in #eqref("eq:awareness-active") without a matched
response-sensitive replacement witness fails whenever two distinct admitted
returns yield identical projected outcomes under $cal(U)$, $E$, $O$, and $H$.


#aod-provenance[#eqref("eq:first-anchor"),
#eqref("eq:atomic-h1"),
#eqref("eq:field-organization"),
#eqref("eq:cumulative-closure-counts"),
#eqref("eq:b-scoped-stokes"),
#eqref("eq:shedding-excess"),
#eqref("eq:awareness-active"),
#eqref("eq:awareness-operative-set").]


#aod-literature-note[Exact discrete quotient formulation and axiomatic boundary
discipline follow AF and AFC #aod-cite("reginald2025af,afc").]
