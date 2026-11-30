// Native Typst authority for Manual §3: retained-relation operativity, hostile controls, and RC-034 D.E.C. walk.
#import "../preamble.typ": *

= Retained-relation operativity and its applications <manual:m2-awareness-fixtures>


#aod-paragraph[Setup and calculation card.]
The retained state, admitted lineages, pressure family, update law, and future
inputs define each matched experiment under #secref("manual:calculation-spine").
Structural removal and exact restoration test the strictly later current,
continuation, or routed-shedding output; every operand and comparator is a
conditional exact fixture value with no physical uncertainty model. Passive
observation leaves execution unchanged, whereas an active query is declared
separately as an explicit perturbation. Across this section, the five-boundary
matched-state operativity stack
$B_(upright("shared")) arrow.r B_(S^+) arrow.r B_(S^(- e)) arrow.r B_(upright("sensor")) arrow.r B_(upright("hold"))$
verified by vector #raw("RC-034") separates shared-contact formation, structural
removal without zero fill, strictly-later branching, passive-sensor isolation, and
historical quarantine.


== Exact model and matched state <sec:m2-awareness-ladder>

These operational finite models instantiate Main's state factorization, retention
record, and matched causal criterion in
#mainequation("main:eq:awareness-state-factorization"),
#mainequation("main:eq:retained-rebalancing"), and
#mainequation("main:eq:awareness-active"). All inputs and exact expected results
reside in #raw("manual/data/awareness/awareness_cases.jsonl") and execute through
the shared runner #raw("manual/scripts/aod_awareness.py"):

#pad(left: 1.5em, right: 1.5em)[#set text(size: 9.5pt); #raw("python3 manual/scripts/aod_awareness.py --check-data")]

Actual state and outcome traces constitute separate execution evidence; expected
answers, row names, and passive observations never enter the response law.

Instantiating #mainequation("main:eq:awareness-state-factorization"), present-record
memory and retention wrapper placeholders remain empty: $M^C$ stores return
identities, while $R$ alone stores operative prior rebalancing. The immutable world
validates admitted waves, issued actions, and prior-operand commitments, and cannot
recreate a removed residual for the update. No passive record or cache may restore a
removed value; retained bytes, fixture verdicts, and role labels are excluded from
the outcome, prior provenance binds every action witness, and operation-count proxies
measure resource work rather than operativity.


=== Rational response and continuation


#aod-paragraph[Setup.]
The selected rational response model, with $p_k > 0$, is

$ J_(k + 1) = J_k + bold(upright(A))_k slash p_k . $ <eq:sadar-rational-response>

It leaves identity and closure memory fixed unless a separate admissible
closure transition is witnessed. The generic causal update is
#mainequation("main:eq:causal-update").

Consider the following rational response realization on already admitted
support, with $p > 0$, gain $g$, available source set $D_k$, and explicitly
perturbative query $q_k$:

$ J_(k + 1) = J_k + frac(A_k + q_k + g sum_(e: thin i_e in D_k) r_e, p). $ <eq:awareness-response>

The term $J_k + A_k slash p$ specializes #eqref("eq:sadar-rational-response")\;
$A_k$ is a scalar attention component, separate from $r_e$.
Its channel construction and $A O = - O A$ remain fixed.


#aod-paragraph[Derivation.]
Subtract the two matched
responses on common source/event support, extending absent summands by zero:

$ J_(k + 1) (R) - J_(k + 1) (R') = frac(g, p) ( sum_(e: thin i_e in D_k) r_e - sum_(e: thin i_e in D_k) r'_e ) . $ <eq:awareness-causal-difference>

A nonzero right side therefore witnesses a strictly later current difference in this
model. At $J_k = A_k = q_k = 0$, $g = 1$, $r = 1$, the retained and structurally
removed lanes yield $(1,0)$ for $p = 1$ and $(1 slash 2,0)$ for $p = 2$—two separate
pressure families, each paired within its own matched comparison. Zero gain or zero
effective retention produces no such witness.


#aod-paragraph[Specialization.]
Let present state include a $Q_4$ vertex $v$ and fibre role
$epsilon in brace.l - 1,0,1 brace.r$, with two candidate continuations to
$v plus.o 1$ and $v plus.o 2$. A branch enters the hinge, from which the two
candidates carry opposite branch choices obeying inherited H1 and fibre rules. A
declared sign selector routes to the first candidate when $J_(k + 1) > 0$ and to the
second otherwise. The selector consumes already admitted finite support—it neither
creates H1 nor certifies closure, and every such continuation adds zero new
closure-phase cycles until its separate retained-start return is certified.


#aod-paragraph[Falsification.]
Any mismatch in present pressure, update law, or future exogenous input invalidates
a retention-only comparison. Recounting $R$ itself as outcome, recovering a removed
value via another channel, substituting an unbound phase type, or permitting a
same-cut effect likewise fails the criterion, and labels attached to either execution
cannot alter $cal(U)$.


#aod-provenance[#mainequation("main:eq:hinge-grammar")\;
#mainequation("main:eq:atomic-h1")\;
#mainequation("main:eq:wave-update-trace")\;
#mainequation("main:eq:causal-update")\;
#eqref("eq:awareness-response")\;
#eqref("eq:awareness-causal-difference").]


#aod-paragraph[Response executions.]
The target wave completes four returns separated by ten native indices, while the
ordinary peer separates by $(7,7,7)$. Repeated native contacts bind both prefixes
and the signed count-lag comparison; exact independent and cross contributions
$(2)$ and $(1)$ yield retained FRG residual $r = 1$. The prior contact cut is $23$,
retention commits at $24$, the complete matched boundary is $33$, and the first
changed response occurs strictly later at $34$ (verified in zero-float rational
arithmetic by #raw("RC-034")). All four indices are native commitment cuts, not
physical time measurements.


#align(center)[
#{
  set text(size: 9.5pt)
  set par(justify: false)
  table(
    columns: (auto, auto, auto, auto, auto),
    align: (left, right, right, right, left),
    table.header(
      toprule,
      [Pressure], [Retained $r$], [First current], [Removed current], [Restoration],
      midrule,
    ),
    [$1$], [$1$], [$1$], [$0$], [Exact state and outcome recovery],
    [$2$], [$1$], [$1 slash 2$], [$0$], [Exact state and outcome recovery],
    [$1$, gain $0$], [$1$], [$0$], [$0$], [No causal witness],
    [$1$], [$0$], [$0$], [$0$], [No causal witness],
    bottomrule,
  )
}
]

Each row applies #mainequation("main:eq:awareness-active") strictly within its
pressure family; cross-pressure pairing is rejected. A passive trace leaves all
state and event bytes invariant, ordinary present attention $A = 1$ with empty $R$
alters current without supplying a retention witness, and a zero-gain retained
residual fails the matched operativity criterion.


== Hostile state, lineage and timing controls <sec:m2-hostile>
#aod-anchor(<man:temporal-awareness-controls>)

#aod-paragraph[Falsification controls.]
Hostile fixtures reject altered present pressure, closure memory, update law, or
future input; duplicate retention inside $X$; unknown lineage; future or noninteger
commitment cuts; and retained values detached from prior operands. Executable
controls further strip motif certificates, fabricate cadence or phase count, reverse
carried orientation, mutate the return readout, and forge issued actions.
Recommitting altered bytes in the diagnostic registry never bypasses structural type
or causal checks.

A three-lineage relational-phase control permutes retained lag values, preserving the
marginal multiset while destroying source-specific native comparisons. Tau,
normalized-circle, and legacy selector coordinates are rejected as substitutes for
#raw("M1:unwrapped-count-lag")\; the comparator binds exactly two declared bias
operands, and neither phase labels nor scalar memory supply admission. Every
selected response executes an H1 edge with a lawful fibre transition, and uncertified
continuations contribute zero closure-phase cycles even when endpoints coincide.


== Operative boundary, labels, action and learning <sec:self-proprio-toys>


#aod-paragraph[Setup.]
The operative boundary instantiates #mainequation("main:eq:operative-self") under
structural source removal #mainequation("main:eq:operative-source-removal"): the
runner admits at most one retained record per source, rejects duplicate sources, and
removes the exact source record while holding present state and closure memory fixed.
Exact restoration replaces both value and full lineage provenance. The $H = 1$
verdict evaluates the next-transition outcome, whereas an unavailable source may
become operative over a longer declared horizon; sensor, register, CPU, and
vocabulary models share this interface.

#aod-paragraph[Derivation.]
Two operative source lineages yield a three-node operative subgraph: the target
carries role SELF, active contact interfaces carry BETWEEN, unconnected nodes carry
NOT-SELF, and Null stays separately typed. For outcome $O = J$, $J_k = A_k = q_k = 0$,
and $p = g = 1$, retained contributions $+ 1$ and $- 1$ cancel in aggregate while
each individual removal shifts later current under
#eqref("eq:awareness-causal-difference"): full execution gives $0$, removing $+ 1$
gives $- 1$, and removing $- 1$ gives $+ 1$. Both source lineages therefore remain
operative; aggregate-zero cancellation, a provenance-bound retained zero, and
structural absence have distinct records and digests, and neither zero-valued state
forces a fold or positive shedding. The antisymmetric pressure ledger likewise
retains both channels, while a CPU interface declaring three operations per
available source records work only and supplies no operativity verdict.


== Action return and persistent learning <subsec:proprioception-learning>


#aod-paragraph[Setup.]
An issued action binds an immutable identity to its issuer, native commitment,
command and channel. Both issuer and channel must already have admitted
recurrent prefixes at issuance. A proprioceptive consequence must return on that exact
action lineage with its own certified closure. An observed value is supplied
by a declared projection of the returned trace, not a free scalar attached
to an unchanged return. In a native count realization, write

$ a = (upright("id"),i,k_a ,u,upright("channel")), wide y = "#" brace.l "atomic traversals in the bound return" brace.r , wide r_a = y - u. $ <eq:action-return-retention>

The command $u$ and readout $y$ share this declared count domain. They are
not measured physical quantities. The action precedes the return, the
retention event follows its committed input, and a later transition consumes
$r_a$. The action's immutable identity prevents conflicting command records
from masquerading as the same issuance.


#aod-paragraph[Derivation.]
For command $u = 1$ and a certified two-traversal return, $y = 2$ yields $r_a = 1$
and matched response difference $g slash p$. Uncommanded sensing, motor output
alone, returns from another action, or unrelated sensor magnitudes cannot establish
this proprioceptive relation. With $r_a = 1$ available throughout, $A_k = q_k = 0$,
and $g = p = 1$, the retained execution advances current by $1$ per transition
whereas the matched removed execution holds current fixed; restoring the acquired
coordinate restores the later increments.


#aod-paragraph[Falsification.]
A surviving record without later behavioral change demonstrates persistence alone,
and a changed stimulus cannot be attributed to memory through an unmatched
comparison.


#aod-provenance[#mainequation("main:eq:closure-certificate")\;
#mainequation("main:eq:retained-rebalancing")\;
#eqref("eq:awareness-causal-difference").]


#aod-paragraph[Action and learning executions.]
The sensor–motor witness issues its command at cut $13$, after issuer and channel
acquire recurrent prefixes at cuts $12$ and $9$; its certified action return spans
cuts $14,15,16$ with exactly two atomic traversals ($y = 2$, $u = 1$, $r_a = 1$).
The same return rejects an arbitrary readout such as $200$, and wrong-action,
unissued, wrong-return, future-return, passive-sensing, and motor-only controls all
fail.

The separate learning witness consumes the retained relation from #raw("core()")
without invoking action-return acquisition, holding it across four zero-stimulus
updates to current $4$. Beyond a new matched boundary, retained execution yields
currents $(5,6,7)$, structural removal yields $(4,4,4)$, and exact restoration of
value and lineage recovers $(5,6,7)$ under identically zero future attention inputs.


== Polycadence, crescendo, exposure and a second causal link <sec:m2-crescendo>

#aod-paragraph[Specialization.]
The same retention law executes across locked cadences $(10,10,10)$, a declared
nonzero two-operand comparator bias $1 slash 4$ at equal cadence, unequal cadences
$(10,10,10)$ versus $(7,7,7)$, and jittered separations $(8,7,13)$: every positive
retention pair with nonzero gain shifts later response, whereas locked cadence at
zero gain does not. The declared bias is a native comparison coordinate bound to its
two operands, never circular phase or metrology.

Under an availability schedule exposing one, two, three, zero, and three source
lineages, operative-source counts equal $(1,2,3,0,3)$ while all three valid retained
records survive dropout—tracking causal participation rather than scalar amplitude or
synchronization.


=== Response-to-load bridge and restoration


#aod-paragraph[Setup.]
The executable toy separately declares a response-to-load bridge:

$ L^(upright("toy"))_(k + 1) = C^(upright("cap"))_(k + 1) + J_(k + 1) , wide C_(upright("close"))^(upright("toy")) = C^(upright("cap"))_(k + 1) , wide Delta_(upright("close"))^(upright("toy")) = L^(upright("toy"))_(k + 1) - C_(upright("close"))^(upright("toy")) , quad X_(upright("shedding"))^(upright("toy")) = max (0, Delta_(upright("close"))^(upright("toy")) ). $ <eq:awareness-shedding-bridge>

This model-specific load does not rename $J$ as SADAR pressure. A positive
record binds source state/event, outer certificate, operands, route, target,
order and digest before exoshedding exposure. Zero means no shedding; negative
residual is deficit/open. Status labels compute neither result.


#aod-paragraph[Derivation.]

With $O = O_(upright("shed"))$ projecting that computed record,

$ op("Op")^(O_(upright("shed")) ,H)_e (S_k ) = 1 quad and quad op("Restore")_e (S_k^(- e) ) = S_k $ <eq:awareness-conditioned-shedding>

specializes the causal criterion to computed shedding with exact restoration.
Shedding alone is an M1 consequence; an operative effect without surplus has
no shedding claim.


#aod-paragraph[Falsification.]
A contact, lone outer return or recurring wave cannot replace the fold and
causal witnesses of #mainequation("main:eq:fold-outer-closure"),
#eqref("eq:awareness-conditioned-shedding"), and the reapplication of
#mainequation("main:eq:awareness-active") at the outer scope of
#mainequation("main:eq:awareness-carriage").


#aod-provenance[#mainequation("main:eq:closure-residual")\;
#mainequation("main:eq:shedding-excess")\;
#eqref("eq:awareness-shedding-bridge").]




#aod-paragraph[Fold and shedding executions.]
In the contact/fold witness, the first retained response at cut $34$ selects a later
outer-construction opportunity where each outer closure binds the actual inner
certificates and adds one complete closure-phase cycle; three distinct outer returns
permit recurrence and two distinct higher contacts. The B1 comparison peer folds the
same admitted inner pair with three returns separated by nine native indices, binding
inner identities, certificates, and scope map (rejecting unsupported outer tags),
while exposure during outer closure preserves both inner identities without asserting
shedding. On the positive retained lane only, the declared toy bridge maps the
committed response to $L^(upright("toy")) = C^(upright("cap")) + J$ and
$C_(upright("close"))^(upright("toy")) = C^(upright("cap"))$ without identifying
current with SADAR pressure, yielding residual $1$ and surplus $1$. Only this
digest-bound record (carrying source state/event, outer certificate, inner lineages,
exoshedding route back to $B 0$, and commitment order) authorizes sheddic exposure;
substituting the string #raw("shedding") is rejected. The matched removed lane yields
no fold and no shedding record, and exact restoration reproduces the complete record
byte for byte. At the higher scope, retention commits at cut $56$, intervention
occurs at $58$, the changed response arrives at $59$, and the next outer fold begins
at $60$: removing the higher retained coordinate blocks the offer, restoring it
recovers the admitted construction, local coincident traces fail, and action-origin
retention carries its authentic source action registry and commitment evidence.


== Passive observation, interrogation and operational mindfulness <subsec:query-mindfulness>


#aod-paragraph[Setup.]
A passive observation reads a committed state after the transition and is
not an input to $cal(U)$. Interrogation is instead an explicit
perturbation $q_k$, with the observation on which it depends already
committed through $k$. Queried and unqueried inputs are distinct
perturbation families; an observer record alone cannot change execution.


#aod-paragraph[Derivation.]
For this specialization, the operative boundary of #mainequation("main:eq:operative-self")
is established by the matched causal criterion and remains stable over the
observation window. Consider a reflexive query $q_k = - J_k$, with current
observed at $k$ and response at $k + 1$. For constant forcing
$b = A + g sum r_e$, #eqref("eq:awareness-response") becomes

$ J_(k + 1) = ( 1 - frac(1, p) ) J_k + frac(b, p), wide J_(k + 1) - b = ( 1 - frac(1, p) ) (J_k - b). $ <eq:mindfulness-stability>

Its constant-forcing convergence holds exactly when $p > 1 slash 2$. At $p = 1$
and $b = 1$, every subsequent current is exactly one while the declared H1
and hinge task continues. An extra delay using $J_(k - 1)$ instead has a
different recurrence and can oscillate. Its query retains the source cut
$k - 1$; the initial history value is declared before the first query.
Variable forcing cannot silently
inherit the constant-forcing conclusion.


#aod-paragraph[Specialization.]
Operational mindfulness denotes this stable reflexive re-addressing of an
already operative state of this model while task dynamics continue.


#aod-paragraph[Falsification.]
A query without a committed observation is incomplete. Stability alone
does not establish provenance or the earlier causal operativity witness.


#aod-provenance[#eqref("eq:awareness-response")\;
#mainequation("main:eq:causal-update")\;
#eqref("eq:mindfulness-stability").]



=== Query and mindfulness executions <manual:m2-query-mindfulness>

A passive observer reads after each committed transition; interrogation supplies an
explicit separate input $q$ referencing a committed observation cut and alters the
perturbed execution, so it is never counted as passive tracing. Operational
mindfulness requires the operative boundary to be established prior to stabilization.
For $p = 1$, constant retained forcing $b = 1$, and $q_k = - J_k$, initial current
$3$ transitions to $1$ and remains $1$ while H1/fibre transitions continue, consuming
$J_k$ committed at $k$ to update cut $k + 1$. Both the delayed control $J_(k - 1)$
and the boundary pressure $p = 1 slash 2$ fail the constant-forcing stabilization
bound $p > 1 slash 2$ derived in #eqref("eq:mindfulness-stability"). The delayed
control declares initial history $J_(32) = 0$ and starting current $J_(33) = 3$: its
first query cites cut $32$ and the cut-$34$ query consumes $J_(33) = 3$ citing cut
$33$, retaining each consumed observation cut.


== Preserved example ladder and source status

The original A0–A18 examples share the constructors of
#secref("sec:m2-awareness-ladder") and its shared runner
#raw("manual/scripts/aod_awareness.py")\; their witness and control roles remain
explicit below.

#aod-uncaptioned-longtable[#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (12.00fr, 36.00fr, 40.00fr),
    align: (left, left, left),
    table.header(
      toprule,
      [Tier], [Construction], [Current witness or control],
      midrule,
    ),
    [A0], [Inherited closure and temporal interfaces], [Exact native source binding and inherited suite],
    [A1], [Passive trace], [Identical state/event bytes, observation separated],
    [A2], [Structural ancestry], [Closure memory without retention effect],
    [A3], [Matched channel operativity], [Matched pressure families, removal/restoration],
    [A4], [Attention separation], [Present attention one, retention effect false],
    [A5], [Persistence window], [Surviving relation with and without later gain],
    [A6], [Polycadence], [Lock, nonzero bias, unequal cadence and jitter],
    [A7], [Crescendo/recovery], [Operative-source counts $(1,2,3,0,3)$],
    [A8], [Later contact/fold/chain], [Two separate causal interventions and B2 offer],
    [A9], [Ternary boundary roles], [SELF/BETWEEN/NOT-SELF with distinct Null type],
    [A10], [Indexical/shared labels], [#emph[I] under node renaming; impostor rejection],
    [A11], [Sensor–motor], [Issued command and admitted channel],
    [A12], [Proprioception], [Bound return projection and later residual effect],
    [A13], [CPU/subnet], [Operative interface and separate operation-count proxy],
    [A14], [Learning], [Persistent $(5,6,7)$ versus removed $(4,4,4)$],
    [A15], [Reflexive interrogation], [Explicit query perturbation with prior observation],
    [A16], [Operational mindfulness], [Exact stabilization under stated hypotheses],
    [A17], [Fold/expose/carriage], [Inner identities survive; higher retained pair passes],
    [A18], [Recurrent other/subnet], [Separate admitted peer and repeated contact prefixes],
    bottomrule,
  )
}]


The forty-seven new input rows have identities #raw("R04-NEW-001") through
#raw("R04-NEW-047"). Their source, scope, record class, phase type,
control/trace/perturbation fields, expected exact result and falsification
condition are included in the JSONL data. They are newly authored witnesses.
The separate nineteen-row historical source roster remains
#raw("HOLD_MISSING_AUTHENTIC_SOURCES"). No original script was reconstructed
from a basename or a former runtime, and these new executions do not satisfy
historical rerun rows.


== Iterated octave carriage, rational densities and discrete REOS fixtures <sec:m2-octaves-reos>


#aod-paragraph[Setup.]
To preserve the forty-seven frozen R04 witness rows byte-for-byte, the companion
exact-rational runner #raw("manual/scripts/aod_awareness_octaves_reos.py")
imports #raw("aod_awareness.py") and #raw("aod_native_closure_wave.py")
directly and executes ten additive witness and hostile-control rows
(#raw("M2-OCT-001") through #raw("M2-OCT-010")) stored in
#raw("manual/data/awareness/awareness_octave_reos_cases.jsonl"):

#pad(left: 1.5em, right: 1.5em)[#set text(size: 9.5pt); #raw("python3 manual/scripts/aod_awareness_octaves_reos.py --check-data")]

These D0 exact internal fixtures instantiate
#mainequation("main:eq:awareness-iterated-carriage"),
#mainequation("main:eq:awareness-cell-density") and
#mainequation("main:eq:awareness-reos-response") strictly in $bb(Z)$ and
$bb(Q)$.


#aod-paragraph[Derivation.]

- #emph[Four-octave chain carriage, audited top-down exposure and hostile
  descendant tampering] (#raw("M2-OCT-001")–#raw("M2-OCT-003"),
  #raw("M2-OCT-008")–#raw("M2-OCT-010")): Extending the $B_0 arrow.r B_1 arrow.r B_2$
  carriage of #secref("sec:m2-crescendo") by one further binary chain fusion yields
  a certified $B_3$ outer fold spanning four occupied octaves
  ($B_0 : 2, thin B_1 : 2, thin B_2 : 2, thin B_3 : 1$; $N_(upright("cell")) = 7$, $N_(Qfour) = 1$,
  octal address span $mono("00")_8 arrow.r mono("06")_8$) with independent
  removal–restoration operativity at both $B_1$ and $B_2$. Offering a
  hostile same-scale fold at $B_2$ over scale-$2$ inner waves is rejected
  (#raw("M2-OCT-002")). Under positive shedding surplus ($X = 1$, route
  #raw("exoshedding")), top-down exposure on $B_3$ traverses the exposed
  $B_3 arrow.r B_2 arrow.r B_1 arrow.r B_0$ certificates, verifies all distinct $B_2$,
  $B_1$ and $B_0$ descendant identities, derives the post-peel active octave
  $2$ from the remaining active cells, and reproduces the shedding digest on
  exact restoration (#raw("M2-OCT-003")). Tampering with the exposed $B_2$
  structure either by duplicating the first $B_1$ descendant and dropping its
  peer (#raw("M2-OCT-008")) or by keeping exact cardinality two while
  substituting a distinct valid unrelated $B_1$ wave (#raw("M2-OCT-009")) is
  rejected. Comparing the top fold's provenance digest against eight
  counterfactual runs that reuse the same sequential slot tag
  (#raw("slot:900029")) for eight different parent pairs proves that sequential
  slot IDs do not identify lineage and keeps emitted shedding surplus ($1$)
  separate from unobserved upward recipient admissions ($0$,
  #raw("M2-OCT-010")).
- #emph[Event-derived rational field densities, REOS shadow prices and
  passive observation] (#raw("M2-OCT-004"), #raw("M2-OCT-006"),
  #raw("M2-OCT-007")): Across twenty committed transitions alternating opposed
  operative channels $(+ 1, - 1)$, passive boundary tracing leaves state and event
  bytes identical (#raw("trace_equal=true")) and net signed flux cancels
  ($rho_(upright("flux")) = 0$) while both net-current step variation
  ($rho_(upright("trans"))^(Delta J) = 1$) and unsigned channel-contribution transport
  ($rho_(upright("trans"))^(upright("ch")) = 1$) remain strictly positive; on a simultaneous
  opposing-channel probe ($+ 1$ and $- 1$ active together),
  $rho_(upright("trans"))^(Delta J) = 0$ separates cleanly from
  $rho_(upright("trans"))^(upright("ch")) = 2$. A certified six-closure outer wave committing
  inside the twenty-cut window yields five derived reference reclosures across
  window-width controls $kappa^lr((2)) = bar.v omega bar.v in brace.l 10, 20 brace.r$
  ($rho_(upright("bip"))(10) = 3 slash 10$, $rho_(upright("bip"))(20) = 1 slash 4$,
  $lambda_(kappa^lr((2)))(rho_(upright("bip")) ; 10, 20) = 1 slash 200$), and two validated
  #raw("SheddingRecord") commitments bound to executed states and events yield
  $rho_(upright("shed"))(10) = 1 slash 5$, $rho_(upright("shed"))(20) = 1 slash 10$ and
  $lambda_(kappa^lr((2)))(rho_(upright("shed")) ; 10, 20) = 1 slash 100$. Across two
  capacity-bounded admission runs ($kappa^lr((1)) in brace.l 4, 8 brace.r$) over seven admitted
  native $B_0 dots.h B_3$ cells, occupancy drops from $4 slash 4 = 1$ to $7 slash 8$
  ($rho_(Qfour) = 7 slash 16$), giving exact shadow price
  $lambda_(kappa^lr((1)))(rho_(upright("cell")) ; 4, 8) = 1 slash 32$. Zero control variation
  ($kappa^lr((2))_1 = kappa^lr((2))_2 = 20$, #raw("M2-OCT-006")) and unmatched pressure
  variation ($p = 1$ versus $p = 2$, #raw("M2-OCT-007")) are rejected.
- #emph[Common-prefix faithful replay versus response-sensitive live-return divergence]
  (#raw("M2-OCT-005")): After an identical neutral prefix cut ($k = 34$) and the
  same issued command $u = 2$, faithful replay of the identical certified
  two-traversal return ($y = 2$, $r = 0$) reproduces execution bytes identically
  (#raw("faithful_replay_equal=true")), whereas a live four-traversal return
  ($y_(upright("live")) = 4$, $r_(upright("live")) = 2$) supplies a positive
  matched response-sensitive replacement witness yielding next current $J = 2$
  and H1 continuation $(2, 3)$, diverging from the fixed two-traversal playback
  tape ($y_(upright("play")) = 2$, $r_(upright("play")) = 0$, $J = 0$, $(2, 0)$).
  By contrast, the matched equal-readout negative control verifies that two
  distinct certified returns with disjoint event identities on H1 paths
  $(0, 1, 0)$ and $(0, 2, 0)$ (same readout $y = 2$ and residual $r = 1$, each
  individually operative under removal) produce identical continuations across
  cuts $35 dots.h 38$, confirming that distinct certified return provenance
  alone does not force continuation divergence.


#align(center)[
#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (15.00fr, 10.00fr, 33.00fr, 42.00fr),
    align: (left, left, left, left),
    inset: (x: 3.5pt, y: 3.0pt),
    table.header(
      toprule,
      [Fixture], [Kind], [Scope / Control], [Exact measured outcome],
      midrule,
    ),
    [#raw("M2-OCT-001")], [positive], [$B_0 arrow.r B_1 arrow.r B_2 arrow.r B_3$], [$N_(upright("cell")) = 7$, $mono("00")_8 arrow.r mono("06")_8$, $B_3$ admitted],
    [#raw("M2-OCT-002")], [hostile], [Same-scale $B_2$ fold], [#raw("REJECT") ($r_(upright("outer")) lt.eq r_(upright("inner"))$)],
    [#raw("M2-OCT-003")], [positive], [Audited $op("Expose")^(arrow.b)$ on $B_3$], [$X = 1$, all $B_2 slash B_1 slash B_0$ IDs exact, top $= 2$],
    [#raw("M2-OCT-004")], [positive], [Event-derived densities & REOS], [$rho_(upright("flux")) = 0$, $lambda_(kappa^lr((1))) = 1 slash 32$, $lambda_(kappa^lr((2)))(rho_(upright("bip"))) = 1 slash 200$],
    [#raw("M2-OCT-005")], [positive], [Faithful replay vs. live ($u = 2$)], [Faithful exact; live $(2, 3)$ vs. tape $(2, 0)$],
    [#raw("M2-OCT-006")], [hostile], [$kappa^lr((2))_1 = kappa^lr((2))_2 = 20$], [#raw("REJECT") (zero control variation)],
    [#raw("M2-OCT-007")], [hostile], [Unmatched $p = 1$ vs. $p = 2$], [#raw("REJECT") (unmatched intervention)],
    [#raw("M2-OCT-008")], [hostile], [Duplicated $B_1$ after expose], [#raw("REJECT") (lost $B_1$ descendant ID)],
    [#raw("M2-OCT-009")], [hostile], [2 individually valid sub. $B_2$], [#raw("REJECT") ($B_1$ parents differ)],
    [#raw("M2-OCT-010")], [positive], [#raw("slot:900029") & 8 parent pairs], [$(50200, 30099) dots.h (50207, 30099)$; emitted $1$],
    bottomrule,
  )
}
]


=== Worked single-lineage chain and open observational boundaries <sec:m2-single-lineage-chain>

Main supplies the distinctions, relations and motif admission conditions
(#mainequation("main:eq:frg-return-relation"),
#mainequation("main:eq:frg-identity-two-gate"),
#mainequation("main:eq:fold-outer-closure"),
#mainequation("main:eq:expose-inner-lineage"),
#mainequation("main:eq:shedding-excess"),
#mainequation("main:eq:exoshedding-lift")); the companion native executable trace
belongs to the separate #raw("AOD-Net") repository (#raw("kernel/sadar_chain_trace.dec"),
803-byte deterministic output SHA-256
#raw("de1a7f35468d6f65dd36df74d4f9a37ae1209074e084a932e245f41b1ea4887d"),
reported in #raw("AOD-Net") across VM, serialized IR, JIT, AOT, Stage 2 and Stage 3).
Within this repository, that #raw("AOD-Net") trace is a carried external-repo
provenance record and is not replayed locally by
#raw("aod_awareness_octaves_reos.py --check-data") (which locally executes
#raw("M2-OCT-001")–#raw("M2-OCT-010")). This Manual records how one single fold
lineage distinguishes the constructions and marks exactly what remains open to
observation.


#aod-paragraph[Single-lineage chain (#raw("900029"), cuts 176–275).]
Tracing one continuous native history over two sensory ports (port 50 cues and
port 30 board contact) and two competing motors ($77$ and $88$) follows the
exact same $B_4$ fold #raw("900029") (bound parents
#raw("[900027, 900028]"), provenance hash #raw("20104184133708")) from parent
admission through motor selection, shedding exposure and reclosure:


#align(center)[
#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (8.00fr, 34.00fr, 58.00fr),
    align: (right, left, left),
    inset: (x: 3.5pt, y: 3.0pt),
    table.header(
      toprule,
      [Cut], [Native intervention / event], [Observed outcome on lineage #raw("900029")],
      midrule,
    ),
    [176], [Exclude vs. restore $B_3$ parent #raw("900028")], [29 folds; #raw("900027") and #raw("900028") active for motor 88],
    [187], [Lesson 17 return on motor 88], [Intact/restored offer $B_4$ #raw("900029") ($c = 1$, inactive); excluded stays at 29],
    [198], [Lesson 18 return on motor 88], [Intact/restored activate $B_4$ #raw("900029") ($c = 2$, active); excluded stays at 29],
    [242], [Passive two-port score decomposition], [Motor 88: joint $454$, port 50 $36$, port 30 $12$, neither $0$, excess $406$],
    [252], [Ticket 23 motor choice ($[77, 88]$)], [Intact/restored choose $88$ ($454$); excluding #raw("900029") flips to $77$ ($424$)],
    [253], [Negative return ($- 1$) on ticket 23], [$op("Expose")^(arrow.b)$ emits surplus $2$ (load $6$, cost $4$, recipient unobserved); $B_3$ intact],
    [275], [Two positive returns on motor 88], [Exact same #raw("900029") recloses ($c = 2$, hash #raw("20104184133708"))],
    bottomrule,
  )
}
]


#aod-paragraph[Distinguishing slot IDs, ring returns, cadence and downstream scope.]

- #emph[Sequential slot reuse and parent-ancestry checks]: In
  #raw("M2-OCT-009"), both substitute $B_2$ waves validate individually and
  preserve $B_0$ ancestry and cardinality 2; rejection occurs specifically
  because their $B_1$ parents differ from the committed ancestry. Likewise,
  because #raw("AOD-Net") allocates fold numbers sequentially, excluding
  #raw("900028") at cut 176 leaves slot 29 open; across eight counterfactual
  runs pairing port 50 contacts $50200 dots.h 50207$ with port 30 contact
  $30099$, all eight runs reuse numeric slot #raw("900029") for the eight
  distinct ordered parent pairs $(50200, 30099) dots.h (50207, 30099)$ with eight
  distinct provenance hashes (#raw("M2-OCT-010")). The same slot can therefore
  carry a different motif, and numeric slot identity alone cannot establish
  lineage continuity.
- #emph[Emitted surplus with unobserved recipient admission and open
  directed-return question]: At cut 253, #raw("900029") emits exact surplus
  $2$ while its $B_3$ parents remain byte-identical, with recipient
  admission unobserved (#raw("emitted_surplus = 2"),
  #raw("observed_recipient_admissions = 0")). Likewise, the exact joint-port
  excess of $406$ ($454 - (36 + 12) = 406$) is exact cross-fold arithmetic
  on the active window and does #emph[not] yet demonstrate a directed ring
  return or SADAR respooling to symmetry. The directed-return question stays
  open until interrupting a traced return across a chosen boundary changes a
  later pairing and restoring that return recovers the pairing. By comparison,
  the earlier #raw("AOD-Net") Tic-Tac-Toe kernel (#raw("game/net.dec"))
  supplies a positive contact-residual control: zeroing one cell's measured
  contact residual flipped the next move from cell 3 to cell 0, and restoration
  recovered cell 3.
- #emph[Pure cadence separated from window eviction and disabled-port
  control]: Inserting filler contacts into the 32-contact window confounds
  cadence lag with contact eviction. Preserving all nine sensory contacts and
  varying only the placement of maintenance (#raw("rest")) steps yields exact
  inter-port lags of $8, 9, 32$ and $40$ cuts with identical score ($548$),
  excess ($484$) and active $B_4$ fold (#raw("900014")); this bounded
  invariance confirms that pure maintenance-step lag does not by itself trigger
  phase respooling in the current kernel. Separately, a dedicated disabled-port
  regression verifies that contacts arriving on an inactive port (port 99) now
  learn $0$ folds and $0$ base routes with $0$ score shift upon
  restoration (closing a defect in which 23 folds learned while port 99 was
  inactive took effect immediately on restoration).
- #emph[Volume II scope boundary]: These awareness and net witnesses do
  not supply a Matter I physical witness; Manual Volume II requires its own
  Matter I witness before drawing any elemental fusion conclusion from this work.


=== Worked interactive Hot Marie decision and native profile <sec:awareness-hot-marie-inquiry>

#aod-paragraph[Setup and provenance.]
The companion exact-rational importer
#raw("manual/scripts/aod_awareness_hot_marie_inquiry.py") binds one compact
replayable #raw("AOD-Net") interactive Hot Marie record and three
relation-destroying hostile controls (#raw("M2-INQ-001") through
#raw("M2-INQ-004")) stored in
#raw("manual/data/awareness/awareness_hot_marie_inquiry_cases.jsonl") to the
separate #raw("rpoyau/aod-net") repository at commit
#raw("2573dbd612efde02e1e7fb7d11f67667589e4f77") (branch
#raw("v5/interactive-inquiry-and-growth"), tree
#raw("64e0251dff6649c04a75c2b3c7c1d43bffaf2f1a"), unmodified
#raw("kernel/unified.dec") SHA-256 #raw("62eef94152505613"),
#raw("kernel/unified_daemon.dec") SHA-256 #raw("5be10868bec2bd14"),
#raw("marie/fixtures/patterns.json") SHA-256 #raw("4ea8dd61c61614c1"), and
#raw("rpoyau/aod-dec") commit #raw("0f818cbf796fb92a")):

#pad(left: 1.5em, right: 1.5em)[#set text(size: 9.5pt); #raw("python3 manual/scripts/aod_awareness_hot_marie_inquiry.py --check-data")]

Within this repository, the #raw("AOD-Net") daemon session counts are carried
external-repo provenance records and the live daemon binary is not replayed
locally by #raw("aod_awareness_hot_marie_inquiry.py --check-data") (which
locally executes exact-rational arithmetic, provenance-binding, bound
$B_0 arrow.r B_1$ ancestry/exposure and relation-destroying admission checks on
#raw("M2-INQ-001")–#raw("M2-INQ-004")). Existing Main definitions supply the
operativity, fold/expose lineage, density/REOS, cadence and motif admission
premises by reference (#mainequation("main:eq:awareness-active"),
#mainequation("main:eq:awareness-iterated-carriage"),
#mainequation("main:eq:fold-outer-closure"),
#mainequation("main:eq:expose-inner-lineage"),
#mainequation("main:eq:awareness-cell-density"),
#mainequation("main:eq:awareness-reos-response"),
#mainequation("main:eq:cadence-ratio"),
#mainequation("main:eq:relational-time")). Candidate membership comes strictly
from the learner's own #raw("PORT_INQUIRY_MEM") reference store and observed
physical touches; action and correction codes come from the native learner
motor readout (#raw("learner_native_motor")); spoken lines come from a pure
post-decision template renderer whose muting preserves the #raw(".t3b")
checkpoint byte-for-byte (#raw("62f26edf03a7f6a1")); and episode warrants are
checked externally by the independent post-hoc scorer.

#aod-paragraph[Worked decision, revision and fresh-pupil transfer (#raw("M2-INQ-001")).]
After touch 1 at $(2, 7)$ returns #raw("SAFE") (cut $2782$, $B_1$ fold
#raw("900035"), score $10 = 6 + 4$), exactly two candidates remain compatible:
#emph[Liz] (#raw("pilot-17")) and #emph[Jo] (#raw("shuffled-43")). Before
touch 2 at $(9, 5)$, the learner commits distinct forecasts from its learned
memory: #emph[Liz] predicts #raw("SAFE") and #emph[Jo] predicts #raw("COLD").
At cut $2808$ (session #raw("r04_five_cand_liz_safe_safe"), $1$ additional
touch, $0$ tutor turns), the native net selects probe motor #raw("1591") at
$(9, 5)$ with score $11 = 5 + 6$ ($B_0$ plus active $B_1$ fold #raw("900020"),
inner ports $[81, 82]$, inner contacts $[81002, 82000]$, commit cut $95$,
lineage hash #raw("23156647700672")). Under reply #raw("SAFE"), native
correction keeps #emph[Liz] (motors #raw("1621/1631"), folds
#raw("900125/900127")), rules out #emph[Jo] (motors #raw("1620/1630"), folds
#raw("900113/900115"), rendered utterance: #emph["I expected COLD for Jo at
row 9, column 5. I felt SAFE. My forecast was wrong. I would rule out Jo."]),
and names #emph[Liz] at cut $2816$ (motor #raw("1601"), score $21$). Under
reply #raw("COLD") from the same pre-touch state (session
#raw("r04_five_cand_jo_safe_cold"), cuts $2961 arrow.r 2987 arrow.r 2995$),
native correction rules out #emph[Liz] (folds #raw("900163/900165")), keeps
#emph[Jo] (folds #raw("900109/900111")), and names #emph[Jo] (motor
#raw("1604")). In a separate two-daemon teach-back run with the tutor
disconnected during examination, an independent fresh pupil (zero inherited
routes or folds) faces withheld #raw("pilot-29") versus #raw("heldout-43") at
$(3, 8)$ (both #raw("COLD")), commits distinct forecasts at $(3, 9)$
(#raw("CandA_pilot-29"): #raw("COOL"), #raw("CandB_heldout-43"): #raw("COLD")),
natively probes $(3, 9)$ at cut $3170$ (motor #raw("1591"), score $20 = 12 + 8$,
fold #raw("900058")), receives #raw("COOL"), rules out #raw("CandB_heldout-43"),
and names #raw("CandA_pilot-29") at cut $3178$ ($1$ physical touch, $0$ exam
tutor turns; full-explanation arm $18 slash 18$ versus facts-only $0 slash 18$
and shuffled explanations $0 slash 18$).

#align(center)[
#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (14.00fr, 10.00fr, 34.00fr, 42.00fr),
    align: (left, left, left, left),
    inset: (x: 3.5pt, y: 3.0pt),
    table.header(
      toprule,
      [Fixture], [Kind], [Scope / Control], [Exact measured outcome],
      midrule,
    ),
    [#raw("M2-INQ-001")], [positive], [Hot Marie + pupil + profile], [Cuts $2782 arrow.r 2816$; #raw("900020") $11 arrow.r 5 arrow.r 11$; $rho_(upright("cell")) = 245 slash 12288$],
    [#raw("M2-INQ-002")], [hostile], [Substituted outer $B_0$ parent], [#raw("REJECT") (outer cert must bind inner lineage)],
    [#raw("M2-INQ-003")], [hostile], [Bare $1:2$ name without traces], [#raw("REJECT") (bound component traces required)],
    [#raw("M2-INQ-004")], [hostile], [Aliased inner $B_0$ as outer $B_1$], [#raw("REJECT") (outer scope must have higher scale)],
    bottomrule,
  )
}
]

#aod-paragraph[Native profile, causal fold check, cadence controls and family gate.]
At the terminal cut $2816$ of #raw("r04_five_cand_liz_safe_safe"), accepted
episode observations are $2$ physical touches ($20$ learner memory reads, $0$
tutor turns) after $520$ credited hits and $82$ misses; occupied cells are
$B_0 = 895 slash 32768$ ($rho_(B_0) = 895 slash 32768$), active
$B_1 = 85 slash 16384$ ($405$ allocated, $320$ inactive),
$N_(upright("cell")) = 980 slash 49152$ ($rho_(upright("cell")) = 245 slash 12288$,
$N_(Qfour) = 62$, $rho_(Qfour) = 245 slash 248$, octal span
$mono("00")_8 arrow.r mono("1723")_8$), with boundary window $(2752, 2816]$
($bar.v omega bar.v = 64$, $0$ frozen returns, $0$ frozen reclosures). Masking
$B_1$ fold #raw("900020") on a frozen copy drops motor #raw("1591") score from
$11$ to $5$ ($Delta = - 6$) and exact restoration recovers $11$. On the same
unmodified daemon under seeded $3 slash 4$ periodic drive, joint $B_1$ fold
#raw("900000") votes at presentations $[0, 12, 24, 36, 48]$ (mask delta $18$),
shifts to $[3, 15, 27, 39, 51]$ under $+ 1$ phase advance and $[0, 15, 30, 45]$
under detuned $3 slash 5$; across $60$ post-checkpoint presentations,
continued modulation yields $5$ additional closures, low clamp $(0, 0)$ yields
$0$ and high clamp $(1, 1)$ yields $60$ (separating driven recurrence from
endogenous oscillation); and an explicit native-cut lag sensor yields
$32 slash 32$ tie-free accuracy against $0 slash 32$ tie-free ($32$ ties) on
the constant-sensor control. Finally, projecting these daemon histories to the
named Main families $1:2$, $3:3$ and $3:4$ returns #raw("missing_premise"):
native fold records bind $B$-rung parent contacts and commitment cuts without
supplying an owner-bound ordered component/shell plus independent outer-closure
construction, and all three relation-destroying admission attempts
(#raw("M2-INQ-002")–#raw("M2-INQ-004")) fail #raw("AdmissionError").


#aod-paragraph[Falsification.]
Any non-rational approximation, trace-induced byte drift, prescribed non-event
count, acceptance of a same-scale fold, duplicated or substituted descendant
identity, conflation of sequential slot IDs with lineage provenance, claim of
unobserved surplus admission or ring-return closure, zero-variation REOS
quotient, substituted outer parent, bare $p:q$ family name, aliased inner-as-outer
return, or unauthorized named-family admission from net histories fails
#raw("--check-data"), #raw("tests/test_awareness_octaves_reos.py") and
#raw("tests/test_awareness_hot_marie_inquiry.py").


#aod-provenance[#mainequation("main:eq:awareness-state-factorization")\;
#mainequation("main:eq:retained-rebalancing")\; #mainequation("main:eq:awareness-active")\;
#mainequation("main:eq:awareness-operative-set")\;
#eqref("eq:awareness-response")\; #eqref("eq:awareness-causal-difference")\;
#mainequation("main:eq:operative-self")\; #eqref("eq:action-return-retention")\;
#eqref("eq:awareness-shedding-bridge")\;
#eqref("eq:awareness-conditioned-shedding")\;
#mainequation("main:eq:awareness-carriage")\; #eqref("eq:mindfulness-stability")\;
#mainequation("main:eq:awareness-iterated-carriage")\;
#mainequation("main:eq:awareness-cell-density")\;
#mainequation("main:eq:awareness-reos-response")\;
#mainequation("main:eq:closure-phase")\; #mainequation("main:eq:wave-identity")\;
#mainequation("main:eq:cadence-ratio")\; #mainequation("main:eq:relational-time")\;
#mainequation("main:eq:fold-outer-closure")\; #mainequation("main:eq:expose-inner-lineage")\;
#mainequation("main:eq:frg-return-relation")\; #mainequation("main:eq:frg-identity-two-gate")\;
#mainequation("main:eq:shedding-excess")\; #mainequation("main:eq:exoshedding-lift").]



== Five-boundary matched-state operativity D.E.C. walk <manual:m2:dec-operativity-walk>

#aod-paragraph[Setup and engine verification (#raw("RC-034")).]
Declare the complete-state boundary stack across native integer cuts $23 arrow.r 34$:

#math.equation(block: true, numbering: none, $ B_(upright("shared")) arrow.r B_(S^+) arrow.r B_(S^(- e)) arrow.r B_(upright("sensor")) arrow.r B_(upright("hold")). $)

Vector #raw("RC-034") (#raw("dec_awareness_matched_operativity")), verified by
#raw("python3 -B -m manual.engine --sector boundary_sadar") and
#raw("aod-core --verify-vectors --check-zero-float") against
#raw("manual/data/boundary_sadar/awareness_operativity_dec_walk.csv"), executes the
matched-state counterfactual walk in exact zero-float rational arithmetic without
substituting a numeric zero for structural absence: at cut $23$
($B_(upright("shared"))$), recurrent minus independent flux yields $r_e = 3 - 2 = 1$;
at cut $24$, $S_(24)^+ = (X_(24) , M_(24)^C , brace.l r_e = 1 brace.r )$ retains $r_e$
whereas $S_(24)^(- e) = (X_(24) , M_(24)^C , emptyset )$ removes it structurally; at
cut $33$, both lanes share $(X_(33) , M_(33)^C )$; and strictly later at cut $34$,
$p = 1$ routes $S_(34)^+$ to branch $0001$ ($J = 1 slash 1$) and $S_(34)^(- e)$ to
$0010$ ($J = 0 slash 1$), witnessing $op("Op")_e^(O, H) (S_(33) ) = 1$. For $p = 2$,
$J_(34)^+ = 1 slash 2$; passive #raw("ReadOnly") coupling ($q = 0$) perturbs the
cavity by $0 slash 1$, active query ($q = 1$ at $p = 1$) shifts current to
$J_(34) = 2 slash 1$, and the nineteen-row historical roster stays quarantined at
$B_(upright("hold"))$ (#raw("HOLD_MISSING_AUTHENTIC_SOURCES")).


#figure(
  kind: image, [
#include "../../lib/figures/manual/awareness_matched_operativity_feynman.typ"
  ],
  caption: [Boundary-Feynman matched-state operativity walk $S_k^+ = (X_k , M_k^C , R_k )$ versus structural removal $S_k^(- e) = (X_k , M_k^C , R_k without brace.l R_e brace.r )$, strictly-later cut-$34$ branching, and passive sensor zero-perturbation wall (#raw("RC-034"), #raw("awareness_operativity_dec_walk.csv")).],
) <fig:manual-awareness-matched-feynman>


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/awareness_operativity_dec_walk.csv",
  columns: (0.48fr, 1.56fr, 1.66fr, 0.62fr, 0.66fr, 0.62fr, 0.92fr, 0.48fr, 3.00fr),
  align: (right, left, left, center, center, center, right, center, left),
  size: 7.0pt,
  inset: (x: 2.2pt, y: 2.9pt),
  headers: (
    [Cut $k$], [Branch mode], [State $S_k$], [$v$], [$e$], [$v_e$], [$J_k$], [$op("adm")$], [Route / operativity audit],
  ),
  cells: (
    "cut_k",
    (kind: "raw-wrap", col: "branch_mode"),
    (kind: "raw-wrap", col: "state_S"),
    (kind: "raw", col: "vertex_v"),
    (kind: "raw-wrap", col: "edge_e"),
    (kind: "raw", col: "target_ve"),
    (kind: "raw-wrap", col: "current_J"),
    "adm",
    (kind: "raw-wrap", col: "route_outcome"),
  ),
)
  ],
  caption: [Engine-bound matched-state retained-relation operativity and passive-sensor D.E.C. ledger (#raw("RC-034"), live from #raw("awareness_operativity_dec_walk.csv")).],
) <tab:manual-awareness-dec-ledger>

