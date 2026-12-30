// Native Typst authority for Manual §8: exact internal double-slit cross-return (RC-030) and short-window RCD shedding (RC-038).
#import "../preamble.typ": *

= Exact Internal Fixtures <manual:cross-return-short-window>


#aod-paragraph[Setup and calculation card.]
Declared gates, windows, and signed integer bins determine the slit accounting
identity and exact $delta_3$ residuals (#raw("RC-030")); declared motif support,
channel capacity, and closure targets determine clipped pressure, pending overhang,
and shedding surplus (#raw("RC-038")). All evaluations are conditional exact
zero-float arithmetic under #secref("manual:calculation-spine"). These tables supply
internal comparators and falsifiers—never an empirical probability law or a routed
lifetime prediction.

#aod-noteblock("Scope")[This section carries exact A$Omega$-internal fixtures: Dimonhexon double-slit cross-return, short-window duration-clipping, exact $delta_3$ residual tallies, and sheddic route audits.]

#aod-noteblock("Data-support class")[These are D0 exact internal fixtures. Inputs are declared integer gates, channels, windows, and comparator bins. Comparator fixtures record $O_k , Delta^(bb(Z))_k , delta_(3,k)$; route-audit fixtures record $Delta_(upright("close"))$, $X_(upright("shedding"))$, and $op("SheddicPath")$.]


== Dimonhexon cross-return fixture <manual:cross-return:dimonhexon-slit>

#aod-noteblock("Scope")[This subsection is a boundary-restriction test: a stable Dimonhexon closure enters a slit boundary, undergoes duon-cycle handoff across the restricted boundary/window, and recloses into target bins.]

#aod-provenance[#mainsection("main:subsec:fractal-field-ring-gate")\;
#mainequation("main:eq:sadar-operator-cycle").]

#aod-paragraph[Setup.]
Declare the slit scope and carried form:

#math.equation(block: true, numbering: none, $ bold(upright(a))_(upright("slit")) tack.r (F_(1":"2":"6) ,R_(upright("slit")) , partial R_(upright("slit")) , omega_(upright("slit")) ), wide B_(upright("slit")) = ( partial F_(1":"2":"6) , omega_(upright("slit")) ), $)

#math.equation(block: true, numbering: none, $ 1":"2":"6 = upright("Dimonhexon"). $)

The boundary-restricted handoff follows the exact chain

#math.equation(block: true, numbering: none, $ upright("Dimonhexon") arrow.r.long W_(omega) [D_i mu D_j ] arrow.r.long Delta^(chi upright("lag")) arrow.r.long bold(upright(A))_F (B_(upright("slit")) ) arrow.r.long "local reclosure bins". $)

For one gate $g_a$ and target bin $k in K_(upright("bin"))$, summing over the bound
discrete-window cut index $t in omega$ (kept strictly distinct from the bin index $k$)
gives the one-gate contribution

#math.equation(block: true, numbering: none, $ S^(lr((a)))_k = sum_(t in omega) sum_(gamma :g_a arrow.r.squiggly k) kappa_k SADARop_(B bar.v t) (C_(gamma) ), $)

with $S^(lr((b)))_k$ defined analogously for the second gate $g_b$.

#aod-remark[Retained closure supplies the particle-like term, boundary-constrained handoff supplies the wave-like term, and local reclosure supplies the hit-like term.]


== Recurrent-ring double-slit cross-return <manual:cross-return:ring-double-slit>

#aod-noteblock("Scope")[This subsection applies the main-note fractal field ring gate to the Dimonhexon slit handoff.]

#aod-paragraph[Setup.]
Declare the recurrent ring field on cyclic vertex set $V_N$ and adjacency $E_N$:

#math.equation(block: true, numbering: none, $ bold(upright(a))_(upright("ring")) tack.r (F_(upright("ring")) ,R_(upright("ring")) , partial R_(upright("ring")) , omega_(upright("ring")) ), wide B_(upright("ring")) = ( partial_T F_(upright("ring")) , omega_(upright("ring")) ), $)

#math.equation(block: true, numbering: none, $ V_N = brace.l 0,1, dots.h ,N - 1 brace.r , wide E_N = brace.l (i,i + 1 mod N),(i,i - 1 mod N):i in V_N brace.r . $)

Fix two boundary gates and the discrete target-bin set:

#math.equation(block: true, numbering: none, $ g_a ,g_b in partial_T R_(upright("ring")) , wide k in K_(upright("bin")) . $)

#figure(
  kind: image, [
#include "../../lib/figures/manual/double_slit_cross_return_setup.typ"
  ],
  caption: [Recurrent-ring double-slit cross-return setup. Two boundary gates produce independent one-gate contributions; the no-cross baseline is the sum of one-gate contributions, and the cross-return contribution produces the declared cross-return fixture.],
) <fig:manual-recurrent-ring-double-slit>

#aod-paragraph[Derivation.]
The independent two-gate baseline is

#math.equation(block: true, numbering: none, $ T^0_k = S^(lr((a)))_k + S^(lr((b)))_k . $)

Summing coupled paths across the bound discrete-window cut dummy $t in omega$
(distinct from target bin $k in K_(upright("bin"))$) defines the cross-return term

#math.equation(block: true, numbering: none, $ C^(times)_k (B) = C_(a b,k)^(times) (B) = sum_(t in omega) sum_(gamma :g_a arrow.l.r g_b arrow.r.squiggly k) kappa_k SADARop_(B bar.v t) (C_(gamma) ). $)

Adding the baseline and cross-return yields the recurrent ring value

#math.equation(block: true, numbering: none, $ T^(times)_k = T^0_k + C^(times)_k , $)

and therefore the exact bin-level audit identity

#aod-boxed($ display(T^(times)_k - T^0_k = C^(times)_k .) $)


=== Exact double-slit fixture <manual:cross-return:exact-double-slit-fixture>

#aod-paragraph[Specialization (#raw("RC-030")).]
The released A$Omega$-internal integer-bin fixture compares the recurrent ring value
$T_k^(times) = T_k^0 + C_k^(times)$ against the declared comparator $O_k$ via the
exact signed residual $Delta^(bb(Z))_k = T^(times)_k - O_k$ and ternary tally
$delta_(3,k) (T^(times) ,O) = (s_k^(lr((3))) ,m_k )$.

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/dimonhexon_double_slit_ring_paths.csv",
  columns: (auto, auto, auto, auto, auto, auto, auto, auto),
  align: (right, right, right, right, right, right, right, right),
  size: 8.5pt,
  headers: (
    [$k$], [$S_k$], [$T^0_k$], [$C^(times)_k$], [$T^(times)_k$], [$O_k$], [$Delta^(bb(Z))_k$], [$delta_(3,k)$],
  ),
  cells: (
    (kind: "minus", col: "k_bin"),
    "S_k",
    "T0_k",
    (kind: "minus", col: "C_cross_k"),
    "T_cross_k",
    "O_k",
    (kind: "minus", col: "Delta_Z_k"),
    (kind: "tuple", cols: ("s3_sign", "m_mag")),
  ),
)
  ],
  caption: [Dimonhexon slit handoff: exact $delta_3$ reclosure-bin fixture (#raw("RC-030"), live from #raw("dimonhexon_double_slit_ring_paths.csv")).],
) <tab:manual-dimonhexon-double-slit-fixture>

Here $C^(times)_k = T^(times)_k - T^0_k$. At the center bin ($k = 0$),

#math.equation(block: true, numbering: none, $ T^(times)_0 = 96, wide O_0 = 95, wide Delta^(bb(Z))_0 = 1, wide delta_(3,0) = ( + 1,1), $)

and across all eleven bins $k in brace.l - 5, dots.h , + 5 brace.r$,

#math.equation(block: true, numbering: none, $ sum_k T_k^(times) = 448, wide sum_k O_k = 448, wide sum_k Delta^(bb(Z))_k = 0, wide sum_k m_k = 6. $)

#figure(
  kind: image, [
#include "../../lib/figures/manual/double_slit_reclosure_fixture.typ"
  ],
  caption: [Dimonhexon double-slit reclosure fixture (#raw("RC-030")). Cross-return changes the two-gate distribution; the exact internal comparison is recorded by $delta_3$.],
) <fig:manual-double-slit-reclosure-fixture>

#figure(
  kind: table, [
#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (auto, auto),
    align: (left, left),
    inset: (x: 4.5pt, y: 2.6pt),
    table.header(
      toprule,
      [Symbol], [Meaning],
      midrule,
    ),
    [$S^(lr((a)))_k$], [one-gate contribution from $g_a$ into bin $k$],
    [$S^(lr((b)))_k$], [one-gate contribution from $g_b$ into bin $k$],
    [$T^0_k$], [independent gate-sum value],
    [$C_(a b,k)^(times) (B)$], [cross-return contribution from $g_a arrow.l.r g_b$ into bin $k$],
    [$T^(times)_k$], [recurrent ring value],
    [$O_k$], [declared fixture comparator, if used],
    [$Delta_k^(bb(Z))$], [exact signed integer fixture residual],
    [$delta_(3,k) (T^(times) ,O)$], [exact ternary signed residual tally],
    bottomrule,
  )
}
  ],
  caption: [Recurrent-ring cross-return symbol table.],
) <tab:manual-recurrent-ring-symbols>

#aod-noteblock("Status")[Released A$arrow.l.r Omega$-internal field-ring fixture verified in exact zero-float ternary arithmetic (#raw("RC-030")).]

#aod-paragraph[Engine path-pair generator and physical-law separation.]
Vector #raw("RC-030") genuinely executes the finite $C_6$ ($(V_6 , E_6 )$) two-step
path-pair generator (#raw("frg_dimonhexon_double_slit_ring"), tabulated in
#raw("manual/data/boundary_sadar/dimonhexon_double_slit_ring_paths.csv") and
verified by #raw("dec-engine --sector boundary_sadar --verify-vectors --check-zero-float")) across symmetric gates
$g_a = - 2, g_b = + 2$ and bins $k in brace.l - 5, dots.h , + 5 brace.r$ in exact
zero-float #raw("TritWord")/#raw("TritRatio") arithmetic: single-gate path pairs
burn contiguous optional dwell (#raw("00") / $0_D$) under hexon aperture
saturation live via #raw("TritWord.burn_contiguous_dwell") while preserving the
mandatory structural hinge (#raw("11") / $0_H$), two-gate cross-return pairs
pack into 4-bit #raw("ChiralPair4") registers, and exact summation reproduces
$sum_k T^0_k = 410$, $sum_k C^(times)_k = 38$,
$sum_k T^(times)_k = 448$ ($410 + 38 = 448$), $sum_k Delta^(bb(Z))_k = 0$, and
$sum_k m_k = 6$.

External physical detector and exposure probability laws remain strictly separated
from this internal path-pair generator. Signed internal contributions are not
physical probabilities: any downstream empirical comparison must declare separate
detector, loss/throughput, and exposure rules distinguishing expected counts,
unconditional detection including loss, and detected-bin conditional normalization
so normalization never erases throughput.

#aod-provenance[#mainsection("main:subsec:fractal-field-ring-gate")\;
#mainequation("main:eq:b-scoped-flux")\;
#mainequation("main:eq:frg-cross-return-contribution")\;
#secref("manual:cross-return:dimonhexon-slit").]

#aod-remark[The independent gate-sum value records independent reclosure; the recurrent ring value records redistributed returned-current coupling.]


== Short-window fixture scope <manual:short-window:scope>

#aod-noteblock("Scope")[This section is A$Omega$-internal. It tests short-window $rho^D$-clipping, pending overhang, closure residual, and sheddic path status without external comparison.]

#aod-paragraph[Setup.]
Declare the short-window fixture scope

#math.equation(block: true, numbering: none, $ bold(upright(a))_(upright("sw")) tack.r (F_(upright("sw")) ,R_(upright("sw")) , partial R_(upright("sw")) , omega_(upright("sw")) ), wide B_(upright("sw")) = ( partial F_(upright("sw")) , omega_(upright("sw")) ). $)

#aod-paragraph[Duration-domain declaration.]
These reductions declare $R^(upright("asym")) = upright("id")$ and the additive
native count realization, so $rho^D = R D$ in this specialization. The window is a
count in that same domain, giving scalar participation
$rho^D_(omega) = min ( rho^D , bar.v omega bar.v )$; neither structural support
$R D$ nor the coupled $upright("RCD")$ object is clipped. The baseline Dimonon
support used below is

#math.equation(block: true, numbering: none, $ Pi (1":"2) = 2^1 + 2 = 4, wide H_(mu) = 1, wide rho^D_(1":"2) = R D^(lr((1))) (1":"2) = 2 dot.op 4 + 1 = 9, $)

while record length $L_M$ remains distinct from path-derived scalar $rho^D$.

#figure(
  kind: image, [
#include "../../lib/diagrams/short_window_setup.typ"
  ],
  caption: [Short-window RCD fixture flow. The path-derived $rho^D$ is clipped by the declared window to produce $rho^D_(omega)$, while pending overhang $Q^D$ and closure residual $Delta^(upright("close"))$ are kept separate from shedding excess.],
) <fig:manual-short-window-setup>


== Shared fixture equations <manual:short-window:equations>

#aod-paragraph[Derivation.]
For a candidate record $M$ in declared scope $B$, evaluate the five exact integer
quantities:

#math.equation(block: true, numbering: none, $ rho^D_(omega) (M;B) = min ( rho^D (M;B), bar.v omega bar.v ), $)

#math.equation(block: true, numbering: none, $ Q^D (M;B) = C_3 max (0, rho^D (M;B) - bar.v omega bar.v ), $)

#math.equation(block: true, numbering: none, $ P^D (M;B) = C_3 rho^D_(omega) (M;B), $)

#math.equation(block: true, numbering: none, $ Delta^(upright("close")) (M;B) = P^D (M;B) - C^(upright("close")) (M;B), $)

#math.equation(block: true, numbering: none, $ X_(upright("shedding")) (M;B) = max (0, Delta^(upright("close")) (M;B)). $)

#aod-noteblock("Remark")[$Delta^(upright("close"))$ records signed closure residual, whereas $X_(upright("shedding"))$ records nonnegative surplus only. Negative closure residuals remain deficits or open checks, never sheddic surplus.]


== Closure-dependent and surplus fixtures <manual:short-window:fixture-table>

Keeping $Delta^(upright("close"))$ and $X_(upright("shedding"))$ distinct prevents
closure-deficit records from being misread as sheddic surplus.

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/rest_energy_fractal_accessors_live.csv",
  filter-col: "table_id",
  filter-values: ("short_window_4row",),
  columns: (auto, auto, auto, auto, auto, auto, auto, auto, auto, auto),
  align: (center, center, center, center, center, center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Row], [$C_3$], [$rho^D$], [$L_M$], [$bar.v omega bar.v$], [$rho^D_(omega)$], [$Q^D$], [$P^D$], [$C^(upright("close"))$], [$Delta^(upright("close")) ,X_(upright("shedding"))$],
  ),
  cells: (
    (kind: "raw-wrap", col: "field_id"),
    "M",
    "C_f",
    "Pi_alpha",
    "H_mu",
    "RD_AO",
    "window_len",
    "rho_omega",
    "P_D",
    "Q_D",
  ),
)
  ],
  caption: [Short-window RCD and shedding fixtures. All records use $C_3 = 3$ and $rho^D = R D^(lr((1))) (1":"2) = 9$ (live from #raw("rest_energy_fractal_accessors_live.csv")).],
) <tab:manual-short-window-fixtures>


== The $1":"2":"7$ closure-dependent fixture <manual:short-window:127>

For $1":"2":"7$, the window is shorter than path-derived support:

#math.equation(block: true, numbering: none, $ rho^D_(omega) = min (9,7) = 7, wide Q^D = 3(9 - 7) = 6, wide P^D = 3 dot.op 7 = 21. $)

Against lower closure $C_6 = 18$, the fixture carries surplus ($Delta^(upright("close")) = 3$, $X_(upright("shedding")) = 3$):

#math.equation(block: true, numbering: none, $ Delta^(upright("close")) = 21 - 18 = 3, wide X_(upright("shedding")) = 3, $)

whereas against upper closure $C_8 = 24$, it is closure-deficient:

#math.equation(block: true, numbering: none, $ Delta^(upright("close")) = 21 - 24 = - 3, wide X_(upright("shedding")) = 0. $)

Hence $1":"2":"7$ is closure-dependent.


== The $1":"2":"9$ surplus fixture <manual:short-window:129>

For $1":"2":"9$, the window matches full path-derived support:

#math.equation(block: true, numbering: none, $ rho^D_(omega) = min (9,9) = 9, wide Q^D = 0, wide P^D = 3 dot.op 9 = 27. $)

Against $C_8 = 24$,

#math.equation(block: true, numbering: none, $ Delta^(upright("close")) = 27 - 24 = 3, wide X_(upright("shedding")) = 3, $)

producing the nine-window surplus fixture.


== The $1":"2":"10$ clipped retained fixture <manual:short-window:1210>

For $1":"2":"10$, candidate record length exceeds path-derived support, so clipping
caps participation at $9$:

#math.equation(block: true, numbering: none, $ rho^D_(omega) = min (9,10) = 9, wide Q^D = 0, wide P^D = 27. $)

Against $C_(10) = 27$,

#math.equation(block: true, numbering: none, $ Delta^(upright("close")) = 0, wide X_(upright("shedding")) = 0, $)

yielding a clipped retained check.


== Sheddic path audit <manual:short-window:shedpath-audit>

#aod-paragraph[Falsification and witness ordering.]
The sheddic path audit requires an explicit target channel from

#math.equation(block: true, numbering: none, $ upright("SheddicPath")(X_(upright("shedding")) ) in brace.l E_2 ,sans("C")_6 ,sans("C")_8 ,sans("C")_(10) , dots.h ,sans("C")_(2 n) brace.r . $)

The four pressure tuples above supply amounts only. Complete routing must separately
bind route identity, allocated amount, conservation, and—whenever retention is
claimed—a retained-form and lifetime/window witness; positive surplus alone supplies
none of those certificates. When a routed surplus emits a shed continuation
(#mainequation("main:eq:shed-continuation-witness")), downstream delivery, acceptance,
seating, initial recipient origin closure, and later compatible reclosure remain
separate witness-ordered stages (#mainequation("main:eq:recipient-event-lattice"));
routed surplus alone proves no recipient reclosure. A missing route leaves that stage
incomplete, and a deficit remains an open check unless a declared closure completion
is supplied.


#aod-paragraph[Setup. Reading a support on four axes.]
Use the fold of #mainsection("main:subsec:ao-flux-folding"). On two arcs meeting at $0_H$, admit one opposed chiral pair per site. A tick exposes the current sign. On a bound click the site keeps its old value in $E$ and takes the opposite in $X$. Across $0_D$ keep both values and the occupied position. Count changed pairs on either side of the hinge after commitment. Call these ordered counts $p,q$. A string $p:q:L$ abbreviates this reading and a positive aperture $L=bar.v omega bar.v$. Even 3:3:6 is a d|c reading. No site can consult that string.

#let quotient(n,d) = {
  if d==0 {return "unbound"}
  let g=calc.gcd(n,d)
  str(calc.quo(n,g))+if g==d {""} else {"/"+str(calc.quo(d,g))}
}
#let arc(seed) = seed.clusters().map(c=>{
  let x=if c=="+" {1} else {-1}
  (x,-x)
})
#let count(a) = a.filter(((e,x))=>e*x == -1).len()
#let chord(v) = if v.sum()==0 {"unbound"} else {"("+v.map(u=>quotient(u,v.sum())).join(", ")+")"}
#let pocket(a,b,l,enclosure:none) = {
  let p=count(arc(a))
  let q=count(arc(b))
  let c=p+q
  let rd=2*(calc.pow(q,p)+q)+1
  let w=calc.min(rd,l)
  let lag=arc(a).first().first()
  let stagger=((lag,-lag),(lag,lag))
  let early=stagger.map(t=>int(t.first()!=t.last()))
  let caught=stagger.map(t=>int(t.first()!=(-lag)))
  let delta=early.first() - early.last()
  let offset=caught.first() - caught.last()
  assert(delta==1 and offset==0)
  let j=range(l).map(i=>if i < w {c*delta} else {0}).sum()
  let gates=(j,-j)
  let op=gates.filter(f=>gates.sum() - f!=gates.sum()).len()
  let cost=if enclosure!=none {c*calc.min(rd,enclosure)} else {j}
  let x=calc.max(0,j - cost)
  let voice=(0,0,0,x)
  assert(j+c*(rd - w)==c*rd and voice.sum()==x)
  (name:(p,q,l).map(str).join(":"), lead:delta, settled:offset, l:l, rd:rd, w:w, q:c*(rd - w), j:j, rate:quotient(j,l), op:op, stand:2*j, net:gates.sum(), cost:cost, x:x, chord:chord(voice))
}
#let widths=range(6,11)
#let scan=widths.map(l=>pocket("+","−−",l,enclosure:if l==7 or l==9 {8} else {l})) + widths.map(l=>pocket("+++","−−",l)) + ("−−−","−−−−").map(b=>pocket("+++",b,6))
#let shells=range(4,11,step:2).map(n=>pocket("+","−−",n,enclosure:n))
#let results(rows,shell:false) = block(breakable:false)[
  #set text(size:8.5pt)
  #align(center)[
    #table(columns:(auto,auto,auto,auto,auto,auto,auto,auto,auto,auto,auto,auto),align:center,inset:(x:3.5pt,y:2.6pt),stroke:none,
      table.hline(),table.header(if shell {[Seat]} else {[Read]},[$R D$],[$L$],[$rho_omega^D$],[$Q^D$],[$J_+$],[$Phi_+^D / L$],[Op],[$Lambda$],[$P^(D,"stand")$],[$X$],[$bold(chi)_"shed"$]),table.hline(stroke:0.4pt),
      ..rows.map(r=>(if shell {if r.l==4 {[$E_4$]} else {[$sans("C")_(#r.l)$]}} else {if r.l==r.rd and r.x>0 {[#raw(r.name)$""_("yro")$]} else {raw(r.name)}},
        [#r.rd],[#r.l],[#r.w],[#r.q],[#r.j],[#r.rate],[#r.op],[#r.lead → #r.settled],[#r.stand],[#r.x],[#r.chord])).flatten(),table.hline())
  ]
]
#aod-paragraph[Derivation.]
In the symmetric single-hinge preparation of #mainequation("main:eq:single-hinge-symmetric-fixture") take $Pi=q^p+q$, $R D=2Pi+1$ and $C_3=p+q$. By #mainequation("main:eq:burden-overhang"), $W=rho_omega^D=min(R D,L)$, $P=C_3 W$ and $Q^D=C_3(R D-W)$. In particular, replacing 1:2 by the equal ratio 2:4 changes the duration from #pocket("+","−−",6).rd to #pocket("++","−−−−",6).rd.

*Flux.* Compare the exposed outgoing gate with its opposed copy. On each participating slice take unit lag response with the indicated orientation in #mainequation("main:eq:b-scoped-flux-expanded"). The two fluxes are $+P,-P$. The next signed sum changes on removing either gate and returns on restoration. Op counts those operative channels in the pair. At the passive wall this test concerns the read alone and sends nothing back.

*Beat.* In this finite comparison require a joint origin and end on the first compatible return of each arm after origin with equal offsets. One beat each gives ratio one. Apply the stated aperture to that frame. A short frame clips the burden, a matched frame admits it all. With no such witnesses the table gives conditional capacities only. In particular $L$ counts neither seconds nor automatic reclosures.

*Lead–Lag.* For each active pair let the first arm click while the other dwells, then let the second catch up. Between the marks the changed $(E,X)$ on the first side leads by one position. Interchanging sides reverses $Delta chi^"lag"$. With one newly certified recurrence on the leading side, $Lambda=N_i-N_j+b_i-b_j$ goes from zero to one and back to zero on equal offsets. The lag column shows the two reads on this certified comparison. A dwell by itself earns no beat. On the fixed additive boundary of #mainequation("main:eq:window-current") the single outward gate gives $J_+(omega)=P$ and $Phi_+^D/L=P/L$. Restoring its opposed copy gives $J=0$ with $P^(D,"stand")=2P$ by #mainequation("main:eq:cluster-chiral-parity-split"). Standing pressure survives cancellation. Without additivity recompute the two observables separately.

*Octave.* Compare one gate with its specified cost. For 1:2 use three times the admitted span of the even seat, borrowing eight for both odd windows. For the other supports take the retained burden itself as the comparison cost. Put any unused positive surplus in the open voice until an emission is witnessed. These choices isolate the aperture effect.

#results(scan)

#aod-paragraph[Specialization. Tetron and outer shells.]
Hold the same 1:2 gate pair against the seat sequence of #mainsection("main:subsec:support-enclosure-even-sequence"). Set the aperture equal to the seat count for this comparison. The tetron is the inner four-seat enclosure. The hexon, octon and decon are outer enclosures. None of these seat names fixes a duration or proves a lift.

#results(shells,shell:true)

#let alt=pocket("+","−−",7,enclosure:6)
#let unit=(1,1,1,1)
#metadata((task10:"support", supports:scan, shells:shells, alternate:alt, equal:chord(unit)))
The odd transit 1:2:9 over the octon is the yro case. It is matched and overdriven. At width seven the cost #alt.cost instead of #scan.at(1).cost changes the residual from #(scan.at(1).j - scan.at(1).cost) to +#alt.x at unchanged overhang #alt.q. Deep clipping of the 3:2 family persists across the scan. The 3:3 parents and passive 3:4 wall are shorter in aperture than their returns.

#aod-paragraph[Falsification.]
Apply #mainequation("main:eq:shedding-route-partition") once on the emitting side. For $X_"shed"=max(0,P-C^"close")>0$ divide the endo, exo, redirected and open amounts by their sum in that order. Four witnessed unit shares would give #chord(unit). A zero sum leaves the chord unbound. Retain direction and magnitude. At the overhang ceiling block discharge and keep the surplus open. An internal change keeps the root, redirection reaches a peer and only admitted exoshedding with independent outer reclosure realizes #mainequation("main:eq:exoshedding-lift"). A signed crossing into the recipient cannot be counted again as endoshedding.

== Audit hooks <manual:short-window:audit-hooks>

#aod-noteblock("Audit")[Every short-window fixture records $rho^D_(omega)$, $Q^D$, $Delta^(upright("close"))$, and $X_(upright("shedding"))$ separately. Sheddic surplus is nonnegative only; completed routing additionally requires a declared sheddic path and its conservation witness.]

#aod-provenance[#mainequation("main:eq:window-clipped-rho")\;
#mainequation("main:eq:burden-overhang")\;
#mainequation("main:eq:sheddic-path")\;
#mainequation("main:eq:shed-continuation-witness")\;
#mainequation("main:eq:recipient-event-lattice")\;
#secref("manual:short-window:scope").]

#aod-remark[This section is A$Omega$-internal: it prepares the exact clipping and conservation mechanics reused by rest-energy and boundary-current records without introducing an external comparison target.]


== Five-boundary short-window clipping and shedding D.E.C. ledger <manual:short-window:dec-clipping-ledger>

#aod-paragraph[Setup and engine verification (#raw("RC-038")).]
Declare the short-window clipping and enclosure boundary stack

#math.equation(block: true, numbering: none, $ B_(upright("core")) arrow.r B_(omega) arrow.r B_(upright("close")) arrow.r B_(upright("shed")) arrow.r B_(upright("ext")). $)

Vector #raw("RC-038") (#raw("dec_short_window_rcd_clipping")), verified alongside
#raw("RC-030") by #raw("dec-engine --sector boundary_sadar --verify-vectors --check-zero-float") in
#raw("manual/data/boundary_sadar/short_window_rcd_dec_ledger.csv"), evaluates exact
single-channel window clipping $rho^D_(omega) = min (R D, bar.v omega bar.v )$,
active pressure $p^D = 3 rho^D_(omega)$, pending overhang
$Q^D = 3 max (0, R D - bar.v omega bar.v )$, and odd-window shedding
$X_(upright("shedding")) = max (0, p^D - C_(upright("close")) )$ across $1":"2$
($R D = 9$), $3":"3$ ($R D = 61$), and $3":"4$ ($R D = 137$). Every row satisfies
exact integer conservation $p^D + Q^D = 3 R D$ ($27$, $183$, and $411$), while
positive shedding $X_(upright("shedding")) = 3$ activates uniquely on the full odd
Dimonon window $(1":"2, bar.v omega bar.v = 9)$ exceeding $sans("C")_8 = 24$.

#figure(
  kind: image, [
#include "../../lib/figures/manual/short_window_boundary_feynman.typ"
  ],
  caption: [Short-window boundary gate $B_(omega)$ clipping $3 R D$ into active pressure $p^D = 3 rho^D_(omega)$ and retained overhang $Q^D$ with exact conservation $p^D + Q^D = 3 R D$ (#raw("RC-038"), #raw("short_window_rcd_dec_ledger.csv")).],
) <fig:manual-short-window-boundary-feynman>

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/short_window_rcd_dec_ledger.csv",
  columns: (1.10fr, 0.90fr, 0.95fr, 0.95fr, 0.90fr, 1.00fr, 1.15fr, 1.55fr, 1.50fr),
  align: (left, right, right, right, right, right, right, right, right),
  size: 8.0pt,
  inset: (x: 3.0pt, y: 3.5pt),
  headers: (
    [Support], [$R D$], [$bar.v omega bar.v$], [$rho^D_(omega)$], [$p^D$], [$Q^D$], [$C_(upright("close"))$], [$X_(upright("shedding"))$], [$p^D + Q^D$],
  ),
  cells: (
    "support",
    "RD",
    "window_len",
    "rho_omega",
    "p_D",
    "Q_D",
    "C_close",
    "X_shedding",
    "total_3RD",
  ),
)
  ],
  caption: [Engine-bound short-window RCD clipping, overhang conservation, and odd-window shedding D.E.C. ledger (#raw("RC-038"), live from #raw("short_window_rcd_dec_ledger.csv")).],
) <tab:manual-short-window-dec-ledger>


