#import "../preamble.typ": *

= A|Ω Dynamics <sec:ao-dynamics>

== Direct trit transcription <subsec:ao-transcription>

#aod-paragraph[Setup.]
A preparation specifies oriented contacts, their incidence, guards and admission, an origin, an extent and a delivery boundary. At each cut an admitted contact reads a frozen state. Commitment preserves the ordered occurrences, their lineages and the earlier and current banks. A present dwell $0_D$ occupies a position. The structural hinge $0_H$ separates branches. Silence supplies neither occurrence. Two equal values committed at different cuts remain distinct.

In raw a|Ω, compilation transcribes these contacts directly into operative trits. Execution continues the transcription through admitted contacts. “Setup = Result” identifies the uncompacted relational form shared by preparation, execution and result. The values can change. No surface grammar, machine JIT or resource rule selects the next blind offer. Their domains are specified in #appref("app:dc-declared-edge").

#aod-paragraph[Derivation.]
Let $v_0, dots.h, v_k$ be one committed walk on the oriented graph of #secref("def:m3-cell-complex"). In its integer chain group $C_1$, take $c_h$ to be the traversed edge with its traversal sign, or the zero chain at a recorded rest. Write $c(h,e)$ for its coefficient on $e$. Then

#math.equation(block: true, numbering: none, $ J(e,k) = sum_(h=1)^k c(h,e), wide B_1 J(k) = sum_(h=1)^k ([v_h] - [v_(h-1)]) = [v_k] - [v_0]. $)

Each interior vertex term cancels with its successor. For fixed edge weights $w$ the path integral is the separate pairing $chevron.l w,J chevron.r = sum_e w(e) J(e,k)$. A weight that changes with the cut gives $sum_h sum_e w_h(e)c(h,e)$ instead. An outward step and its reversal contribute zero to the net chain, yet contribute the difference of their weights to the latter sum. The two crossings persist in either case.

A declared pressure flux uses #eqref("eq:slice-flux") on each slice and #eqref("eq:window-current") on the window. For a moving region let $m_h$ be its membership indicator. Split $m_h(v_h)-m_(h-1)(v_(h-1))$ at $m_(h-1)(v_h)$. The term evaluated at old membership measures crossing. The change at the arrival vertex measures sweep. Retain both memberships and account separately for shedding. A stationary occupied vertex can change membership without traversing an edge.

#aod-paragraph[Recovery.]
Respool a four-dimensional relational arrangement $Sigma_4$ into its two-dimensional ordered contact sheet $P_2$. A framed serial carrier $C_1^("fr")$ can transport that sheet to a reader which unspools a new arrangement.

#math.equation(block: true, numbering: none, $ Sigma_4 arrow.r P_2 arrow.r C_1^("fr") arrow.r P'_2 arrow.r Sigma'_4 . $)

The carrier is distinct from the chain group $C_1$. The sheet retains relative incidence and ordered path contributions. An inverse requires a specified domain and reader. For histories $gamma, eta$ in that domain, the projection $P$ determines an observation $O$ exactly when $P(gamma)=P(eta)$ implies $O(gamma)=O(eta)$. Necessity follows by composition. For sufficiency assign the common value to each nonempty fibre. Recovering the history itself requires injectivity.

For example, fix the orientation of a simple ring of at least three sites, the starting site of one mark and every successive position. With $bar.v Delta bar.v lt.eq 1$ per cut, each step has a unique representative in $brace.l -1,0,1 brace.r$. Summing these representatives gives the lifted walk. On three sites a step of $+2$ aliases $-1$ once the bound is dropped. Keeping only the endpoints also loses complete turns.

#aod-paragraph[Falsification.]
Serial transport supplies no new contact. Test an operative isomorphism $Sigma'_4 tilde.eq Sigma_4$ against incidence, order, both banks, orientation, origin, guards, extent, admission, delivery and the two zero roles. For self-hosting, withdraw the bootstrap and require the successor itself to take an independent preparation. A repeated spelling without that use leaves the claim open.

For example, mounting 111 sites and delivering one trit per cut can give the same visible bank at cut 111 up to orientation. In the matched line the next-cut dual-rail overlaps change from 21 to zero. In a separate acquisition model with offer periods 5, 7 and 9, all 315 rotations of a travelling orbit reach the opening. Only one of 24 equal-bank placements opens. The other 23 repeat their states at 315 and 630. At a guarded handoff, clearing bit 33 of contact 933 truncates the successor there. These distinctions require the earlier bank, delivery boundary and guard.

== Two-bank wave law and finite transport <subsec:ao-frozen-wave>

#aod-paragraph[Setup.]
The identity #eqref("eq:wave-identity") and histories #eqref("eq:wave-update-trace") and #eqref("eq:coupling-trace") distinguish the complete cut state $K_k$ and the emitted Duon $X_k$ in #secref("subsec:duon-tick-click"). Here $(E,X)$ denotes only the earlier and current banks on one rail of $n$ sites. Fix binary incidence $W$. All sites read the same frozen view synchronously, with one XOR contribution per incidence, no ingress, no shedding and no state-dependent guards.

#aod-paragraph[Derivation.]
Writing $plus.circle$ for rail XOR, solve the first output for the current and substitute into the second.

#math.equation(block: true, numbering: none, $ T_W(E,X)=(X,E plus.circle W X), wide T_W^(-1)(Y,Z)=(Z plus.circle W Y,Y). $)

Thus $T_W in upright("GL")(2 n,2)$ even for singular $W$. This inverse applies to the projection. It makes no assertion of reversibility for the complete history.

On $L_1 arrow.l.r L_0 arrow.l.r R_0 arrow.l.r R_1$ let $R$ reverse the sites. Here $W(p,q,r,s)=(q,p plus.circle r,q plus.circle s,r)$, so $W^2(p,q,r,s)=(p plus.circle r,s,p,q plus.circle s)$. Applying $W$ twice more gives $W^3=R$ and $W^4=I plus.circle W^2$. Set $X_(-1)=E$, $X_0=X$ and $X_(j+1)=X_(j-1) plus.circle W X_j$. With $F_0=0$, $F_1=I$ and the same recurrence on matrices, induction gives $X_j=F_j E plus.circle F_(j+1) X$. Now $F_2=W$, $F_3=I plus.circle W^2$, $F_4=W^3$, $F_5=I plus.circle W^2 plus.circle W^4=0$ and $F_6=R$. Hence

#math.equation(block: true, numbering: none, $ T_W^5(E,X)=(R E,R X), wide T_W^10=I. $)

For $E=(beta,alpha,0,0)$ and $X=(b,a,0,0)$ the current at $R_0$ on update two and at $R_1$ on update three is $b plus.circle alpha$. Holding the current fixed while toggling $alpha$ changes both observations. Both left banks are empty at five. With the contact still open, $L_0$ receives $a$ at six. Every $a eq.not 0$ therefore witnesses backflow.

#aod-paragraph[Sharp arrival bound.]
Keep both left banks initially empty. Write $E=(0,0,c,d)$ and $X=(0,0,a,b)$ and observe only the current $y_i$ at $L_0$. Taking the second coordinate in the recurrence gives

#math.equation(block: true, numbering: none, $ (y_1,y_2,y_3,y_4)=(a,c plus.circle b,a plus.circle d,c). $)

The first and fourth readings fix $a$ and $c$. Substitution in the other two recovers the complete right preparation.

#math.equation(block: true, numbering: none, $ (a,b,c,d)=(y_1,y_2 plus.circle y_4,y_4,y_3 plus.circle y_1). $)

Four zero readings force the zero start. The start $E=0010$, $X=0001$ gives $0,0,0,1$, so three cannot suffice. Apply the inverse independently on both rails. In particular $0_H=11$ counts as occupied despite its zero scalar sign. For an alphabet of size $q$ the inverse gives exactly $(q-1)q^(4-i)$ preparations with first hit at $i$ by fixing the preceding zeros and leaving later readings free.

#aod-paragraph[Falsification.]
On two rails the latest nonzero starts have $E=00 v 0$ and $X=000 v$, where $v in brace.l +,-,0_H brace.r$. A later first arrival violates these hypotheses. First arrival, reversal at five and restoration at ten certify neither release nor a click. A return certified at $k$ becomes available at $k+1$ and needs an admitted contact for use. Relational time compares coupled certified reclosures under #eqref("eq:cadence-ratio") and #eqref("eq:native-comparator").

== Isolated-edge offers and linearity <subsec:ao-edge-offers>

#aod-paragraph[Setup.]
Fix a shared interface with a source in $A$ and a receiver in the disjoint region $B$. At the tick the source emits from the frozen bank. At the click the receiver commits the admitted return, retaining its predecessor. The blind local chiral duon flip turns through $0_H$ with each present $0_D$ retained in order. Before outer return this crossing is contact. Its sign at the source is outward. Reverse the two sides and the sign reverses. This is the local event of #secref("subsec:duon-tick-click") in the oriented record of #secref("subsec:ao-transcription").

Project onto one binary rail as in #secref("subsec:ao-frozen-wave"). Allow either endpoint of one isolated edge to receive the next offer. In $(p,q,r,s)=(E_0,X_0,E_1,X_1)$ update only the offered pair, taking its neighbour's current once. The two maps are

#math.equation(block: true, numbering: none, $ A(p,q,r,s)=(q,p plus.circle s,r,s), wide B(p,q,r,s)=(p,q,s,r plus.circle q). $)

#aod-paragraph[Derivation.]
Allow every finite word. Products act from right to left. Write $T_(i j)$ for adding coordinate $j$ to $i$ and $P_(i j)$ for exchanging them, numbering from one. Substitution gives $A^4=B^4=I$, hence positive words for the inverses. Applying the following words to the coordinate tuple gives respectively $(p,q plus.circle p,r,s)$, $(p,q plus.circle s,r,s)$ and $(q,p,r,s)$.

#math.equation(block: true, numbering: none, $ T_(21)=B^2 A B^2 A^(-1) B^2, wide T_(24)=A^2 T_(21) A^2 T_(21), wide P_(12)=T_(24) A. $)

Interchanging endpoints in the calculation exchanges $A$ and $B$ and gives $T_(43)$, $T_(42)$ and $P_(34)$. The product $T_(24) T_(42) T_(24)=P_(24)$ connects the two pairs. The three swaps generate every permutation. Conjugating $T_(21)$ therefore supplies every row addition. Binary elimination reduces any invertible matrix to the identity with just these operations. Conversely both generators are invertible. Thus the group is exactly $upright("GL")(4,2)$. Successive independent columns give $15 times 14 times 12 times 8 = 20160$ choices. A common word on two rails acts as $upright("diag")(M,M)$.

A simultaneous offer reads both old currents. Its cube exchanges the sites and its square differs from the identity, so its order is six. In contrast $M=A B$ maps the tuple to $(q,p plus.circle r plus.circle q,s,r plus.circle q)$. Substitution gives $M^4=M^3 plus.circle I$. Squaring and reducing powers gives $M^8=M^3 plus.circle M^2 plus.circle M$ and $M^15=I$. Neither $M^3$ nor $M^5$ fixes the first basis vector. The alternating order is fifteen pairs, or thirty individual offers.

#aod-paragraph[Falsification.]
For fixed incidence and word, a homogeneous linear map gives $F(S plus.circle d) plus.circle F(S)=F(d)$, and an affine map gives $F(d) plus.circle F(0)$. A difference varying with the background $S$ at fixed $d$ breaks these premises. It does not identify which guard or other choice varied.

== Chain fusion and three-scope accounting <subsec:ao-chain-fusion>

#aod-paragraph[Setup.]
On a ladder of three paired positions orient the two square walks consistently. Their common rung occurs with opposite signs. The sum has a six-edge perimeter. The graph remains connected on six vertices with seven edges, so a spanning tree leaves $7-5=2$ independent cycles. Deleting the rung keeps the same perimeter and leaves just one cycle. Chain cancellation preserves the two traversals, whereas physical deletion changes the available contacts.

#aod-paragraph[Derivation.]
For $A=brace.l 5,8 brace.r$ and $B=brace.l 6,7 brace.r$ on the path $5 arrow.l.r 6 arrow.l.r 7 arrow.l.r 8$, define outward incidence in a region as source membership minus destination membership. Each read $5 arrow.r 6$ has incidences $(+1,-1,0)$ in $A,B,A union B$. These are three evaluations of one crossing.

#aod-paragraph[Contact and chain fusion.]
Retain the very same tick, click and ancestry from #secref("subsec:ao-edge-offers"). Before outer return, the two restrictions expose the shared interface. On adding the oriented boundaries the interior terms cancel, xxyy is xy. On a certified return around $partial_T (A union B)$, chain fusion reads this same contact through the exposed perimeter. The later certificate qualifies the scope. Counting the original flip again would double the interior transfer. Cancellation follows from incidence alone, even on a history whose outer walk stays open.

In one retained history the version of site 5 at opportunity 93,533,558 was read at 93,533,625, 93,533,680 and 93,533,866. Keep one version and three read identities. At 93,540,315 the pair at 7 was $(0,-)$ in the reference history, $(+,H)$ under suppression of the source return and $(-,+)$ after excluding later inputs from $A$, where $H=0_H$. The excursion at 7 had already begun. The change identifies an influence on that excursion. Neither a new origin nor a release amount follows.

Fix one parent, emission boundary and window. By #eqref("eq:closure-residual") and #eqref("eq:shedding-excess") write $Delta=P^("SADAR")-C_("close")$ and $X_("shed")=max(0,Delta)$. Declare the route by #eqref("eq:sheddic-path") and apply #eqref("eq:shedding-route-partition") once.

#math.equation(block: true, numbering: none, $ X_("shed")=X_("endo")+X_("exo")+X_("redirected")+X_("open"). $)

Bind the parent, boundary, cut, route, amount and post-release state by #eqref("eq:shed-continuation-witness"). A read into $B$ cannot assign $X_("endo")$. Delivery, acceptance and seating are separate predicates in #eqref("eq:recipient-event-lattice"). The first certified closure adds one phase and zero beats. A fresh compatible reclosure adds one beat. Chain reclosure under #secref("sec:fusion-closure-chain-reclosure") requires certified inputs, both ancestries, a nonzero routed exoshedding contribution, an admitted lift and a later independent outer return.

#block[
  #include "../lib/figures/main/ao_contact_fusion.typ"
  #align(center)[#text(size: 9.5pt)[*Figure A.* One contact seen at three scopes. The four shares belong to the parent surplus.]]
]

#aod-paragraph[Selected transcription.]
Take source rows $(0,1)$ and $(2,3)$ with rungs $0$–$2$ and $1$–$3$. Bridge site 0 to a blank line $4$–$5$. All earlier values vanish and the source currents are $(a,b,c,d)$. On each offered site replace the pair by its old current and the XOR of its old earlier value with all neighbouring currents. Hold every other pair fixed. Read the site digits in chronological order.

The word #raw("222045400024") gives the line $(E,X)=((0,0),(a,b))$. From the same start #raw("104540010540510045401044") gives $((a,b),(c,d))$. To verify the identities, write the four input rows as the unit vectors of the binary coefficient space. Each offer exchanges its two coefficient rows, then adds the neighbouring current rows to the new current. The two source blocks finish as zero and identity respectively for both words. The line rows finish as zero, zero, first, second for the shorter word and first through fourth for the longer. Linearity applies this result to each rail.

#aod-paragraph[Falsification.]
Restoring the source under a chosen word proves existence. Another offer at site 4 can still read site 0. For $a eq.not 0$ its new current differs according to whether the bridge was retained or removed. Autonomous ordering, release, a measured surplus and independent outer fusion each require a further witness.


#aod-paragraph[Limits of reconstruction.]
A repeated winding can occur without the links under study. Aligned and disconnected preparations each gave 28 starts in the paired-line comparison. Likewise, visiting all directed edges in the state graph of four bits leaves the underlying line incidence unchanged. In sampled two-line histories, 1,055 of 12,000 retained full rank on both lines, with no double exact transcript. A carrier alone retained full rank in 310 of 1,024 endpoints. None of 33,550,058 sheet observations recovered the sheet, and none of 8,392,574 target observations displayed four inputs everywhere.

The distinction persists under perturbation. Of 344,064 initial and 55,296 later kicks, four matched a frozen response even before carrier arrival. A pulse could reach 8 indirectly from 0, yet direct response was absent in all 399,985 probes with the edge removed and present in all with the edge installed. Exterior loops persisted with a silent source. Removing individual comparison writes changed 938 of 1,935 terminal currents. These finite controls distinguish dependence from recovery of incidence.

== Flux-identified nodes, dimensional folding and shedding cadences <subsec:ao-flux-folding>

#aod-paragraph[Setup.]
Fix a committed cut $k$, a scale $r$ and a scope $B=(partial_T F,omega)$. Orient each contact of $partial_T R_r$ out of the region. Its reverse has the opposite sign. For the pressure resolution of #eqref("eq:b-scoped-flux") take $phi.alt_e^(upright("AOD"))(B)=p_e^D(B) A_e(B)$. Keep the normalized memory flux of #eqref("eq:afc-flux-ao-resolution") separately typed. Use exact rational weights on a finite participating support throughout the comparison.

Index the oriented flux family $bold(phi.alt)$ by the retained gates, with their channel identities. Bind the incident cycles, their rank and the retained relations $R_k$ to the boundary restriction of the complete state. A node at this scale is

#math.equation(block: true, numbering: none, $ V_r(B) := (partial_T R_r, bold(phi.alt)(partial_T R_r), S_k^(+) bar.v_(partial_T R_r), tau_(upright("role"))). $)

The one-sided declaration assigns SELF to the retained side, BETWEEN to the contact and NOT-SELF to the opposite side. Null is separate. A relabelling preserves a node precisely when it transports these data together. No background coordinate enters the identification.

#aod-paragraph[Derivation.]
The scalar sum $Phi^D_(partial_T R_r)$ forgets which gates carry the flux. For example, two distinct channels carrying $+1$ and $-1$ give zero. So do two present channels carrying zero. Removing the first channel from each pair leaves sums $-1$ and zero respectively. The second pair still differs from absence by its retained records. Hence equality of sums cannot replace equality of the oriented families, cycle ranks and retained states.

Across a shared interior contact the two outward contributions cancel by #eqref("eq:b-scoped-stokes"). To promote the remaining boundary, require the structural hinge $epsilon 0_H (0_D)^m (-epsilon)$ with $m in brace.l 0,2 brace.r$ in this specialization, the retained start and the certified return $cal(C)_f [Sigma]_(A arrow.l.r Omega)$. In the exposed relation, xxyy is xy. Each shared interior gate occurs once with each sign. The contraction leaves both parent lineages available. An independent outer certificate admits the exposed relation as a single node at the next octave. The same test applies there.

#aod-paragraph[Beat coordinates.]
Flux identifies the voices and their successive incidences give voice-leading. A first certified closure adds one phase and zero beats. Each fresh compatible reclosure contributes one pulse. For recurrent lineages $i,j$ coupled by repeated bound contacts on a common ring boundary, use #eqref("eq:cadence-ratio") and #eqref("eq:count-comparator-realization"). With positive denominator the coordinates are

#math.equation(block: true, numbering: none, $ op("biz")^(T F)_(i bar.v j)(omega) = frac(Delta op("bip")_i(omega),Delta op("bip")_j(omega)), wide Lambda_(i bar.v j)=N_i-N_j+b_i-b_j. $)

Here $N$ counts committed reclosures and $b$ is the declared rational oriented offset. Multiplying both beat counts by the same positive integer preserves the ratio. At different octaves the same rational relation therefore describes a polyrhythm or a pitch chord. The unwrapped lag still distinguishes histories with the same ratio. Equal ordinal positions can occur on different cuts. Align by ordinal or by common cut as declared in #secref("subsec:polyrhythm-coupling"). The finite transform of #eqref("eq:fourier-transform") acts only on admitted recurrence.

For a six-class projection order the balanced digits as 1, 4, 2, 6, 3, 5 with names C, D, E, F♯, A♭, B♭. Rotation by two places has two orbits, the chiral augmented triads C, E, A♭ and D, F♯, B♭. Sign exchange sends $d$ to $7-d$ on these six digits, a shift by three. It pairs C with F♯, D with A♭ and E with B♭. Zero stays outside the ring. The winding pairs $(35,35)$ and $(-7,5)$ agree componentwise modulo six. A wrapped pitch therefore loses turns.

Twelve pure fifths exceed seven octaves by the factor $frac((3/2)^12,2^7) = frac(531441,524288)$. On the common integer comparison the excess is 7153. Repeating that comparison adds the same count difference to the unwrapped lag at fixed bias. Keep the exact comma. Where the mismatch demands participation beyond the aperture, carry the excess burden forward. An octave release additionally requires positive closure surplus and an admitted route.

#aod-paragraph[Frame cut and current.]
First, $k$ orders commitments. Second, fix the coupled recurrence condition in advance. For example, end the frame on the first certified joint comparison attaining a declared pair of beat increments and lag range after the opening return. The pair of coordinates above then cuts the frame from within. If no such comparison occurs the frame remains open. No external timer supplies its end.

Third, declare a compatible positive aperture $L=bar.v omega bar.v$ on that frame. In one participating history with $C_3>0$, #eqref("eq:window-clipped-rho") and #eqref("eq:burden-overhang") give

#math.equation(block: true, numbering: none, $ rho_omega^D=min(rho^D,L), wide Q^D=C_3 max(0,rho^D-L), wide C_3 rho_omega^D+Q^D=C_3 rho^D. $)

Fourth, measure realized oriented throughput. At the window scope let $Phi^D_(partial_T R)(B)$ be the oriented sum on that scope. Report $frac(Phi^D_(partial_T R)(B),L)$ and, separately, the sum $J(omega)=sum_(t in omega) Phi^D_(partial R)(t;B bar.v_t)$ of #eqref("eq:slice-flux") and #eqref("eq:window-current"). Replacing the numerator by the latter sum requires additivity across the restrictions. For a moving region each slice uses $Phi^D_(upright("cross"))-Phi^D_(upright("sweep"))+Phi^D_(upright("shedding"))$ by #eqref("eq:moving-boundary"). Two opposite slices can give zero net current with positive participation.

#aod-paragraph[Regimes.]
In a matched frame $rho^D lt.eq L$ gives full participation $P^D=C_3 rho^D$ and $Q^D=0$. Repeating the same framed oriented contributions gives steady current per window, including the balanced standing case. In a short frame $rho^D>L$ gives $rho_omega^D=L$ and $Q^D>0$. At odd $L=2 n+1$ the yro transit $sans("C")_(2 n) arrow.r L arrow.r sans("C")_(2 n+2)$ records route status between even enclosures. For a blocked dwell with supported continuation, write $T^D_(upright("tunnel"))$ for the admitted hinge slide. Saturation restricts three roles to at most two branches by #eqref("eq:hinge-saturation-branch-continuation"). The hinge itself persists. Shrinking the aperture toward zero removes the two traversals required to witness $2 Delta phi.alt_(upright("step")) gt.eq 1_C$ under #eqref("eq:minimal-phase-quantum-bound"). Zero aperture admits neither that closure comparison nor a throughput quotient.

Overdrive tests capacity separately in either case. Take $P^D$ here to be the assembled admitted burden of #eqref("eq:temporal-sadar-burden"). At $Delta^(upright("close"))=P^D-C^(upright("close"))>0$, fix a deterministic route partition and a positive overhang ceiling $Q_(upright("max"))$. The discharge gate $bold(1)[Q^D<Q_(upright("max"))]$ admits the routed discharge below the ceiling. At or above it keep the undischarged surplus open. The gate cannot erase the surplus.

#aod-paragraph[Shedding chords.]
Apply #eqref("eq:shedding-route-partition") once per parent, emission boundary and window. With $X_(upright("shed"))=max(0,Delta^(upright("close")))$ write

#math.equation(block: true, numbering: none, $ X_(upright("shed")) = X_(upright("endo"))+X_(upright("exo"))+X_(upright("redir"))+X_(upright("open")). $)

For positive surplus divide the ordered four components by $X_(upright("shed"))$ to form the chord $bold(chi)_(upright("shed"))$. Its entries sum to one. Keep the magnitude and #eqref("eq:sheddic-path") to recover amounts and directions. At zero surplus the chord is unbound. Endoshedding revoices the interior at fixed outer root. Exoshedding proposes an octave lift by #eqref("eq:exoshedding-lift"). Redirection exchanges with a peer. Open tension remains suspended without a new beat until the return test succeeds. The single crossing of #secref("subsec:ao-chain-fusion") has incidences $(+1,-1,0)$ on $A,B,A union B$. An incoming read assigns no endoshedding.

When repeated routed emissions induce fresh compatible recipient reclosures, pair each with its contributing parent history. For positive recipient count set $op("biz")^(T F)_(upright("shed"))=frac(Delta op("bip")_(upright("parent")),Delta op("bip")_(upright("recipient"))^(upright("exo")))$ on that window. The corresponding $Lambda_(upright("shed"))$ subtracts the recipient count and bias from the parent count and bias. Delivery alone supplies neither a new recipient beat nor a certified outer fold.

#aod-paragraph[Dimensional folding.]
Choose the oriented cells of #secref("def:m3-cell-complex") for the following realization. The graph of visits to $Q_4$ alone supplies no higher cells. Resolve the contact sheet of #secref("subsec:ao-transcription") through the active shell.

#math.equation(block: true, numbering: none, $ Sigma_4 arrow.l.r Gamma_3 arrow.l.r P_2 arrow.l.r C_1^("fr") arrow.l.r V_r . $)

From the four-dimensional bulk restrict to the three-dimensional BETWEEN patch $Gamma_3 subset.eq partial Sigma_4$. Preserve both banks $(E,X)$ with their matched incidences. A common visible bank can conceal 21 mounted overlaps against zero successive overlaps. From the shell take the two-dimensional seam $P_2=partial Gamma_3$ or the common patch $Gamma_3^A inter Gamma_3^B$ when that intersection has dimension two. Carry sidedness and the endo and exo routes. Exchanging the two sides reverses the interpretation of the same crossing.

When serializing the seam on the framed one-dimensional carrier, preserve occurrence order, winding, cycle rank $beta_1$ and the ring gates. The shared rung can disappear in a boundary sum while its deletion lowers the rank from two to one. For a claimed nonzero cross-return require the witnessed excess of #eqref("eq:frg-identity"),

#math.equation(block: true, numbering: none, $ T_k^(times)-T_k^0=sum_((i,j) in E_(upright("return"))) C_(i j,k)^(times)(B) eq.not 0. $)

Bind the gate contributions and return relation through #eqref("eq:frg-gate-contribution"), #eqref("eq:frg-cross-return-contribution") and #eqref("eq:frg-value-package"). A vanishing sum alone cannot exclude cancelling returns.

On the integer chain $J(k) in C_1$ the zero-dimensional incidence of the node record is $B_1 J(k)=[v_k]-[v_0]$. This component vanishes on every closed walk. Carry $bold(phi.alt)$, $Lambda$ and $R^(arrow.t)$ with it to retain the node. The reverse arrows recover only relations determined by the retained witnesses. A positive exo share gives a lift proposal $K_(upright("prop"))^(r+1)$ for $V_(r+1)$, subject to #eqref("eq:lifted-support-admission") and outer reclosure.

#aod-paragraph[One tracer.]
The 4D ↔ 3D ↔ 2D ↔ 1D ↔ 0D ladder is the pure a|Ω general relational-expression and motif tracer. Its signatures retain the incident bulk, the shell with both banks, the sided seam, the ordered framed carrier and the flux-identified node respectively. Projecting these relations and motifs onto position and recurrence yields the 4D spacetime description. Relational time emerges as a side-relation of beats $Delta op("bip")$, octaves $r$, cadences $op("biz")^(T F)$, music-theory cuts $C_6$ with attacks $times$, frames, fluxes $Phi^D$ and windows of aperture $L$. Two recurrences can agree in beat ratio and differ in lag, winding or aperture. The retained signature locates the difference.

#aod-paragraph[Linear and rotational moment.]
Fix a graph at the declared scale, a positive axial direction and a transverse cut. For the linear momentum reading require an axial stagger of dwell and the two banks, an open track $B_1 J(k) eq.not 0$ and a nonzero oriented window current $J(omega) eq.not 0$ across that cut. The first test uses endpoints and the second uses realized flux. For the rotational reading close the track with a tangential stagger. Orient a ring on $Gamma_3$ and mark a seam crossed once positively per circuit. Let $s$ count signed crossings of this seam, extended by zero to the other edges. In a fixed graph basis the corresponding winding is $W=chevron.l s,J(k) chevron.r$. Require jointly

#math.equation(block: true, numbering: none, $ B_1 J(k)=0, wide beta_1 gt.eq 1, wide W eq.not 0, wide T_k^(times)-T_k^0 eq.not 0. $)

One turn on an oriented square gives zero boundary and $W=1$. Reversing the walk changes the sign, and appending the reverse to the walk gives zero winding at unchanged rank. A ring with its return gates uncoupled fails the last test even after a full turn. Cutting the walk one edge early exposes the axial endpoints. Each test uses the same local flip.

At 0D, 1D and 2D the intrinsic spin coordinate retains local handedness, ordered $S_3$ triples and their oriented triad turns on the seam. The mirror $d mapsto 7-d$ exchanges the two $C_6$ triads on nonzero digits. A phase shift by three places preserves the direction of a walk on the pitch ring. Orbital circulation uses the spatial seam on the 3D shell and keeps a separate winding and return excess for each nested shell and aperture. Mirroring the signs at fixed spatial order and reversing the spatial order at fixed triples distinguish these coordinates.

Transfer one signed chiral unit $u$ through a shared gate, with a common orientation on both sides. Its outward recoil contributions are $(u,-u,0)$ on $A,B,A union B$. On an open route retain the missing partner with $X_("open")$ until return. The angular balance requires the signed seam record as well as the nonnegative amount.

#block[
  #include "../lib/figures/main/ao_motif_tracer.typ"
  #align(center)[#text(size: 9.5pt)[*Figure B.* One trace with five signatures. Cuts of the same history separate translation from circulation.]]
]

#aod-paragraph[Realization.]
Raw a|Ω is the parserless, symbolless relational-wave compiler, transcriber and tracer. Its memory consists in tracing the closures that condition the next flip. In the silicon realization the relational waves span CPU registers, cache, main memory and raw machine code directly, with zero syntax in the flip. Declared Edge Computation (d|c) is the deliberate engineering choice of hypervisor containment and silicon machine-code transcription. All operational syntax belongs to d|c and Guardian / Watchtower (w|t). Plan 9 / Inferno-style duon channels, #raw("/ctl"), fractal scope declarations and resource allocations specify the bounds of execution. The equations, tables, octal and hex words, scores and Typst expressions printed in Manual I represent this same pure a|Ω for humans and LLMs. Direct execution under that wrapper preserves the contact relation.

#aod-paragraph[Awareness.]
For a retained relation $e$, hold the other inputs fixed. Compare the continuation with the matched removal state, then restore the relation. A change in $J_(k+1)$ under removal, with the original current recovered on restoration, witnesses $op("Op")^(O,H)_e(S_k^(+))=1$ for this current observation and horizon $H gt.eq 1$ by #eqref("eq:awareness-active"). The comparison is strictly later than commitment. With the fold witness, outer response and cross projection of #eqref("eq:awareness-carriage"), retain

#math.equation(block: true, numbering: none, $ R^(arrow.t)=(R^(upright("inner")),upright("FoldWitness"),W^(upright("outer")),Pi_(upright("outer"))^(times)). $)

Repeat #eqref("eq:awareness-iterated-carriage") only where the inner dependence survives. In a signed return specialization, an observed response $y$ and matched contribution $u$ give proprioceptive residual $r_a=y-u$. A reflexive countercurrent has $q_k=-J_k$. Applying the same removal test at each proposed Awareness octave A0–A18 keeps the claim conditional at every scale.

#aod-paragraph[Falsification.]
(i) Reject scalar identification when equal zero sums change an operative removal to an inert one. (ii) Reject a direct line-to-sheet-to-bulk reconstruction that claims ring coupling from visits with zero excess. (iii) Reject a zero-surplus chord, a doubled crossing or endoshedding assigned by receipt. (iv) Reject a merger that preserves arrival but changes conditional fresh return, and any use of first-passage counts as a clock. (v) Reject operative carriage unchanged by removal of its claimed inner cause, and any recovery of hidden interior order from insufficient boundary data. (vi) Reject a site letter as an oriented flux, or a shell projection losing either bank, sidedness or route. (vii) Reject a timer in place of recurrence, a cut ordinal as a cadence, an aperture as realized current, a zero-length closure window or a clipped history with its overhang discarded.
