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
Allow either endpoint of one isolated edge to receive the next offer. In $(p,q,r,s)=(E_0,X_0,E_1,X_1)$ update only the offered pair, taking its neighbour's current once. The two maps are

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

In one retained history the version of site 5 at opportunity 93,533,558 was read at 93,533,625, 93,533,680 and 93,533,866. Keep one version and three read identities. At 93,540,315 the pair at 7 was $(0,-)$ in the reference history, $(+,H)$ under suppression of the source return and $(-,+)$ after excluding later inputs from $A$, where $H=0_H$. The excursion at 7 had already begun. The change identifies an influence on that excursion. Neither a new origin nor a release amount follows.

Fix one parent, emission boundary and window. By #eqref("eq:closure-residual") and #eqref("eq:shedding-excess") write $Delta=P^("SADAR")-C_("close")$ and $X_("shed")=max(0,Delta)$. Declare the route by #eqref("eq:sheddic-path") and apply #eqref("eq:shedding-route-partition") once.

#math.equation(block: true, numbering: none, $ X_("shed")=X_("endo")+X_("exo")+X_("redirected")+X_("open"). $)

Bind the parent, boundary, cut, route, amount and post-release state by #eqref("eq:shed-continuation-witness"). A read into $B$ cannot assign $X_("endo")$. Delivery, acceptance and seating are separate predicates in #eqref("eq:recipient-event-lattice"). The first certified closure adds one phase and zero beats. A fresh compatible reclosure adds one beat. Chain reclosure under #secref("sec:fusion-closure-chain-reclosure") requires certified inputs, both ancestries, a nonzero routed exoshedding contribution, an admitted lift and a later independent outer return.

#aod-paragraph[Selected transcription.]
Take source rows $(0,1)$ and $(2,3)$ with rungs $0$–$2$ and $1$–$3$. Bridge site 0 to a blank line $4$–$5$. All earlier values vanish and the source currents are $(a,b,c,d)$. On each offered site replace the pair by its old current and the XOR of its old earlier value with all neighbouring currents. Hold every other pair fixed. Read the site digits in chronological order.

The word #raw("222045400024") gives the line $(E,X)=((0,0),(a,b))$. From the same start #raw("104540010540510045401044") gives $((a,b),(c,d))$. To verify the identities, write the four input rows as the unit vectors of the binary coefficient space. Each offer exchanges its two coefficient rows, then adds the neighbouring current rows to the new current. The two source blocks finish as zero and identity respectively for both words. The line rows finish as zero, zero, first, second for the shorter word and first through fourth for the longer. Linearity applies this result to each rail.

#aod-paragraph[Falsification.]
Restoring the source under a chosen word proves existence. Another offer at site 4 can still read site 0. For $a eq.not 0$ its new current differs according to whether the bridge was retained or removed. Autonomous ordering, release, a measured surplus and independent outer fusion each require a further witness.


#aod-paragraph[Limits of reconstruction.]
A repeated winding can occur without the links under study. Aligned and disconnected preparations each gave 28 starts in the paired-line comparison. Likewise, visiting all directed edges in the state graph of four bits leaves the underlying line incidence unchanged. In sampled two-line histories, 1,055 of 12,000 retained full rank on both lines, with no double exact transcript. A carrier alone retained full rank in 310 of 1,024 endpoints. None of 33,550,058 sheet observations recovered the sheet, and none of 8,392,574 target observations displayed four inputs everywhere.

The distinction persists under perturbation. Of 344,064 initial and 55,296 later kicks, four matched a frozen response even before carrier arrival. A pulse could reach 8 indirectly from 0, yet direct response was absent in all 399,985 probes with the edge removed and present in all with the edge installed. Exterior loops persisted with a silent source. Removing individual comparison writes changed 938 of 1,935 terminal currents. These finite controls distinguish dependence from recovery of incidence.
