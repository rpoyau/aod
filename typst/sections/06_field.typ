// Native Typst port of sections/06_field.tex (verbatim scientific content).
#import "../preamble.typ": *

= Field and SADAR <sec:stokes-sadar-harmonic>
#aod-anchor(<sec:afc-stokes-seed>)
#aod-anchor(<subsec:afc-stokes-identity>)

The finite flux and response constructions retain their declared channel histories.
For a committed value trace of #eqref("eq:wave-identity"), the harmonic
representation begins at #eqref("eq:fourier-transform").

== Typed finite flux


#aod-paragraph[Setup.]
AFC declares normalized memory $p_i^(upright("mem")) gt.eq 0$, $sum_i p_i^(upright("mem")) = 1$,
and a stochastic kernel $P$. A$Omega$D separately resolves pressure-bearing
values of admitted returned channels. Keep their types explicit:

$ phi.alt^(upright("AFC"))_(i j) = p_i^(upright("mem")) P_(i j) - p_j^(upright("mem")) P_(j i) , wide phi.alt^(upright("AOD"))_(i j) (B) = p^D_(i j) (B)A_(i j) (B). $ <eq:flux-types>

Each normalized product lies in $[0,1]$, hence
$bar.v phi.alt^(upright("AFC"))_(i j) bar.v lt.eq 1$. A$Omega$D pressure-bearing channel values
use their declared count domain. Orientation reversal of a
fixed antisymmetric flux changes its sign. A separately constructed reverse
channel retains its own directional RCD and need not have the same magnitude.


#aod-paragraph[Joint invariance.]
For a relabelling $g$, $p^(upright("mem"))_(g i) = p^(upright("mem"))_i$ and
$P_(g i,g j) = P_(i j)$ imply $phi.alt^(upright("AFC"))_(g i,g j) = phi.alt^(upright("AFC"))_(i j)$
by substitution. With only kernel invariance, the flux difference is

#math.equation(block: true, numbering: none, $ phi.alt^(upright("AFC"))_(g i,g j) - phi.alt^(upright("AFC"))_(i j) = (p^(upright("mem"))_(g i) - p^(upright("mem"))_i )P_(i j) - (p^(upright("mem"))_(g j) - p^(upright("mem"))_j )P_(j i) , $)

which need not vanish.


#aod-paragraph[Region and boundary.]
Let $V$ be the finite vertex set, $R subset.eq V$, and
$partial R = brace.l (i,j):i in R,j in.not R brace.r$ its oriented cut.

$ op("div")(i;B) = sum_(j in V) phi.alt_(i j) (B). $ <eq:b-scoped-divergence>


=== Finite Stokes


#aod-paragraph[Derivation.]
For either one declared antisymmetric flux type, split the double sum:

$ sum_(i in R) op("div")(i;B) & = sum_(i,j in R) phi.alt_(i j) (B) + sum_(i in R,j in.not R) phi.alt_(i j) (B) \ & = sum_(i in R,j in.not R) phi.alt_(i j) (B). $ <eq:afc-stokes-used>

The internal sum is zero because each ordered pair cancels its reverse and
diagonal entries are zero. Cancellation removes a summed value, not the
two contributing lineage records. The same finite argument holds componentwise.

$ phi.alt^(upright("AOD"))_(i j, AO) (B) = p^D_(i j, AO) (B)A_(i j, AO) (B). $ <eq:afc-flux-ao-resolution>

In the remaining pressure formulas $phi.alt$ abbreviates $phi.alt^(upright("AOD"))$.

#aod-paragraph[Falsification.] Wrong antisymmetry or an omitted boundary channel
breaks the finite identity.


#aod-provenance[#eqref("eq:rcd-coupling"),
#eqref("eq:flux-types"),
#eqref("eq:afc-stokes-used").]




#aod-literature-note[AFC Choices (memory, stochastic kernel, flux) and
Stokes corollary, finite internal-pair cancellation: Poyau #aod-cite("afc"),
Choices 1–5, Corollary 1 and equation (1),
source revision #link("https://github.com/rpoyau/afc/commit/5a25e8bd5bbc3f20ec4413a6b63abc420b7a54cb")[#raw("5a25e8bd5bbc")].]


=== $B$-scoped flux contents <subsec:b-scoped-flux-contents>

Resolve the A$Omega$D channel operands of #eqref("eq:flux-types") on
$B = ( partial F, omega )$.

For a declared path-history family $cal(H)_(i j) (B)$, the path-history pressure is

$ p^D_(i j) (B) = sum_(h in cal(H)_(i j) (B)) C_(3,h) rho^D_(omega ,h) (B). $ <eq:path-history-pressure>

A compressed channel form is licensed only after the declared compression

$ sans("Comp")_(i j) : brace.l (C_(3,h) ,R D_h ,R^(upright("asym"))_h ,A_h ) brace.r_(h in cal(H)_(i j) (B)) arrow.r.bar (C_(3,i j) , rho^D_(i j) ,A_(i j) ). $ <eq:path-history-compression>

Under that declared compression,

$ p^D_(i j) (B) = C_(3,i j) rho^D_(omega ,i j) (B) = C_(3,i j) min ( rho^D_(i j) (B), bar.v omega bar.v_(i j) ) . $ <eq:b-scoped-channel-pressure>

The bare-duration form is the neutral-reflection reduction:

#math.equation(block: true, numbering: none, $ R^(upright("asym"))_(i j) (B) = upright("id") quad arrow.r.double quad rho^D_(i j) (B) = D_(i j) (B). $)

The direction term is

$ A_(i j) (B) = Delta chi^(upright("lag"))_(i j) (B)i_(i j) (B). $ <eq:b-scoped-channel-attention>

The A$Omega$D branch of #eqref("eq:flux-types") gives

$ phi.alt_(i j) (B) = p^D_(i j) (B)A_(i j) (B). $ <eq:b-scoped-flux>

Equivalently,

$ phi.alt_(i j) (B) = C_(3,i j) rho^D_(omega ,i j) (B) Delta chi^(upright("lag"))_(i j) (B)i_(i j) (B). $ <eq:b-scoped-flux-expanded>


#aod-paragraph[Magnitude and direction.]
In #eqref("eq:b-scoped-flux"), $p^D$ is magnitude and $A$ is direction.
Scaling every $p^D$ by $lambda$ at fixed orientation and channel family
scales both $phi.alt$ and its attention sum $bold(upright(A))_F$ by $lambda$.

For a fixed antisymmetric flux on the oriented pair $(i,j)$:

$ phi.alt_(j i) (B) = - phi.alt_(i j) (B), wide phi.alt_(i i) (B) = 0. $ <eq:b-scoped-flux-antisymmetry>

When $i_(i j) (B)$ has components, the antisymmetry and Stokes identity are evaluated componentwise.

The divergence is the sum defined in #eqref("eq:b-scoped-divergence").

Specializing #eqref("eq:afc-stokes-used") to this flux gives

$ sum_(i in R) op("div")(i;B) = sum_(i in R \ j in.not R) phi.alt_(i j) (B). $ <eq:b-scoped-stokes>


#figure(
  kind: image, [
#include "../lib/figures/main/sadar_b_scoped_afc_flux.typ"
  ],
  caption: [SADAR as $B$-scoped A$Omega$D flux.],
) <fig:sadar-b-scoped-afc-flux>



#aod-provenance[#eqnref("eq:afc-stokes-used")\; #eqnref("eq:afc-flux-ao-resolution")\; #eqnref("eq:b-scoped-flux")\; #eqnref("eq:b-scoped-stokes").]



=== Slice flux <subsec:slice-flux>


#aod-definition(title: [Duon slice flux])[
For a declared cut-frame $t$, let

#math.equation(block: true, numbering: none, $ B bar.v_t = ( partial F, brace.l t brace.r ). $)

The duon-current slice flux is the one cut-frame crossing

$ Phi^D_(partial R) (t;B bar.v_t ) = sum_(e in partial R(t)) phi.alt_e (B bar.v_t ). $ <eq:slice-flux>

When the scope is fixed, write $Phi^D_(partial R) (t)$. For raw duon-current content, $phi.alt_e (B bar.v_t ) = epsilon_e C_(3,e)$.
]



=== Window current <subsec:window-current>


#aod-definition(title: [Window duon current])[
The window current is the retained many-frame continuation

$ J^D_(partial R) ( omega ;B) = sum_(t in omega) Phi^D_(partial R) (t;B bar.v_t ). $ <eq:window-current>

When the scope is fixed, write $J^D_(partial R) ( omega )$.
]

The raw capacity crossing count is

$ N^D_(partial R) ( omega ;B) = sum_(t in omega) sum_(e in partial R(t)) C_(3,e) . $ <eq:raw-capacity-crossing-count>

The magnitude current is

$ J^D_(upright("mag")) ( omega ;B) = sum_(t in omega) sum_(e in partial R(t)) p^D_e (B bar.v_t ). $ <eq:magnitude-current>

When the declared boundary/window partitions current status, require

$ J^D_(upright("mag")) = J^D_(upright("in")) + J^D_(upright("out")) + J^D_(upright("pending")) . $ <eq:current-magnitude-split>



=== Moving boundary <subsec:moving-boundary>

For a moving retained boundary, the window may record crossing, sweep, and shedding terms as

$ Phi^D_(partial R,upright("mov")) (t) = Phi^D_(upright("cross")) (t) - Phi^D_(upright("sweep")) (t) + Phi^D_(upright("shedding")) (t). $ <eq:moving-boundary>

Here crossing is duon current crossing the retained boundary, sweep is support swept by boundary motion, and shedding is disturbance that breaks from the retained boundary.


=== Regional boundary template <subsec:regional-boundary-template>

The same boundary/current form applies across familiar region choices. Declare a region, declare $partial R$, and account for current crossing, returning, and remaining pending.


#figure(
  kind: image, [
#include "../lib/figures/main/duon_current_boundary_accounting.typ"
  ],
  caption: [Duon-current boundary accounting.],
) <fig:v39-duon-current-boundary-accounting>



#aod-provenance[#eqnref("eq:duon-current"),
#eqnref("eq:slice-flux"),
#eqnref("eq:window-current"),
#eqnref("eq:moving-boundary").]



== Field count <sec:field-count-sadar-scope>



=== Scope <subsec:field-count-fixed-scope>

Fix a boundary/window scope

#math.equation(block: true, numbering: none, $ cal(B) = ( partial F, omega ). $)

All quantities in this subsection are evaluated with respect to $cal(B)$.


=== Retained field family <subsec:retained-field-family>

Let

#math.equation(block: true, numbering: none, $ cal(F)_(cal(B)) = brace.l F_1 , dots.h ,F_(n_F) brace.r $)

be the retained field family, and define

$ n_F (cal(B)) := bar.v cal(F)_(cal(B)) bar.v . $ <eq:field-count>

Here $n_F$ is retained field count, $T$ is path/account duration or tick count, $m$ is enclosure order in $sans("C")_(2 m)$, and $p$ is rotor or cycle completion period.


=== Returned-current channels <subsec:returned-current-channels>

For $F_i ,F_j in cal(F)_(cal(B))$, write

#math.equation(block: true, numbering: none, $ ADAR_(i arrow.l j) $)

for the returned-current channel from $F_j$ into $F_i$. The diagonal terms are self-return terms; off-diagonal terms are cross-return terms. A retained field family may carry field-ring returned-current relations when $E_(upright("return"))$ is declared on the fixed boundary/window.


=== Field-count term <subsec:field-count-term>

For $n_F (cal(B)) gt.eq 1$, the declared count-weighting model is

$ cal(O)_(partial F) (cal(B)) = n_F (cal(B)) log n_F (cal(B)), $ <eq:field-count-term>

with the logarithm base fixed by the declared calculation. Alias names are
resolved before counting; an isolated monon is not a field. Coupled-field
counting requires at least two resolved organizations.


#aod-paragraph[Calculation split.]
Field-count scaling and shell/enclosure routing are connected by the declared boundary/window, but they are separate calculations:

#math.equation(block: true, numbering: none, $ B arrow.r cal(F)_B arrow.r n_F (B) arrow.r ADAR_(i arrow.l j) arrow.r cal(O)_(partial F) (B) arrow.r SADAR . $)

Shell/enclosure routing fixes

#math.equation(block: true, numbering: none, $ cal(C)_(2 m) & arrow.r X_(upright("shedding")) arrow.r upright("SheddicPath")(X_(upright("shedding")) ), \ upright("SheddicPath") & arrow.r brace.l "rebalancing", "exoshedding", "endoshedding", "redirected support routing" brace.r . $)





#aod-provenance[#eqnref("eq:field-count"),
#eqnref("eq:field-count-term"),
#eqnref("eq:field-organization").]



== Duonic pressure <sec:duonic-pressure-inertia>



=== Scalar burden <subsec:duonic-pressure-scalar-burden>


#aod-definition(title: [Channel pressure])[
Channel pressure is #eqref("eq:b-scoped-channel-pressure") on the declared
compression. Duration participation is #eqref("eq:window-clipped-rho")\;
seat retention has the distinct interface #eqref("eq:support-enclosure-retention").
]


#aod-definition(title: [Duonic pressure])[
The scalar pressure of a field is

$ P^D_F (B) = sum_(e in F(B)) p^D_e (B). $ <eq:duonic-pressure>

It records the retained/clipped duon/trit burden carried on the declared boundary/window; pending overhang is recorded separately by $Q^D$.
]



=== Pressure weighting <subsec:duonic-pressure-weighting>

When $P^D_F (B) > 0$, a normalized orientation $theta_F^(lr((q)))$ may be weighted by scalar pressure to provide scalar factors later used in $bold(upright(A))_F (B)$ in #secref("sec:field:sadar").


=== Inertial burden <subsec:inertial-burden>

Duonic pressure resists change of attention orientation. In the declared inverse-pressure response model with $P^D_F (B) > 0$, a committed perturbing current supplies the next-transition orientation increment:

#math.equation(block: true, numbering: none, $ Delta theta_(F,k + 1)^(lr((q))) = frac(Delta J_(upright("duon"))^(lr((q))), P^D_F (B)). $)



#aod-provenance[#eqnref("eq:b-scoped-channel-pressure"),
#eqnref("eq:window-clipped-rho"),
#eqnref("eq:duonic-pressure").]





== SADAR value operator <subsec:sadar-operator>


#aod-definition(title: [SADAR operator])[
Write $SADARop_B$ for the scalar value operator of SADAR, defined in #secref("subsec:sadar-balance"), on the declared boundary/window $B$. For a retained cycle $C$,

$ SADARop_B (C) = phi.alt_(C, AO) (B) = p^D_(C, AO) (B)A_(C, AO) (B). $ <eq:sadar-operator-cycle>

Expanded,

$ SADARop_B (C) = C_(3,C) rho^D_(omega ,C) (B) thin Delta chi_C^(upright("lag")) (B)i_C (B). $ <eq:sadar-operator-expanded>

For two committed SADAR-coupled recurrent lineages $C_u ,C_v$,

$ SADARop_B (C_u ,C_v ) = phi.alt^(upright("beat"))_(u v, AO) (B) = p^D_(u v, AO) (B)A_(u v, AO) (B). $ <eq:sadar-operator-beat-coupling>

]

If $macron(e)$ is the reversed oriented boundary element of $e$, then

$ SADARop_B (C_(macron(e)) ) = - SADARop_B (C_e ). $ <eq:sadar-orientation-antisymmetry>




== SADAR <sec:field:sadar>
#aod-anchor(<subsec:sadar>)



=== ADAR channel <subsec:adar-channel>


#aod-definition(title: [ADAR])[
ADAR is one local returned-current channel:

$ ADAR_(i j) (B) = (A_(i j) (B),D_(i j) (B),R^(upright("asym"))_(i j) (B)). $ <eq:adar-channel>

Its operands are attention orientation #eqref("eq:b-scoped-channel-attention"),
returned duration #eqref("eq:returned-duration"), and the channel's asymmetric
reflection on $B$.
]



=== SADAR balance <subsec:sadar-balance>


#aod-definition(title: [SADAR])[
SADAR is Symmetric Attention–Duration–Asymmetric Reflection. It is the field's symmetry-chasing returned-current dynamic on a declared boundary/window. For $B = ( partial F, omega )$,

$ SADAR_F (B) = ( ADAR_(i j) (B))_((i,j) in F(B)) . $ <eq:sadar-field>

]

The family retains incidence, phase relation and pressure. Relative balance
uses attention, duration, asymmetric reflection, phase bias, reseating and shedding.


=== SADAR attention vector <subsec:sadar-attention-vector>


#aod-definition(title: [SADAR attention vector])[
The SADAR attention vector is the boundary/window-specific codification of SADAR dynamics. It records pressure-weighted response input of returned duon current on the declared boundary/window:

$ bold(upright(A))_F (B) = sum_((i,j) in F(B)) phi.alt_(i j) (B). $ <eq:sadar-attention-vector>

Equivalently,

$ bold(upright(A))_F (B) = sum_((i,j) in F(B)) C_(3,i j) rho^D_(omega ,i j) (B) Delta chi^(upright("lag"))_(i j) (B)i_(i j) (B). $ <eq:sadar-attention-vector-expanded>

]

The expanded sum substitutes #eqref("eq:b-scoped-flux-expanded")\; pressure and
orientation retain their separate channel types.


=== Phase bias, push/pull, and motion <subsec:phase-bias-motion>

Phase bias is the signed lead–lag imbalance of returned-current channels. Push and pull are signed phase-biased components of the same SADAR attention vector.

#aod-paragraph[Realized motion.]
The pressure-bearing attention vector is an input to the declared update.
Motion is its realized state transition:


$ op("motion")_(F,k + 1) (B) = (S^W_(F,k) ,S^W_(F,k + 1) ), wide S^W_(F,k + 1) = cal(U)^(SADAR)_B (S^W_(lt.eq k) ,S^(times)_(lt.eq k) ,bold(upright(A))_(F, lt.eq k) ). $ <eq:causal-update>

All pressure, lag and directional-duration inputs are committed through
$k$; the response is at $k + 1$. No coordinate is generated by the same
response that consumes it. A zero scalar residual alone does not witness
an admissible closure transition. 
The support triples AO and OA exchange branches; their
oriented signed values obey $A O = - O A$, with the hinge count retained.#aod-anchor(<eq:ao-oa-oriented-value>)


#aod-paragraph[Incident return shift.]
If $bold(upright(A))_F (B) = 0$ and an unmatched incident returned duon $e$ contributes

#math.equation(block: true, numbering: none, $ phi.alt_e (B) = p^D_e (B)A_e (B), $)

then

$ bold(upright(A))_(F + e) (B) = phi.alt_e (B). $ <eq:incident-return-shift>

If a matching return $macron(e)$ is declared and $phi.alt_(macron(e)) (B) = - phi.alt_e (B)$, then

$ bold(upright(A))_(F + e + macron(e)) (B) = 0. $ <eq:matched-return-cancellation>



#aod-paragraph[Short window and high incident current.]
If $bar.v omega bar.v_h < rho^D_h (B)$, then $rho^D_(omega ,h) (B) = bar.v omega bar.v_h$ and $Q^D_h (B) > 0$. For a short window,

#math.equation(block: true, numbering: none, $ p^D_h (B) = C_(3,h) bar.v omega bar.v_h . $)

Many incident histories or large $C_(3,h)$ can still shift the SADAR attention vector when

#math.equation(block: true, numbering: none, $ sum_h p^D_h (B)A_h (B) eq.not 0. $)


The channel-level rate form is

#math.equation(block: true, numbering: none, $ Delta phi.alt_(i j) = p^D_(i j) Delta A_(i j) $)

when retained pressure is fixed across the compared restrictions. Pending overhang separates from clipped pressure:

$ Q^(D,upright("dur"))_(i j) (B) = max ( 0, rho^D_(i j) (B) - bar.v omega bar.v_(i j) ) , $ <eq:duration-overhang>


$ Q^D_(i j) (B) = C_(3,i j) Q^(D,upright("dur"))_(i j) (B). $ <eq:burden-overhang>

A falling field may remain internally balanced relative to its own boundary/window while its SADAR attention vector is phase-biased relative to another declared boundary.


=== Scale-invariant single-field and cluster SADAR <subsec:cluster-sadar-scale-invariant>
#aod-anchor(<subsec:self-cross-return>)
#aod-anchor(<subsec:boundary-relative-simultaneity>)
#aod-anchor(<subsec:sadar-sheddic-route-reference>)
#aod-anchor(<subsec:component-projection>)

#aod-paragraph[Setup.]
Fix any finite admitted field cluster $cal(K) = brace.l F_1 , dots.h , F_M brace.r$ ($M gt.eq 1$)
at fractal rank $r in bb(Z)_(gt.eq 0)$ enclosed by scope $B_r = (partial_T F_(cal(K)) , omega_r )$,
together with concentric outer shell boundaries $S_1 subset dots.c subset S_n$
($B_(r,s) = (partial_T S_s , omega_(r,s) )$). At rank $r = 0$, $cal(K)$ may be declared in the
count-basis fusion form $a":"b":"c"::"L$ (#appref("app:cc-count-compression")), while at higher
ranks $r gt.eq 1$ the central cluster is an admitted recursively folded complex
#eqref("eq:fold-outer-closure"). Each member carries self-return channels $ADAR_(i arrow.l i)$
and, for $M gt.eq 2$, cross-return channels $ADAR_(i arrow.l j)$ ($i eq.not j$); component fields
and enclosing super-fields coexist under boundary-relative simultaneity on their respective scopes
($bold(upright(A))_(F_i) (B_(r,i))$, $bold(upright(A))_(cal(K)) (B_r)$).

#aod-paragraph[Derivation.]
Summing all admitted self-return, intra-cluster cross-return, and core–shell channels on $B_r$
gives the scale-invariant cluster SADAR attention vector

$ bold(upright(A))_(cal(K)) (B_r ) = sum_(i = 1)^M bold(upright(A))_(F_i) (B_(r,i) ) + sum_(1 lt.eq i eq.not j lt.eq M) bold(upright(A))_(i arrow.l j) (B_r ) + sum_(s = 1)^n bold(upright(A))_(cal(K)_0 arrow.l.r S_s) (B_r ). $ <eq:cluster-sadar-balance>

At $M = 1$ the cross-return sum is empty. Let $bold(upright(S))_(upright("shell"))$ denote the
last sum in #eqref("eq:cluster-sadar-balance"). The isolated $0_H$ boundary requires
$bold(upright(S))_(upright("shell")) = 0$ after any internal shell return is counted once in
self closure. Under this premise the balance reduces to #eqref("eq:sadar-attention-vector").
An independent shared-shell return remains additive.
For any fused species-multiplicity cluster $cal(K)$ carrying $(n_(33) , n_(34) , n_(12) )$ copies of
$(3":"3, 3":"4, 1":"2)$ on enclosure $L = 2 m$ (distinct from local seat-index tuples
$angle.l a(s)":"b(s)":"c(s)"::"L angle.r$ in #secref("subsec:coord-zero-support-enclosure-grouping")),
opposing-chiral same-species pairs cancel net propagating chiral current under finite Stokes
#eqref("eq:b-scoped-stokes") and #eqref("eq:packet-standing-propagating-split") while retaining their
positive standing pressure and duration overhang; the active unpaired chiral mediator is governed by
the species-multiplicity parity remainder

$ op("ChiralParity")(n_(33) , n_(34) , n_(12) ) = (n_(33) mod 2, thin n_(34) mod 2, thin n_(12) mod 2), wide P^(D,upright("stand"))_(cal(K)) = sum_(u in cal(K)) p^D_u (B_r ) gt.eq 0. $ <eq:cluster-chiral-parity-split>

Component projections select declared components of the already-fixed attention vector; computed
surplus routes strictly through #eqnref("eq:shedding-excess"), #eqnref("eq:sheddic-path"), and
#secref("subsec:packet-shell-kick-reflection"). Field-ring gating follows
#secref("subsec:fractal-field-ring-gate").

#aod-paragraph[Falsification.]
Omission of intra-cluster cross-return channels when $M gt.eq 2$, conflating species multiplicities
$(n_(33), n_(34), n_(12))$ with local seat indices, erasing standing pressure of cancelled
opposing-chiral pairs, inventing a separate motion law for component projections, or inserting
scale-specific external constants into #eqref("eq:cluster-sadar-balance") falsifies
#eqref("eq:cluster-sadar-balance")–#eqref("eq:cluster-chiral-parity-split").


#figure(
  kind: image, [
#include "../lib/figures/main/sadar_boundary_relative_balance.typ"
  ],
  caption: [SADAR boundary-relative balance. Component fields carry local SADAR attention vectors on their own declared boundaries. An enclosing boundary binds them as a super-field with its own SADAR attention vector. Phase bias shifts the boundary/window-specific SADAR balance; unresolved excess follows a sheddic path.],
) <fig:sadar-boundary-relative-balance>


#figure(
  kind: table, [
#{
  set text(size: 8.0pt)
  set par(justify: false)
  table(
    columns: (21fr, 34fr, 27fr, 18fr),
    align: (left, left, left, left),
    inset: (x: 3.2pt, y: 3.0pt),
    table.header(
      toprule,
      [Regime / operator], [Canonical expression], [Scale-invariant role], [Anchor],
      midrule,
    ),
    [Single field ($M = 1$)], [$bold(upright(A))_F (B) = sum_(e) p^D_e A_e$], [Self-return $ADAR_(1 arrow.l 1)$; zero intra-cluster cross term], [#eqref("eq:sadar-attention-vector")],
    [Cluster ($M gt.eq 2$)], [$bold(upright(A))_(cal(K)) (B_r) = sum bold(upright(A))_(F_i) + sum bold(upright(A))_(i arrow.l j) + sum bold(upright(A))_(cal(K)_0 arrow.l.r S_s)$], [Self $+$ intra-cluster $+$ core–shell balance at rank $r$], [#eqref("eq:cluster-sadar-balance")],
    [Species chiral parity], [$(n_(33) mod 2, n_(34) mod 2, n_(12) mod 2)$, $P^(D,upright("stand")) gt.eq 0$], [Opposing pairs cancel $bold(upright(J))^(upright("prop"))$ while keeping standing burden], [#eqref("eq:cluster-chiral-parity-split")],
    [Duad / duon packets], [$cal(P)^(plus.minus)_(B_r)$ ($E_2^(plus.minus)$) vs. $cal(P)^0_(B_r)$ ($E_2^0$)], [Seat-coupled shell kick vs. unseated pass; preserves $0_H$], [#eqref("eq:duon-wavelet-packet")],
    [FRG ring gate], [$T_k^(times) - T_k^0 = sum C_(i j,k)^(times) (B)$], [Gated cross-return identity on declared ring adjacency], [#eqref("eq:frg-identity")],
    bottomrule,
  )
}
  ],
  caption: [Scale-invariant duad/duon wavelet packet and single-field / cluster SADAR operator dictionary.],
) <tab:main-cluster-sadar-operators>


#aod-provenance[#eqnref("eq:adar-channel"),
#eqnref("eq:sadar-field"),
#eqnref("eq:sadar-attention-vector"),
#eqnref("eq:cluster-sadar-balance"),
#eqnref("eq:cluster-chiral-parity-split"),
#eqnref("eq:rcd-coupling"),
#eqnref("eq:causal-update"),
#eqnref("eq:incident-return-shift"),
#eqnref("eq:matched-return-cancellation"),
#appref("app:curling-curls").]



== Cycle-shedding and temporal SADAR burden <sec:cycle-shedding-temporal-sadar-burden>



=== Temporal cycle group <subsec:temporal-cycle-group>


#aod-definition(title: [Temporal cycle group])[
A temporal cycle group is the recurrent-wave specialization of the A$Omega$D wavelet #eqref("eq:aod-wavelet-continuation") (#secref("subsec:aod-wavelet-continuation")): a carried segment of duon current participating in the admitted wave continuity of #eqref("eq:wave-identity") and #appref("app:wave").
]



=== Lead-lag burden <subsec:lead-lag-burden>


#aod-definition(title: [Lead–lag disturbance span])[
The lead–lag disturbance span is the carried asymmetric return extent of a temporal cycle group on the declared cut lineage.
]



=== Temporal SADAR burden <subsec:temporal-sadar-burden>

For a temporal cycle group $W$ on a declared boundary/window $B = ( partial F, omega )$, its temporal SADAR burden is

$ P^(SADARop)_W ( partial F, omega ) = sum_(e in W) C_(3,e) rho^D_(omega ,e) ( partial F, omega ) bar.v Delta chi_e^(upright("lag")) (B) bar.v . $ <eq:temporal-sadar-burden>

This burden is taken up by SADAR balance in #secref("sec:field:sadar").


=== Shedding <subsec:shedding>


#aod-definition(title: [Shedding])[
Shed is the verb. Shedding is the direction-neutral noun for the parent surplus process. Sheddic is the adjective for path, route, value, and audit descriptors. Endoshedding and exoshedding carry directionality.

Shedding is the break of excess carried disturbance from local closure compatibility. If $C^(upright("close"))_W ( partial F, omega )$ is local closure compatibility, then

$ Delta_(upright("close")) ( partial F, omega ) = P_W^(SADARop) ( partial F, omega ) - C^(upright("close"))_W ( partial F, omega ). $ <eq:closure-residual>


$ X_(upright("shedding")) ( partial F, omega ) = max ( 0, Delta_(upright("close")) ( partial F, omega ) ) $ <eq:shedding-excess>

records sheddic excess. A negative closure residual is a deficit/open check, not sheddic surplus.
]



=== Sheddic path <subsec:sheddic-path>

Seat-compatible retention places the computed #eqref("eq:shedding-excess") on
a declared path:

$ upright("SheddicPath")(X_(upright("shedding")) ) in brace.l E_2 ,sans("C")_6 ,sans("C")_8 ,sans("C")_(10) , dots.h ,sans("C")_(2 n) brace.r . $ <eq:sheddic-path>

After a route partition is declared, the parent surplus may be placed as

$ X_(upright("shedding")) = X_(upright("endo")) + X_(upright("exo")) + X_(upright("redir")) + X_(upright("open")) . $ <eq:shedding-route-partition>

The terms are endoshedding, exoshedding, redirected support and unretained open
loss, assigned only after declaring $op("SheddicPath")$.
With reclosure fraction $lambda_(upright("reclose")) in [0,1]$, write

#math.equation(block: true, numbering: none, $ X_W^(upright("reclose")) = lambda_(upright("reclose")) X_(upright("shedding")) , wide X_W^(upright("out")) = (1 - lambda_(upright("reclose")) )X_(upright("shedding")) . $)

Here $X_W^(upright("out"))$ is the non-reclosed outward remainder. After route placement,

#math.equation(block: true, numbering: none, $ X_W^(upright("out")) = X_(upright("exo")) + X_(upright("redir")) + X_(upright("open")) . $)

A sheddic path may reclose, continue outward, or carry decay status according to seat-compatible retention and support-enclosure compatibility.


#aod-paragraph[Shed continuation witness and recipient stages.]
When $X_(upright("shedding")) ( partial F, omega ) > 0$ emits a shed wavelet continuation
#eqref("eq:aod-wavelet-continuation"), the shed continuation binds its parent identity,
emission boundary, cut, route tag, routed surplus and post-shed parent state:

$ w_(upright("shed")) = (W_(upright("parent")) , partial_T R_(upright("emit")) ,k_(upright("emit")) , upright("route") in brace.l upright("endo"),upright("exo"),upright("redir"),upright("open") brace.r , X_(upright("route")) ,S^W_(upright("post")) ). $ <eq:shed-continuation-witness>

At any downstream recipient scope $B_(upright("rec")) = ( partial_T R_(upright("rec")) , omega_(upright("rec")) )$ of recipient lineage $i_(upright("rec"))$, delivery, acceptance, seating, initial origin closure, and later compatible reclosure are strictly distinct, witness-ordered passive observations at the cut:

$ & upright("emitted") arrow.r.long upright("delivered") arrow.r.long cases(upright("accepted") arrow.r.long brace.l upright("seated")\, thin upright("pending_unseated") brace.r\,, upright("unaccepted_pass")\,) \ & upright("seated")attach(stretch(arrow.r, size: #180%), t: op("Cert")(C_(i_(upright("rec")) ,j) )) cases(upright("closed_origin") ( Delta Phi = 1_C , Delta op("bip") = 0)\, & j = 0\,, upright("reclosed") ("distinct compatible "op("id")_(upright("return")) , k_j in omega_(upright("rec")) , Delta op("bip") = 1)\, & j gt.eq 1.) $ <eq:recipient-event-lattice>

No earlier stage implies a later stage, and recording $upright("pending_unseated")$ or $upright("seated")$ at a cut states the observed record without imposing a future execution ban. Delivery, acceptance and seating contribute $Delta op("bip") = 0$. A full closure certificate #eqref("eq:closure-certificate") establishes completion ($Delta Phi = 1_C$): when it is the recipient lineage's initial closure $C_(i_(upright("rec")) ,0)$ ($N^C_(i_(upright("rec"))) = 1$), #eqref("eq:cumulative-closure-counts") gives $upright("bip")^(lt.eq)_(i_(upright("rec"))) = max (1 - 1,0) = 0$ beats; a reclosure beat ($Delta op("bip") = + 1$) is awarded only relative to an existing compatible recipient origin $C_(i_(upright("rec")) ,0)$ via a later completion $C_(i_(upright("rec")) ,j)$ ($j gt.eq 1$, $k_j in omega_(upright("rec"))$) of compatible lineage and scope whose immutable return identity $op("id")_(upright("return")) (C_(i_(upright("rec")) ,j) )$ #eqref("eq:return-identity") has not already been counted on $omega_(upright("rec"))$ (replay adds $0$ beats, and a mismatched lineage or scope confers no recipient closure claim).



=== Yro odd-window route-status suffix <subsec:yro-odd-window-route-status>

For an odd declared window length $L = 2 k + 1$, write

#math.equation(block: true, numbering: none, $ op("Yro")_L (K;B). $)

This is an odd-window unstable route-status suffix for a compact curling-curl specification $K$ on the declared boundary/window $B$. It records route status between adjacent even support enclosures $sans("C")_(2 k)$ and $sans("C")_(2 k + 2)$. The support-enclosure ladder remains the even sequence

#math.equation(block: true, numbering: none, $ sans("C")_6 , sans("C")_8 , sans("C")_(10) , dots.h ,sans("C")_(2 n) . $)

The yro status may be driven by surplus, deficit, pending overhang, hinge slide, seat-compatible retention cutoff, terminal split, or another declared route instability. The construction trace and sheddic-route audit fix which condition applies on the declared scope.


#aod-paragraph[Naming audit.]
A yro suffix is audited as route status on a declared boundary/window and is recorded separately from support-enclosure names.


=== Entropic duon current <sec:entropic-duon-current>


#aod-definition(title: [Entropic duon current])[
Entropic duon current is retained duon current carrying unresolved return burden. It carries retained ternary capacity through shell return, shedding, reclosure, and SADAR dynamics.
]

For a declared field and boundary/window $B = ( partial F, omega )$, one local scalar form is

$ J^D_(upright("ent")) ( partial F, omega ) = sum_(e in F( partial F, omega )) C_(3,e) rho^D_(omega ,e) ( partial F, omega ) bar.v Delta chi_e^(upright("lag")) (B) bar.v . $ <eq:entropic-duon-current>

The sum specializes #eqref("eq:temporal-sadar-burden") to the field's retained
current family. Coherent continuity can accumulate the unresolved lead–lag burden.


#figure(
  kind: image, [
#include "../lib/figures/main/cycle_disturbance_shedding.typ"
  ],
  caption: [Temporal cycle lead–lag disturbance and shedding. On the declared boundary/window $B = ( partial F, omega )$, the schematic $Delta_e^(chi upright("lag"))$ denotes the signed lag accessor $Delta chi_e^(upright("lag")) (B)$; the absolute-value bars take its magnitude.],
) <fig:v39-cycle-disturbance-shedding>



#aod-provenance[#eqnref("eq:closure-certificate"),
#eqnref("eq:return-identity"),
#eqnref("eq:beat-reclosure"),
#eqnref("eq:cumulative-closure-counts"),
#eqnref("eq:closure-phase-window"),
#eqnref("eq:duon-current"),
#eqnref("eq:aod-wavelet-continuation"),
#eqnref("eq:returned-duration"),
#eqnref("eq:temporal-sadar-burden"),
#eqnref("eq:shedding-excess"),
#eqnref("eq:sheddic-path"),
#eqnref("eq:shed-continuation-witness"),
#eqnref("eq:recipient-event-lattice"),
#eqnref("eq:sadar-attention-vector"),
#eqnref("eq:entropic-duon-current"),
#eqnref("eq:sadar-field"),
#appref("app:wave"),
#appref("app:curling-curls").]



== Seat compatibility and shell/enclosure routing <sec:seat-shell-enclosure-routing>



=== Even sequence and outer enclosures <subsec:support-enclosure-even-sequence>
#aod-anchor(<subsec:e2-duon>)
#aod-anchor(<subsec:outer-enclosures>)
#aod-anchor(<subsec:e4-tetron>)
#aod-anchor(<subsec:hexon>)
#aod-anchor(<subsec:octon>)
#aod-anchor(<subsec:decon>)
#aod-anchor(<subsec:higher-even-enclosures>)
#aod-anchor(<subsec:filled-shared-enclosures>)

The even sequence separates the open current-side duon $E_2, E_2^0$ #eqref("eq:duon-current"), the four-seat inner enclosure $E_4 = upright("tetron")$, and the outer support enclosures available to shell/enclosure routing:

#math.equation(block: true, numbering: none, $ sans("C")_(2 m) = "support enclosure of order "2 m, wide m gt.eq 3, $)

starting at $sans("C")_6 = upright("hexon")$ (left/right threefold hinge closure $sans("H")_3 + sans("H")_3 = 6$), continuing through $sans("C")_8 = upright("octon")$, $sans("C")_(10) = upright("decon")$, and higher even $sans("C")_(2 n)$ ($n > 5$), with filled shared enclosures written $m:m:0::2 m$ ($m gt.eq 3$).


=== E2$""^(plus.minus)$ duad <subsec:e2-duad>

When the two-seat current-side carrier closes in an opposite-handed seated configuration, it forms the $E_2^(plus.minus)$ duad #eqref("eq:duad-same-current"), preserving the structural hinge $0_H$ on the seated boundary.


=== Closure excess <subsec:support-enclosure-sadar-closure>

For a support-enclosure declaration $cal(C) = a:b:c::L$ on $B = ( partial F, omega )$, shell/enclosure routing carries the already-declared sheddic excess on the available route $cal(C)$. The routed closure excess is

$ X_(cal(C)) (B) = op("route")_(cal(C)) ( X_(upright("shedding")) (B) ) . $ <eq:support-enclosure-excess>

The value and placement of $X_(cal(C))$ determine local rebalancing, exoshedding, endoshedding, or redirected support routing.


=== Seat-compatible retention duration <subsec:support-enclosure-retention-condition>

For a support-enclosure declaration $cal(C) = a:b:c::L$, write

$ upright("TTL")_(cal(C)) ( partial F, omega ) = "retained tick duration available for seat-compatible SADAR rebalancing". $ <eq:support-enclosure-retention>

This is distinct from $rho^D_(omega ,i j) (B)$, the window-clipped duration participation for a channel.
Retention on the declared window is $upright("TTL")_(cal(C)) ( partial F, omega ) gt.eq bar.v omega bar.v$. If $upright("TTL")_(cal(C)) ( partial F, omega ) < bar.v omega bar.v$, the sheddic path continues through re-entry, reclosure, or decay status before the window closes.


#figure(
  kind: image, [
#include "../lib/figures/main/support_enclosure_retention.typ"
  ],
  caption: [Seat compatibility and support-retention duration for sheddic paths.],
) <fig:support-enclosure-retention>



=== Coord-0 grouping <subsec:coord-zero-support-enclosure-grouping>

At coordinate $0$, write coord-0 shell-stack declarations as

#math.equation(block: true, numbering: none, $ 0 mid(|) - ::Z:A:0:L angle.l a:b:c::L angle.r . $)

For filled support-enclosure grouping,

#math.equation(block: true, numbering: none, $ 0 mid(|) - ::Z:A:0:2 m angle.l m:m:0::2 m angle.r . $)

Define the cumulative group boundary

#math.equation(block: true, numbering: none, $ Gamma_m = sum_(k = 3)^m 2 k = m(m + 1) - 6, wide Gamma_2 = 0. $)

Then $Gamma_(m - 1) < Z lt.eq Gamma_m$ selects the coord-0 support-enclosure group, with local seat index $s = Z - Gamma_(m - 1)$ independent of $A$.


=== All-scale shed duad/duon packets, recipient SADAR outcomes, and shell models <subsec:packet-shell-kick-reflection>
#aod-anchor(<sec:shell-paths>)
#aod-anchor(<subsec:shell-path-closure-references>)

#aod-paragraph[Setup.]
At any admitted fractal rank $r in bb(Z)_(gt.eq 0)$, consider a central cluster $cal(K)_0$
surrounded by concentric shell boundaries $S_1 subset dots.c subset S_n$ with closure
compatibility $C^(upright("close")) (cal(K), S_s ; B_r )$ and shell-path controls in
#appref("app:combinatorics-rd-tests") and #appref("app:path-complexity-quarantine").
Whenever closure residual $Delta_(upright("close")) (cal(K), S_s ; B_r ) = P^(SADARop)_(cal(K)) (B_(r,s)) - C^(upright("close")) (cal(K), S_s ; B_r ) > 0$
or a core branch transition releases excess support, surplus exits as bound shed wavelet packets
#eqref("eq:duon-wavelet-packet") and #eqref("eq:shed-continuation-witness") partitioned across the
two seating modes—seat-coupled $cal(P)^(plus.minus)_(upright("duad"))$ ($E_2^(plus.minus)$) and
unseated-traversal $cal(P)^0_(upright("duon"))$ ($E_2^0$)—conserving total burden identically:

$ P^D (cal(P)_(upright("shed"))) = P^D (cal(P)^(plus.minus)_(upright("duad"))) + P^D (cal(P)^0_(upright("duon"))) = X_(upright("shedding")) (cal(K), S_s ; B_r ), wide P^D_(upright("pre")) = P^D_(upright("post")) + P^D (cal(P)_(upright("shed")) ). $ <eq:packet-shedding-conservation>

#aod-paragraph[Derivation: seated even shells, Yro gap-clearing, and duad versus open-duon recipient SADAR outcomes.]
When a carrier with $R D_(upright("car")) gt.eq L$ traverses a compatible even enclosure $L = 2 m$
($sans("C")_(2 m)$), clipped pressure closes without surplus ($Delta_(upright("close")) lt.eq 0$,
$X_(upright("shedding")) = 0$) and the carrier *seats* in a standing-packet shell
#eqref("eq:packet-standing-propagating-split")\; on an unstable odd `Yro` window ($L = 2 m + 1$)
with $Delta_(upright("close")) > 0$, positive $X_(upright("shedding")) > 0$ sheds packets along
declared `exo`/`endo` routes, clearing gaps onto adjacent seated shells. Similarly, when an unfused
or excess open-seat $3":"4$ support ($E_2^0$, $chi = 0$) drops one trion branch into seated $3":"3$
($E_2^(plus.minus)$, $chi = +1$), chiral antisymmetry co-creates opposite-handed $1":"2$
($E_2^(plus.minus)$, $chi = -1$) while trace and $0_H$ retention shed the unseated $E_2^0$ witness
as an `open_duon` packet $cal(P)^0_(upright("duon"))$ (whereas a $1$-to-$1$ binary fusion
#eqref("eq:fusion-branch-hinge-duration") locks the shared hinge below standalone $R D(3":"4)$).

At recipient shell $S_m$ #eqref("eq:recipient-event-lattice"), write $Delta P^D := Delta P^D (m arrow.r n)$.
An arriving `seated_duad` packet $cal(P)^(plus.minus)_(upright("in"))$ ($E_2^(plus.minus)$) resolves into
reflection, upward absorption, or downward spontaneous/stimulated emission, whereas an arriving
`open_duon` packet $cal(P)^0_(upright("in"))$ ($E_2^0$) lacks paired duad closure at passive
closed-shell walls and executes unseated traversal (`unaccepted_pass` / `pending_unseated`) with zero
observer back-reaction:

$ (S_m , cal(P)_(upright("in"))) arrow.r cases(
  (S_m , cal(P)^(plus.minus)_(upright("ref")))\, med SADARop_B (C_(macron(e))) = - SADARop_B (C_e )\, & sigma_(upright("seat")) = E_2^(plus.minus) " and " (P^D_(upright("in")) eq.not Delta P^D " or " op("adm")(S_n ) = 0)\,,
  (S_n , emptyset)\, med P^D (S_m ) + P^D_(upright("in")) = P^D (S_n )\, & sigma_(upright("seat")) = E_2^(plus.minus)\, P^D_(upright("in")) = Delta P^D \, op("adm")(S_n ) = 1\,,
  (S_(m'), N_(upright("em")) cal(P)^(plus.minus)_(upright("out")))\, med P^D_(upright("in")) - Delta P^D (m arrow.r m') = N_(upright("em")) P^D_(upright("out"))\, & m' < m\, N_(upright("em")) in brace.l 1, 2 brace.r\,,
  (S_m , cal(P)^0_(upright("pass")))\, med P^D (cal(P)^0_(upright("pass"))) = P^D_(upright("in"))\, & sigma_(upright("seat")) = E_2^0 " (unseated pass)".
) $ <eq:packet-recipient-three-outcomes>

Here $N_(upright("em")) = 1$ for spontaneous emission ($P^D_(upright("in")) = 0$) and
$N_(upright("em")) = 2$ for resonant stimulated emission ($P^D_(upright("in")) = Delta P^D$),
retaining incident and reflected histories under #eqref("eq:wavelet-cancellation-retention")
(#figref("fig:all-scale-packet-kick-reflection")). On fixed $S_s$, flipping chirality across $0_H$
#eqref("eq:hinge-chirality-flip") exchanges counter-chiral and co-chiral core–shell beats (with
exact $P^D_(upright("in")) + Delta_(upright("state")) = N_(upright("em")) Delta_(upright("beat"))$):

#figure(
  kind: image, [
#include "../lib/figures/main/all_scale_packet_kick_reflection.typ"
  ],
  caption: [All-scale shed `seated_duad` ($E_2^(plus.minus)$) and `open_duon` ($E_2^0$) wavelet packet recipient outcomes ($r gt.eq 0$): exact burden conservation across reflection, upward/downward shell kicks, $0_H$ chiral-flip exchange, and unseated `open_duon` traversal via #eqref("eq:packet-recipient-three-outcomes") and #eqref("eq:cluster-core-shell-chiral-beat"). Panel 4 shows the non-resonant branch with $chi_(upright("chiral")) = +1$.],
) <fig:all-scale-packet-kick-reflection>

At $0_H$ select the net chiral orientation $chi_(upright("chiral"))(cal(K)) in brace.l -1, 0, +1 brace.r$
on the fixed shell. Set it to zero when paired core chiralities cancel and to the sign of the
coupled unpaired branch otherwise, retaining the standing pressure of #eqref("eq:cluster-chiral-parity-split").
Write $R_c = R D_(upright("core"))(cal(K)_0)$ and $R_s = R D_(upright("shell"))(S_s)$.
The non-resonant beat has the domain and value

$ R D_(upright("core"))(cal(K)_0) & eq.not R D_(upright("shell"))(S_s), quad
  cal(B)^(minus.plus)_(upright("chiral"))(cal(K)) = frac(R_c, R_c minus.plus R_s), \
  Delta_(upright("beat"))(cal(K)) & = chi_(upright("chiral"))(cal(K))
  (cal(B)^(-)_(upright("chiral"))(cal(K)) - cal(B)^(+)_(upright("chiral"))(cal(K))). $ <eq:cluster-core-shell-chiral-beat>

Strict core–shell separation gives $R_c > R_s > 0$. Equal durations enter equal-period
resonant lock outside the beat quotient, even when the net orientation vanishes.

#aod-paragraph[Choice: core-dressed shell-pressure ladder and bound cadence-shell model.]
For concentric shell comparisons at rank $r gt.eq 0$, declare the conditional core-dressed standing
shell-pressure ladder $P^D_(S_n) (cal(K))$ and the radial cadence-shell model binding inner-to-outer
closure cadence $op("biz")^(T F)_(upright("in") bar.v upright("out")) = Delta op("bip")_(upright("in")) slash Delta op("bip")_(upright("out")) = p slash q$
($p > q gt.eq 1$, #eqref("eq:cadence-ratio")) without radicals:

$ P^D_(S_n) (cal(K)) := - frac(cal(B)^(+)_(upright("chiral")) (cal(K)), n^2 ), wide frac(r_n , r_1 ) = n^2 , wide ( frac(r_(upright("out")), r_(upright("in"))) )^3 = ( op("biz")^(T F)_(upright("in") bar.v upright("out")) )^2 = ( frac(p, q) )^2 . $ <eq:scale-invariant-cadence-shell-law>

For fixed $cal(K)$ the common positive factor cancels in series transition ratios.
The normalized ladder is $hat(P)^D_(S_n) = -1 slash n^2$. For $n,m gt.eq 1$, the signed incident
burden is the final shell pressure minus the initial shell pressure,

#math.equation(block: true, numbering: none, $ Delta P^D (n arrow.r m ; cal(K)) = cal(B)^(+)_(upright("chiral")) (cal(K)) (1 slash n^2 - 1 slash m^2 ). $)

Thus $P^D_(S_n) + Delta P^D (n arrow.r m ; cal(K)) - P^D_(S_m) = 0$.
The upward step absorbs a positive burden. The reverse step releases the same magnitude.

#aod-paragraph[Falsification.]
Nonzero burden residual in #eqref("eq:packet-shedding-conservation")–#eqref("eq:packet-recipient-three-outcomes"),
omitting $P^D_(upright("in"))$ during $0_H$ chiral-flip accounting, conflating $E_2^(plus.minus)$
seating with $E_2^0$ unseated traversal, inverting $op("biz")^(T F)_(upright("in") bar.v upright("out"))$
in #eqref("eq:scale-invariant-cadence-shell-law"), treating an odd `Yro` surplus window as a seated
even closure, or inserting empirical unit constants into
#eqref("eq:cluster-core-shell-chiral-beat")–#eqref("eq:scale-invariant-cadence-shell-law")
falsifies this construction.


#figure(
  kind: table, [
#{
  set text(size: 8.0pt)
  set par(justify: false)
  table(
    columns: (13fr, 22fr, 25fr, 25fr, 15fr),
    align: (center, left, left, left, left),
    inset: (x: 3.0pt, y: 3.0pt),
    table.header(
      toprule,
      [Rank $r$], [Concentric enclosure / cluster], [Seated even regime ($X_(upright("shed")) = 0$)], [Shedding kick / conversion ($X_(upright("shed")) > 0$)], [Invariant],
      midrule,
    ),
    [$r = 0$], [Coord-$0$ $sans("C")_(2 m)$, species $(n_(33), n_(34), n_(12))$], [Seated $S_n$ stack ($P^D_(S_n) = - cal(B)^+ slash n^2$); paired standing core], [$E_2^(plus.minus)$ kicks $S_n arrow.l.r S_m$ / $0_H$ flip; $3":"4 arrow.r 3":"3$ sheds $E_2^0$], [#eqref("eq:packet-recipient-three-outcomes"), #eqref("eq:cluster-core-shell-chiral-beat")],
    [$r = 1$], [Folded ring-enclosure cluster ($op("Fold")^(arrow.t)$)], [Seated even bands ($sans("C")_6 , sans("C")_8 , sans("C")_(10) , dots.h$) & commensurable $op("biz")^(T F)$ locks], [Odd `Yro` / cross-return surplus kicks carriers out of unstable zones], [#eqref("eq:packet-shedding-conservation"), #eqref("eq:scale-invariant-cadence-shell-law")],
    [$r = 2$], [Macro-folded multi-shell orbital cluster], [Conditional cadence-locked concentric shells ($op("biz")^(T F)_(upright("in") bar.v upright("out")) = p slash q$)], [Surplus shedding routes carriers out of unstable odd-window zones], [#eqref("eq:cluster-sadar-balance"), #eqref("eq:scale-invariant-cadence-shell-law")],
    [$r = 3$], [Nested radial super-field shells], [Concentric radial boundary retention across $R_0 subset dots.c subset R_m$], [Inter-layer transport & radial boundary flux accounting], [#eqref("eq:b-scoped-stokes"), #eqref("eq:moving-boundary")],
    bottomrule,
  )
}
  ],
  caption: [Scale-invariant concentric enclosure seating, duad/duon packet shedding, and conditional shell/cadence models across admitted fractal ranks $r = 0..3$ (measured-sector names and external units belong strictly to downstream applications).],
) <tab:main-enclosure-shedding-ladder>

#figure(
  kind: image, [
#include "../lib/figures/main/scale_invariant_concentric_shells_r0_to_r3.typ"
  ],
  caption: [Scale-invariant concentric shell seating ($sans("C")_(2 m)$, $X_(upright("shed")) = 0$) versus odd-cycle `Yro` surplus shedding ($X_(upright("shed")) = 3$) across fractal ranks $r = 0..3$, governed by #tabref("tab:main-enclosure-shedding-ladder") and #eqref("eq:scale-invariant-cadence-shell-law").],
) <fig:scale-invariant-concentric-shells-r0-to-r3>


#aod-provenance[#eqnref("eq:sadar-field"),
#eqnref("eq:cluster-sadar-balance"),
#eqnref("eq:support-enclosure-excess"),
#eqnref("eq:support-enclosure-retention"),
#eqnref("eq:packet-shedding-conservation"),
#eqnref("eq:packet-recipient-three-outcomes"),
#eqnref("eq:cluster-core-shell-chiral-beat"),
#eqnref("eq:scale-invariant-cadence-shell-law"),
#appref("app:curling-curls").]



== Fusion closure and chain reclosure <sec:fusion-closure-chain-reclosure>



=== Fusion closure <subsec:fusion-closure>

Fusion is branch/hinge/branch closure of admitted curling-curl support forms. For admitted forms $F$ and $G$, define

$ op("Fuse")_B (F,G) := op("Close")_B ( hat(F) med mu med hat(G) ) , $ <eq:fusion-closure>

where $hat(F) = op("Compress")(F)$ and $hat(G) = op("Compress")(G)$. Closed forms fuse; exposed fragments do not.
The inherited fusion operator consumes closed or reclosed admitted inputs.
Each input compression must have its complete inner construction and certificate
bound before consumption. The outer certificate binds both compressed inputs;
an incomplete compression or an open proposal is outside this operator's domain.

The branch/hinge/branch fusion duration is

$ R D_(upright("fuse")) (F,G;B) = Pi^(-)_(hat(F)) (B) + H_(mu ,hat(F),hat(G)) (B) + Pi^(+)_(hat(G)) (B). $ <eq:fusion-branch-hinge-duration>


For a closure rung,

$ C^(upright("ret"))_(n + 1) = op("Close")_(B_(n + 1)) ( hat(F)_n med mu med hat(G)_n ) . $ <eq:fusion-ladder-rung>

The rung residual is

$ S_(n + 1) = P^D_(n + 1) - C_(upright("close"),n + 1) . $ <eq:fusion-rung-residual>

If $S_(n + 1) > 0$, the rung is surplus-producing; if $S_(n + 1) = 0$, its scalar residual is neutral; if $S_(n + 1) < 0$, it is deficit/open. Every claimed closure also requires its independent trace certificate. The sheddic surplus is

$ X_(upright("shedding"),n + 1) = max (0,S_(n + 1) ). $ <eq:fusion-rung-shedding-surplus>



=== Exoshedding lift <subsec:exoshedding-lift>

Exoshedding routes surplus support outside the current closure. At scope $B_r$, nonzero $X_(upright("exo"),r)$ supplies proposed lifted support

$ K^(r + 1)_(upright("prop")) = op("Lift")_(B_r arrow.r B_(r + 1)) ( X_(upright("exo"),r) ) . $ <eq:exoshedding-lift>

The construction trace admits it by

$ K^(r + 1)_(upright("prop")) attach(stretch(arrow.r, size: #180%), t: thin H T(K;B_(r + 1) ) thin) K^(r + 1)_(upright("adm")) (B_(r + 1) ). $ <eq:lifted-support-admission>

Higher-scope fusion closes the admitted lifted support:

$ C^(upright("ret"))_(r + 1) = op("Close")_(B_(r + 1)) ( hat(F)_r med mu med K^(r + 1)_(upright("adm")) (B_(r + 1) ) ) . $ <eq:higher-scope-fusion>

Thus exoshedding supplies lifted support; fusion closes it.


=== Link-closure ladder <subsec:link-closure-ladder>

Chain reclosure is iterated higher-scope fusion over admitted supports routed by exoshedding. A local adjacent link closure is

$ L_(i,i + 1) = op("Close")_(B_(i,i + 1)) ( hat(F)_i med mu med hat(F)_(i + 1) ) . $ <eq:link-closure-ladder>

Its residual is

$ Delta_(upright("link")) = P^D_(upright("link")) - C_(upright("close,link")) , wide X_(upright("shedding"),upright("link")) = max (0, Delta_(upright("link")) ). $ <eq:link-closure-residual>



#aod-provenance[#secref("subsec:curling-curl-support-forms"), #secref("subsec:sheddic-path"), #eqnref("eq:branch-hinge-rd").]




== Fractal Field Ring Gate <subsec:fractal-field-ring-gate>


#aod-noteblock("Scope")[A fractal field ring gate is a declared recurrence motif on $B = ( partial_T F, omega )$.]


Declare

$ frak(a) subset cal(A)^(upright("ret"))_8 , wide B = ( partial_T F, omega ). $ <eq:frg-scope>

The AF recurrence is typed here: the distinctions are declared in #eqnref("eq:frg-distinctions")\; the relations are declared in #eqnref("eq:frg-ring-adjacency")–#eqnref("eq:frg-return-relation")\; the retained relation family is the FRG; $SADARop_B$ forms the A$Omega$ value.


=== Distinctions <subsec:frg-distinctions>

Declare

$ D_(upright("FRG")) = (frak(a), B,V_N ,I,G). $ <eq:frg-distinctions>

with

#math.equation(block: true, numbering: none, $ V_N = brace.l 0,1, dots.h ,N - 1 brace.r , wide R_(upright("ring")) subset F, $)


#math.equation(block: true, numbering: none, $ partial_T R_(upright("ring")) = "the tesseract-admissible boundary induced on "R_(upright("ring")) , $)


#math.equation(block: true, numbering: none, $ I subset.eq V_N , wide G = brace.l g_i :i in I brace.r , wide g_i in partial_T R_(upright("ring")) , $)


#math.equation(block: true, numbering: none, $ k in K_(upright("bin")) . $)



=== Relations <subsec:frg-relations>

The ring adjacency relation is

$ E_N = brace.l (i,i + 1 mod N),(i,i - 1 mod N):i in V_N brace.r . $ <eq:frg-ring-adjacency>

The returned-current relation is

$ E_(upright("return")) subset.eq I times I. $ <eq:frg-return-relation>

Under the adjacent-only restriction,

$ (i,j) in E_(upright("return")) arrow.r.double (i,j) in E_N . $ <eq:frg-adjacent-only-condition>

Gate-to-bin and cross-return path relations are written directly as

#math.equation(block: true, numbering: none, $ gamma :g_i arrow.r.squiggly k, wide gamma :g_i arrow.l.r g_j arrow.r.squiggly k. $)

The retained path-cycle carried by $gamma$ is $C_(gamma)$.


#aod-paragraph[Retained relation, admission and model.]

$ D_(upright("FRG")) arrow.r.long R^(upright("ret"))_(upright("FRG")) arrow.r.long K_(upright("FRG,adm")) (B,i;upright("cert")) arrow.r.long (K_(upright("bin")) , kappa , lambda_(cal(Y)) ). $ <eq:frg-admission-order>

The retained ring adjacency and return paths carry distinction identities.
After #eqref("eq:motif-admission"), choose
$kappa :K_(upright("bin")) arrow.r bb(Q)$, $kappa_k = kappa (k)$, and the
value map $lambda_(cal(Y))$. The sums consume paths committed through
the current cut; response follows at the next transition.


=== Gate contribution <subsec:frg-gate-contribution>

For a declared gate $g_i$, define the bin contribution

#tagged-eq("RG1", $ S_k^(lr((i))) = sum_(t in omega) sum_(gamma :g_i arrow.r.squiggly k) kappa_k thin SADARop_(B bar.v t) (C_(gamma) ). $, <eq:frg-gate-contribution>)



=== Independent gate-sum value <subsec:frg-independent-gate-sum>

The independent gate-sum value is

#tagged-eq("RG2", $ T_k^0 = sum_(i in I) S_k^(lr((i))) . $, <eq:frg-independent-gate-sum>)

For two gates,

#tagged-eq("RG3", $ T_k^0 = S_k^(lr((a))) + S_k^(lr((b))) . $, <eq:frg-independent-two-gate>)



=== Cross-return contribution <subsec:frg-cross-return-contribution>

For a returned-current pair $(i,j) in E_(upright("return"))$, define

#tagged-eq("RG4", $ C_(i j,k)^(times) (B) = sum_(t in omega) sum_(gamma :g_i arrow.l.r g_j arrow.r.squiggly k) kappa_k thin SADARop_(B bar.v t) (C_(gamma) ). $, <eq:frg-cross-return-contribution>)

For the two-gate specialization with
$E_(upright("return")) = brace.l (a,b) brace.r$,

#tagged-eq("RG5", $ C_(a b,k)^(times) (B) = sum_(t in omega) sum_(gamma :g_a arrow.l.r g_b arrow.r.squiggly k) kappa_k thin SADARop_(B bar.v t) (C_(gamma) ). $, <eq:frg-cross-return-two-gate>)



=== Recurrent ring value <subsec:frg-recurrent-ring-value>

The recurrent ring value is

#tagged-eq("RG6", $ T_k^(times) = T_k^0 + sum_((i,j) in E_(upright("return"))) C_(i j,k)^(times) (B). $, <eq:frg-recurrent-ring-value>)

Under the specialization of #eqnref("eq:frg-cross-return-two-gate"),

#tagged-eq("RG7", $ T_k^(times) = T_k^0 + C_(a b,k)^(times) (B). $, <eq:frg-recurrent-two-gate>)



=== Field-ring identity <subsec:frg-identity>

The field-ring identity is

#tagged-eq("RG8", $ T_k^(times) - T_k^0 = sum_((i,j) in E_(upright("return"))) C_(i j,k)^(times) (B). $, <eq:frg-identity>)

Under the specialization of #eqnref("eq:frg-cross-return-two-gate"),

#tagged-eq("RG9", $ T_k^(times) - T_k^0 = C_(a b,k)^(times) (B). $, <eq:frg-identity-two-gate>)

(The exact-fixture residual tag $upright("RG10")$ belongs to the downstream Manual fixture layer.)



=== FRG value package <subsec:frg-value-package>

The compact FRG value package is

#tagged-eq("RG11", $ cal(V)_(upright("FRG")) = (frak(a), B, R_(upright("ring")) , partial_T R_(upright("ring")) , V_N ,E_N ,I,G,K_(upright("bin")) , kappa ,E_(upright("return")) , lambda_(cal(Y)) ). $, <eq:frg-value-package>)

The declared value map is

#tagged-eq("RG12", $ lambda_(cal(Y)) : (T_k^(times) )_(k in K_(upright("bin"))) arrow.r.bar cal(Y). $, <eq:frg-value-map>)



#aod-remark[FRG supplies gated recurrent cross-return; fusion closes admitted support.]



== Field dynamics <sec:field-dynamics>



=== Field-fluid regime <subsec:field-fluid-regime>

Field dynamics is the A$Omega$D calculation of retained field, current-cycle, background-continuation, and shell-support participants on declared $B = ( partial_T F, omega )$. A field-fluid regime is the local declaration in which those participants couple through finite SADAR capacity. For a moving or nested cell boundary, write

#math.equation(block: true, numbering: none, $ B_c bar.v t = ( partial_T R_c (t), omega_c bar.v t). $)

The retained cycle family is

#math.equation(block: true, numbering: none, $ cal(C)_c (t) = cal(C)_(upright("field"),c) union cal(C)_(upright("current"),c) union cal(C)_(upright("bg"),c) union cal(C)_(upright("shell"),c) . $)

Here

#math.equation(block: true, numbering: none, $ C_J = "retained current-cycle participant", wide J^D = "accumulated current value". $)



=== Support-resolution model <subsec:cycle-beat-resolution-gate>

Let

#math.equation(block: true, numbering: none, $ cal(C)_(a,r, Sigma) = op("cycle") angle.l a,r angle.r ( Sigma_(upright("support")) ), $)

where $Sigma_(upright("support"))$ is the declared support-expression family,
with structural support multiplicity $N_(upright("support")) (a,r, Sigma ;B)$
defined by #eqref("eq:beat-count").
The monitored reflection-duration accessor is selected by the declared rule

#math.equation(block: true, numbering: none, $ R D_(upright("mon")) (a,r, Sigma ;B) = max_(C_u in cal(C)_(a,r, Sigma)) R D_(AO) (C_u ;B). $)

Resolution is chosen by a declared coarseness order $prec.eq_(upright("coarse"))$. Tie-breakers are declared before application. The selected $q$ is the coarsest resolution among already admitted candidates under $prec.eq_(upright("coarse"))$ after declared tie-breakers. No measured residual or score enters this gate.


=== Medium declaration and field count <subsec:medium-declaration-field-count>

Declare $N_(upright("candidate"),c) ,N_(upright("support"),c) in bb(Z)_(gt.eq 0)$, $cal(K)^(upright("raw"))_c in bb(Q)_(gt.eq 0)$, and $macron(k)_F ,macron(rho)^D_F in bb(Q)_(> 0)$ before application. The raw maximum supported field count is

#math.equation(block: true, numbering: none, $ N^(max ,0)_(F,c) = min ( N_(upright("candidate"),c) , N_(upright("support"),c) , floor.l frac(cal(K)^(upright("raw"))_c, macron(k)_F) floor.r , floor.l frac(bar.v omega_c bar.v, macron(rho)^D_F) floor.r ) . $)

Subject to actual recurrent member admission, the retained field family is then bounded as

#math.equation(block: true, numbering: none, $ F_(B_c) = brace.l F_1 , dots.h ,F_(n_F (c)) brace.r , wide n_F (c) lt.eq N^(max ,0)_(F,c) . $)

A gas/fluid classifier is a declaration on $B_c$, not an external material label. Chiral flip, background-continuation jitter, slosh, semi-coupling, and lead-lag are boundary-current features of the declared regime.



#aod-remark[A field-fluid regime may distinguish locally seated, unresolved-jitter, pending, and sheddic chiral events by declared boundary status.]



=== Nested boundary and inter-layer SADAR coupling <subsec:interlayer-sadar-coupling>

For nested boundaries

#math.equation(block: true, numbering: none, $ R_0 subset R_1 subset dots.c subset R_m , wide B_(ell) = ( partial_T R_(ell) , omega_(ell) ), $)

the inter-layer coupling value is

#math.equation(block: true, numbering: none, $ G^(frak(S))_(ell arrow.r m) (B) = sum_((u,v) in E^(frak(S))_(ell ,m) (B)) SADARop_B (C_u ,C_v ). $)

Range-prioritized coupling orders admissible $E^(frak(S))_(ell ,m) (B)$ by the declared boundary range before summation. When a magnitude is needed, use the declared magnitude functional

#math.equation(block: true, numbering: none, $ J^(D,upright("try"))_(r,c) = sum_((u,v) in E_r (B_c )) bar.v.double SADARop_(B_c) (C_u ,C_v ) bar.v.double_(upright("decl")) . $)



=== Capacity residual and exoshedding lift <subsec:capacity-residual-exoshedding-lift>

Declare the capacity residual $Delta^(upright("cap"))_(ell) = P^D_(ell) - C^(upright("cap"))_(ell)$.
The separate closure residual, surplus and route partition use
#eqref("eq:closure-residual"), #eqref("eq:shedding-excess") and
#eqref("eq:shedding-route-partition") on $B_(ell)$.
For $X_(upright("exo"), ell) > 0$, apply #eqref("eq:exoshedding-lift"),
then #eqref("eq:lifted-support-admission") before
#eqref("eq:higher-scope-fusion"). Capacity and closure compatibility retain
their distinct operands.


=== FRG-mediated cross-return in nested boundaries <subsec:frg-nested-boundary>

A ring-gated layer instantiates #eqref("eq:frg-distinctions") and
#eqref("eq:frg-admission-order") with its own
$N_(ell) ,I_(ell) ,G_(ell) ,K_(upright("bin"), ell) , kappa_(ell) ,E_(upright("return"), ell)$.
Its cross terms and recurrent value are
#eqref("eq:frg-cross-return-contribution") and #eqref("eq:frg-recurrent-ring-value")
on $B_(ell)$. FRG supplies gated cross-return; the preceding lift and fusion
construct the higher closure, and their iteration gives chain reclosure.


#figure(
  kind: image, [
#include "../lib/figures/main/field_dynamics_layered_main.typ"
  ],
  caption: [Layered field dynamics. Boundaries separate layers; same-sense circulation remains on each layer; coupling arrows cross declared inter-layer channels; decoupling/lift arrows indicate exoshedding after closure surplus.],
) <fig:field-dynamics-layered>



=== Finite SADAR moving-boundary dictionary <subsec:finite-sadar-moving-boundary-dictionary>

On $B_c bar.v t$, substitute $phi.alt_e = SADARop (C_e )$ into
#eqref("eq:slice-flux")\; sum with #eqref("eq:window-current") and retain the
crossing/sweep/shedding split of #eqref("eq:moving-boundary").
This finite dictionary expresses bobbing as signed sweep/shedding modulation
on the declared moving or nested cell boundary.


#figure(
  kind: image, [
#include "../lib/figures/main/fractal_calculus_spine.typ"
  ],
  caption: [Fractal-cycle calculus spine.],
) <fig:fractal-calculus-spine>



== SADAR value trace of admitted recurrence <subsec:cycle-wave-identity>

For an already admitted wave $W$ of #eqref("eq:wave-identity"), let $C_t$
denote its bound retained cycle on each committed cut. This closure/current
contribution is the operand of #eqref("eq:sadar-operator-cycle"). Its value
projection is


$ v_B (W) = brace.l (t, SADARop_(B bar.v t) (C_t )):t in omega brace.r . $ <eq:wave-sadar-presentation>

The wave's admission and lineage are those of #eqref("eq:wave-identity")\; this
projection records their SADAR values.

The hinge $mu$ implicitly supports chirality: it carries the handed return of the branch/hinge/branch package. The chiral cycle presentation is

$ A scripts(arrow.l.r)_(mu) Omega arrow.r Omega scripts(arrow.l.r)_(mu) A arrow.r A scripts(arrow.l.r)_(mu) Omega . $ <eq:ao-chiral-cycle-presentation>

This presentation is part of the admitted recurring lineage: $A scripts(arrow.l.r)_(mu) Omega$ opens the returned package, $Omega scripts(arrow.l.r)_(mu) A$ carries the handed return, and $A scripts(arrow.l.r)_(mu) Omega$ records reclosure on the declared boundary/window.


#figure(
  kind: image, [
#include "../lib/figures/main/cycle_wave_identity.typ"
  ],
  caption: [An admitted recurring lineage has a chiral hinge-return presentation and a downstream SADAR value trace.],
) <fig:cycle-wave-identity>



== Fractal-tesseract cycle range <subsec:fractal-tesseract-cycle-range>

For finite $frak(a) subset cal(A)^(upright("ret"))_8$, section grade
$r$, and support expression $Sigma$ of #eqref("eq:support-expression"), define

$ cal(C)_(frak(a),r, Sigma) = op("cycle") angle.l frak(a),r angle.r ( Sigma ) = cal(P)^(lr((r)))_(frak(a)) ( Sigma ). $ <eq:fractal-tesseract-cycle-range>

The fractal coordinate range selects retained addresses. The tesseract section grade selects retained sections. The support expression assigns cycle types.

The separator $::$ joins support clauses. If the final clause is a bare even
shell number $L$, parse it as the shared enclosure qualifier $C_L$.

The structural support multiplicity is

$ N_(upright("support")) = bar.v op("Sec")^(lr((r)))_(T,upright("ret")) (frak(a);B) bar.v thin bar.v Sigma_(upright("support")) bar.v . $ <eq:beat-count>

Tesseract sections count support occurrences. Distinct certified reclosures count beats; SADAR couples their bound recurrent lineages.

The trace discipline is

$ Sigma slash K_(upright("prop")) & attach(stretch(arrow.r, size: #180%), t: "construction trace") H T(K;B) attach(stretch(arrow.r, size: #180%), t: "admission on "B) K_(upright("adm")) (B) \ & attach(stretch(arrow.r, size: #180%), t: "return-current trace") R D_h (B) attach(stretch(arrow.r, size: #180%), t: bowtie_B R^(upright("asym"))_h) R C D_h (B) attach(stretch(arrow.r, size: #180%), t: op("dur")) rho_h^D (B) \ & attach(stretch(arrow.r, size: #180%), t: min ( dot.op , bar.v omega_h bar.v )) rho^D_(omega ,h) (B) attach(stretch(arrow.r, size: #180%), t: C_(3,h)) p_h^D attach(stretch(arrow.r, size: #180%), t: A_h) SADARop_B (C_h ) attach(stretch(arrow.r, size: #180%), t: "closure test") Delta_(upright("close")) \ & attach(stretch(arrow.r, size: #180%), t: max (0, dot.op )) X_(upright("shedding")) attach(stretch(arrow.r, size: #180%), t: "declared route") op("SheddicPath"). $ <eq:support-trace-spine>


== Fractal-cycle finite accumulation <subsec:fractal-cycle-finite-accumulation>

For a retained cycle family $cal(C) = cal(C)_(frak(a),r, Sigma)$,
let $V_(upright("beat"))$ be the finite index set of its supplied certificate-bound cycle
contributions $C_u$. The declared coupling family $E_(SADARop) (B)$
consists of supplied pairs of these contributions in the recurrent-lineage
domain of #eqref("eq:sadar-operator-beat-coupling"). Define the finite SADAR
accumulation

$ cal(I)^(SADARop)_B (cal(C)) = sum_(u in V_(upright("beat"))) SADARop_B (C_u ) + sum_((u,v) in E_(SADARop) (B)) SADARop_B (C_u ,C_v ), $ <eq:fractal-cycle-finite-accumulation>

This is finite SADAR accumulation of the supplied retained-cycle and
coupled-lineage values; it is not continuous integration.

A fractal field ring gate is the ring specialization of finite SADAR accumulation when $E_(upright("return"))$ is declared by returned-current ring relations.


#aod-provenance[#eqnref("eq:afc-stokes-used"), #eqnref("eq:branch-hinge-rd"), #eqnref("eq:branch-hinge-rd-symmetric"), #eqnref("eq:tesseract-admissible-boundary"), #secref("subsec:q4-hamming-ternary-kernel").]



== Polyrhythm coupling <subsec:polyrhythm-coupling>

A polyrhythm coupling retains the cadences of a finite family
#eqref("eq:fractal-tesseract-cycle-range") on a common boundary/window.
In the explicitly periodic RD-as-period specialization, its display coordinate is

$ theta_u (t) = t mod R D_(AO) (C_u ), wide t in omega . $ <eq:polyrhythm-phase-coordinate>

The display period is a model choice. On the declared $E_(SADARop) (B)$,
#eqref("eq:sadar-operator-beat-coupling") specializes directly to

$ SADARop_B (C_u ,C_v ) = phi.alt^(upright("beat"))_(u v, AO) (B) = p^D_(u v, AO) (B)A_(u v, AO) (B). $ <eq:polyrhythm-sadar-coupling>

The polyrhythm SADAR value is the finite accumulation in #eqnref("eq:fractal-cycle-finite-accumulation"). Ring-adjacent SADAR coupling gives the fractal field ring gate of #secref("subsec:fractal-field-ring-gate").


#aod-remark[A scalar duration projection of a retained cycle omits branch/hinge/branch information needed by later coupling, seat compatibility, shedding, or SADAR calculations.]



#aod-provenance[#eqnref("eq:cut-running-form"),
#eqnref("eq:monon-cycle"),
#eqnref("eq:duon-current"),
#eqnref("eq:sadar-operator-beat-coupling"),
#appref("app:curling-curls").]


== Finite harmonic coordinates of admitted recurrence <sec:finite-harmonics>


#aod-paragraph[Setup.]
Let $G$ be a declared finite abelian index group of order $N > 0$, and
$hat(G)$ its exact character group. Each $chi :G arrow.r bb(C)$
satisfies $chi (g + h) = chi (g) chi (h)$ and $bar.v chi (g) bar.v = 1$.
Fix an admitted recurrent lineage and a value trace $v:G arrow.r bb(C)$
bound to its committed history. Translation means $T_a v(g) = v(g - a)$.
Native A$Omega$D wavelets #eqref("eq:aod-wavelet-continuation") precede any
analytical wavelet or finite harmonic readout; using $G$ to index a finite
record is a downstream representation choice whose analyzing family,
normalization, and subgroup or aliasing hypotheses supply no proof of periodic
dynamics or native wave admission.


=== Transform, orthogonality, and inversion

#aod-paragraph[Setup and orthogonality.]

$ hat(v)( chi ) = frac(1, N) sum_(g in G) v(g)overline(chi (g)), wide angle.l v,w angle.r_G = frac(1, N) sum_(g in G) v(g)overline(w(g)). $ <eq:fourier-transform>

All corollaries in #secref("sec:finite-harmonics") share this finite abelian group $G$ ($bar.v G bar.v = N$), committed trace, and normalization; these value identities neither admit motifs/waves nor supply a response law. For a nontrivial character $eta$ with $eta (a) eq.not 1$, translation gives $S = sum_g eta (g) = eta (a)S = 0$ (and $N$ for the trivial character), while products of primitive cyclic-factor roots yield $bar.v hat(G) bar.v = N$ orthogonal characters and dual completeness:

$ frac(1, N) sum_(g in G) chi (g)overline(xi (g)) = bold(1)_(chi = xi) , wide frac(1, N) sum_(chi in hat(G)) chi (g)overline(chi (h)) = bold(1)_(g = h) . $ <eq:fourier-orthogonality>

#aod-paragraph[Inversion and uniqueness.] Substituting #eqref("eq:fourier-transform") and applying #eqref("eq:fourier-orthogonality") gives

$ sum_(chi) hat(v)( chi ) chi (g) = frac(1, N) sum_h v(h) sum_(chi) chi (g)overline(chi (h)) = v(g). $ <eq:fourier-inversion>

Inner products recover each coefficient uniquely on the full transform, though distinct provenance can accompany equal value traces; missing coefficients, altered normalization, or unbound traces fail representation or admission.

#aod-provenance[#eqref("eq:fourier-transform"), #eqref("eq:fourier-orthogonality"), #eqref("eq:wave-identity"), #eqref("eq:motif-admission").]


=== Algebraic, convolution, correlation, and Parseval identities

#aod-paragraph[Linearity, shift, and modulation.] Distributing the finite sum and substituting $h = g - a$ with $M_(eta) v(g) = eta (g)v(g)$ ($a in G$, $eta in hat(G)$) give

$ hat(a v + b w) = a hat(v) + b hat(w). $ <eq:fourier-linearity>

$ hat(T_a v)( chi ) = overline(chi (a))hat(v)( chi ), wide hat(M_(eta) v)( chi ) = hat(v)( chi overline(eta)). $ <eq:fourier-shift-modulation>

Linearity does not imply a linear closure or update law, and shifts preserve coefficient magnitudes while rotating phase (opposite translation conventions require opposite character factors), so equal power never identifies return phase or lineage.

#aod-paragraph[Convolution, correlation, and Parseval.] For unnormalized $(v * w)(g) = sum_h v(h)w(g - h)$, pointwise $(v w)(g) = v(g)w(g)$, and cross-correlation $R_(v w) (a) = sum_g v(g + a)overline(w(g))$ on $G$, finite substitution and #eqref("eq:fourier-orthogonality") give

$ hat(v * w)( chi ) = N hat(v)( chi )hat(w)( chi ), wide hat(v w)( chi ) = sum_(eta in hat(G)) hat(v)( eta )hat(w)( chi overline(eta)). $ <eq:fourier-convolution-product>

$ R_(v w) (a) = N sum_(chi) hat(v)( chi )overline(hat(w)( chi )) chi (a), quad hat(R)_(v w) ( chi ) = N hat(v)( chi )overline(hat(w)( chi )). $ <eq:fourier-correlation-power>

$ frac(1, N) sum_g v(g)overline(w(g)) = sum_(chi) hat(v)( chi )overline(hat(w)( chi )), wide frac(1, N) sum_g bar.v v(g) bar.v^2 = sum_(chi) bar.v hat(v)( chi ) bar.v^2 . $ <eq:fourier-parseval>

For $v = w$, power coefficients $N bar.v hat(v)( chi ) bar.v^2$ do not determine complex phase or provenance; omitting $N$ or altering one side's normalization fails equality.

#aod-provenance[#eqref("eq:fourier-transform"), #eqref("eq:fourier-inversion"), #eqref("eq:fourier-orthogonality").]


=== Real symmetry, recurrence subgroup, and product factorization

#aod-paragraph[Real traces and standing coordinates.] For real-valued $v$, conjugation gives

$ hat(v)(overline(chi)) = overline(hat(v)( chi )). $ <eq:fourier-real-symmetry>

$ c_(chi) = ( chi + overline(chi)) slash 2, quad s_(chi) = ( chi - overline(chi)) slash (2 upright("i")), wide a chi + overline(a) thin overline(chi) = 2 op("Re")(a)c_(chi) - 2 op("Im")(a)s_(chi) . $ <eq:fourier-running-standing>

Running-character and standing-pair coordinates re-express the same admitted trace (self-conjugate characters occur once) and cannot classify an open word as a running wave.

#aod-paragraph[Recurrence subgroup and direct products.] For $H lt.eq G$, shift covariance $(1 - overline(chi (h)))hat(v)( chi ) = 0$ characterizes $H$-translation invariance on the bound trace (not inferred from a finite window alone or jittered cadence), while on $G = G_1 times dots.c times G_s$ ($N = product_j bar.v G_j bar.v$) a separable trace factors (coupled traces remain generally nonseparable):

$ v(g + h) = v(g) (h in H) quad arrow.l.r.double.long quad op("supp")hat(v) subset.eq H^(perp) , quad H^(perp) = brace.l chi : chi (h) = 1 forall h in H brace.r . $ <eq:fourier-recurrence-support>

$ v(g) = product_j v_j (g_j ) quad arrow.r.double.long quad hat(v)( chi_1 , dots.h , chi_s ) = product_j hat(v)_j ( chi_j ). $ <eq:fourier-product-factorization>

#aod-provenance[#eqref("eq:fourier-transform"), #eqref("eq:fourier-shift-modulation"), #eqref("eq:fourier-inversion"), #eqref("eq:fourier-orthogonality"), #eqref("eq:fourier-real-symmetry").]


=== Finite cancellation residuals <subsec:afc-flux-stokes-audit>

For a declared region $R$ and scope $B$, define

$ S_(upright("int")) (R;B) = sum_(i in R) sum_(j in R) phi.alt_(i j) (B), $ <eq:stokes-audit-internal>


$ S_(upright("div")) (R;B) = sum_(i in R) op("div")(i;B), wide S_(partial) (R;B) = sum_(i in R \ j in.not R) phi.alt_(i j) (B). $ <eq:stokes-audit-sums>

A valid declaration satisfies internal cancellation,

$ S_(upright("int")) (R;B) = 0, $ <eq:stokes-audit-internal-zero>

and boundary balance,

$ cal(E)(R,B) = S_(upright("div")) (R;B) - S_(partial) (R;B) = 0. $ <eq:stokes-audit-residual>

If $S_(upright("int")) (R;B) eq.not 0$, the declared orientation, sign, or antisymmetry fails on that scope. If $cal(E)(R,B) eq.not 0$, the declaration has a missing returned-current channel, incomplete boundary/window, undeclared sheddic path, or wrong channel content.


#aod-paragraph[Wave slice and window projection.]
For an already admitted wave, the slice projection is #eqref("eq:slice-flux")
and its retained window sum is #eqref("eq:window-current"). These are downstream
value coordinates of #eqref("eq:wave-identity").

#aod-paragraph[Comparison scope.]#aod-anchor(<subsec:external-comparison-quarantine>)
Native counts and admitted harmonic coordinates retain their exact finite
domains.


== Audit hooks <sec:audit-hooks>

Audit hooks preserve structural checks across the declared field, boundary, and ring-gate layers.

=== Spine, boundary, SADAR, and routing audits <subsec:spine-audit>
#aod-anchor(<subsec:boundary-audit>)
#aod-anchor(<subsec:sadar-audit>)
#aod-anchor(<subsec:support-enclosure-audit>)
#aod-anchor(<subsec:sheddic-path-audit>)
#aod-anchor(<subsec:symbol-audit>)

The spine audit passes when every retained occurrence at every finite depth has branch/hinge/branch incidence. The boundary and SADAR audits verify the window sum #eqref("eq:window-current") on its declared slices #eqref("eq:slice-flux"), the #eqref("eq:adar-channel") operands, and repeated balance of the declared #eqref("eq:sadar-field") family on its retained topology, keeping field-count scaling and seat-compatible shell/enclosure routing distinct on the same boundary/window. If $X_(upright("shedding")) ( partial F, omega ) > 0$ and no sheddic path is declared through $E_2$, $sans("C")_6$, $sans("C")_8$, $sans("C")_(10)$, or a higher even $sans("C")_(2 n)$ form, or if the retained form violates $T T L_(cal(C))$, the shedding statement fails on that scope. SYM-A1–A4 check, in order, support #eqref("eq:branch-hinge-rd"), constructor #eqref("eq:rcd-coupling"), scalar interface #eqref("eq:rcd-duration-participation"), and compatible clipping #eqref("eq:window-clipped-rho").

=== Cycle, fusion, ring-gate, naming, and wave audits <subsec:cycle-polyrhythm-audit>
#aod-anchor(<subsec:fusion-closure-audit>)
#aod-anchor(<subsec:fractal-field-ring-gate-audit>)
#aod-anchor(<subsec:naming-audit>)
#aod-anchor(<subsec:wave-audit>)

A retained field cycle must be declared before its scalar duration accessor ($cal(C)_f [p":"q]$ before $R D ( cal(C)_f [p":"q] )$), and each polyrhythm or fusion closure check binds the coupled cycles, hinge $mu$, scope $B$, pressure/attention operands of #eqref("eq:sadar-operator-beat-coupling"), and closure residual before forming $X_(upright("shedding"))$ or iterated higher-scope fusion. FRG-mediated reclosure checks RG-A1–RG-A10 in order: declared $frak(a) subset cal(A)^(upright("ret"))_8$, $B = ( partial_T F, omega )$, $(V_N ,E_N )$, $partial_T R_(upright("ring"))$, gate index $I subset.eq V_N$ with $G = brace.l g_i :i in I brace.r$, bin factors $kappa_k$ ($k in K_(upright("bin"))$), return relation $E_(upright("return")) subset.eq I times I$, path operands $SADARop_(B bar.v t) (C_(gamma) )$ or $phi.alt_(gamma) (B bar.v t)$, value map $lambda_(cal(Y)) :(T_k^(times) )_k arrow.r.bar cal(Y)$, and the retained identity $T^(times) = T^0 + C^(times)$ #eqref("eq:frg-identity"). Labels identify declared distinctions, relations, motifs, or dynamics, while measured-sector carrier names belong to applications. For an already admitted recurrent wave, state projection $Z_f = (frak(c)_f ,I^c_f ,B^e_f ) arrow.r Z_(f + 1) = (frak(c)_(f + 1) ,I^c_(f + 1) ,B^e_(f + 1) )$ carries wave continuity under cycle compatibility and routes excess burden into shedding, reclosure, pending return, or entropic duon current when compatibility changes.


#figure(
  kind: table, [
#{
  set text(size: 8.0pt)
  set par(justify: false)
  table(
    columns: (20fr, 34fr, 28fr, 18fr),
    align: (left, left, left, left),
    inset: (x: 3.0pt, y: 3.0pt),
    table.header(
      toprule,
      [Audit hook], [Exact invariant checked], [Immediate falsifier], [Anchor],
      midrule,
    ),
    [Finite Stokes], [$S_(upright("int")) (R;B) = 0$, $cal(E)(R,B) = 0$], [Broken antisymmetry or omitted boundary channel], [#eqref("eq:stokes-audit-internal-zero"), #eqref("eq:stokes-audit-residual")],
    [Packet & $0_H$ integrity], [$0_H$ preserved; $E_2^(plus.minus)$ vs $E_2^0$ seat typed; $P^(D,upright("stand")) > 0$], [Hinge deletion, history erasure, or seat-mode conflation], [#eqref("eq:duon-wavelet-packet"), #eqref("eq:packet-standing-propagating-split")],
    [Cluster SADAR & parity], [$bold(upright(A))_(cal(K))$ at $M = 1$ with $bold(upright(S))_(upright("shell")) = 0$; parity $(n_(33), n_(34), n_(12)) mod 2$], [Omitted cross-return for $M gt.eq 2$ or dropped pair burden], [#eqref("eq:cluster-sadar-balance"), #eqref("eq:cluster-chiral-parity-split")],
    [Packet kick & shedding], [$P^D_(upright("pre")) = P^D_(upright("post")) + P^D (cal(P)^(plus.minus)) + P^D (cal(P)^0)$], [Nonzero burden residual or unseated jump on blocked shell], [#eqref("eq:packet-shedding-conservation"), #eqref("eq:packet-recipient-three-outcomes")],
    [FRG ring gate], [$T_k^(times) - T_k^0 = sum C_(i j,k)^(times) (B)$ (RG-A1–A10)], [Missing return witness or broken additive ring identity], [#eqref("eq:frg-identity")],
    [Operative self], [Matched removal $S_k^(+,-e)$ alters later $O$ ($t > k$)], [Same-cut feedback or zero-record substitution for absence], [#eqref("eq:awareness-active"), #eqref("eq:operative-self")],
    [Delivery], [Same visible bank after 111 sites, 21 mounted overlaps against 0 successive], [Infer both banks from one], [#secref("subsec:ao-transcription")],
    [Acquisition], [315/315 rotations open, 1/24 equal-bank starts opens, 17 of the 23 failures still active], [Infer opening from equal banks], [#secref("subsec:ao-transcription")],
    [Guard], [Archived bit-33 comparison at contact 933 ended there], [Full child after suppression], [#secref("subsec:ao-transcription")],
    [Order], [At 132 on cut 3 the joint signs are minus and zero], [Equal guarded responses or nonzero linear control], [#appref("app:cc-framed-spellings")],
    [Arrival], [At least $2m$ scalar readings per rail, four suffice on the path], [Claim three suffice for 0010 and 0001], [#secref("subsec:ao-frozen-wave")],
    [Edge offers], [Both edge directions generate GL(4,2), a fixed word preserves linear differences], [Background effect at fixed linear incidence], [#secref("subsec:ao-edge-offers")],
    [Ladder], [Rung, perimeter, filled faces give ranks 2, 1, 0], [Erase the rung when $partial_1 partial_2=0$], [#secref("subsec:ao-chain-fusion")],
    [Three scopes], [One cut gives $(+1,-1,0)$ before weighting. Verify the outer return], [Count two releases], [#eqref("eq:shedding-route-partition")],
    [Transcription], [Selected words restore the source, an open bridge admits backflow], [Infer release from restoration], [#secref("subsec:ao-chain-fusion")],
    [Winding], [Same attacks, $(+35,+35)$ or $(-7,+5)$], [Recover turns from pitches alone], [#appref("app:cc-c6-winding")],
    [Whole frame], [Short triples fix 0, general hex fixes both zero roles], [Octal 7, mixed modes or nonzero fill], [#appref("app:cc-framed-spellings")],
    [Five trits], [243 ternary words fit a byte, 1024 four-state words do not], [Discard a hinge], [#appref("app:cc-framed-spellings")],
    [Blind cut], [Exchanged passive readers leave the a|Ω prefix fixed], [Reader selects an offer or a clock], [#appref("app:dc-declared-edge")],
    [Flux node], [Keep gate indices for opposed units, two zeros or no gates at sum zero], [Merge distinct channels], [#secref("subsec:ao-flux-folding")],
    [Contact shell], [4D–3D–2D–1D–0D preserves the sum on matched blocks], [Drop the shell term on shrinking], [#secref("subsec:ao-flux-folding")],
    [Shedding], [At zero surplus all shares vanish, only the normalized chord is unbound], [Count a read as cadence], [#eqref("eq:recipient-event-lattice")],
    [Cheap trace], [One answer and validity per fibre across octaves], [Lose a needed distinction or add a primitive], [#appref("app:dc-algebra")],
    [Frame cut], [Separate cut, cadence, width and current per window], [Divide by zero width or lose overhang], [#eqref("eq:burden-overhang")],
    bottomrule,
  )
}
  ],
  caption: [Master structural audit and falsification matrix across the compacted A$Omega$D Main spine.],
) <tab:main-audit-falsification-matrix>
