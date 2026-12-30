// Native Typst authority for Manual §10: hydrogen-facing shell tests, exact rational series (RC-031), and concentric shell wavelet d|c ledger (RC-039).
#import "../preamble.typ": *

= Hydrogen-facing Shell Tests <manual:hydrogen-shell-tests>


#aod-paragraph[Setup and calculation card.]
The declared signed shell ladder generates exact zero-float D0 rational transition
differences and within-series ratios verified independently by retained vectors
#raw("RC-031") (#raw("hydrogen_shell_exact_series.csv")) and #raw("RC-039")
(#raw("hydrogen_shell_dec_transitions.csv")) across the Lyman, Balmer, and Paschen
series before any external constant or scale enters. Carried wavelength, frequency, and
energy targets remain quarantined external O0 comparisons at
$B_(upright("ext")) = sans("Q")_(upright("ext"))$ sharing each series baseline; their
display precision is not a measurement uncertainty. Full experimental comparison still
requires a source adapter binding exact NIST-ASD / Hydrogen Handbook rows,
observed-versus-Ritz and air-versus-vacuum conventions, uncertainty semantics, and
shared-denominator covariance under #secref("manual:calculation-spine").


== Shared hydrogen-facing shell declaration <manual:hydrogen:scope>

#aod-noteblock("Scope")[This section declares a signed shell comparison ladder, derives its exact rational transition differences and series ratios in D0 arithmetic (#raw("RC-031"), #raw("RC-039")), and quarantines downstream NIST wavelength, frequency, and energy comparisons at $B_(upright("ext")) = sans("Q")_(upright("ext"))$.]

#aod-noteblock("Data-support class")[Hydrogen shell tests instantiate D0 exact shell-ratio fixtures (#raw("RC-031"), #raw("RC-039")), separated from O0 quarantined spectral observable-map comparisons. Error quantities are shell-ratio or spectral-map residuals.]

#aod-paragraph[Setup.]
Declare the hydrogen-facing shell scope and integer shell family:

#math.equation(block: true, numbering: none, $ bold(upright(a))_H tack.r (F_H ,R_H , partial R_H , omega_H ), wide B_H = ( partial F_H , omega_H ), wide S_n , med n in bb(Z)_(gt.eq 1) . $)

For the hydrogen-facing comparison records, declare the normalized signed shell-pressure ladder

#math.equation(block: true, numbering: none, $ hat(P)^D_(S_n) := - frac(1, n^2). $)

#aod-paragraph[Derivation.]
For any downward transition $n arrow.r m$ with $n > m$, the released normalized pressure magnitude is

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (n arrow.r m) := hat(P)^D_(S_n) - hat(P)^D_(S_m) = frac(1, m^2) - frac(1, n^2) > 0, $)

with signed state change $hat(P)^D_(S_m) - hat(P)^D_(S_n) = - Delta hat(P)^D (n arrow.r m)$.

#aod-boxed($ "Hydrogen shell tests use a declared signed comparison ladder." $)

#aod-noteblock("Remark")[The normalized ladder is a manual comparison choice. The main-note pressure definition remains $p^D = C_3 rho^D_(omega)$.]

#aod-noteblock("Presentation policy")[All A$Omega$ shell ratios in the spectral tables are exact rational D0 values (#raw("RC-031"), #raw("RC-039")). Decimal target ratios, wavelengths, frequencies, and percent errors are quarantined external presentation coordinates; a $z$-score is recorded only when a row carries an explicit uncertainty.]




#figure(
  kind: image, [
#include "../../lib/diagrams/hydrogen_shell_setup.typ"
  ],
  caption: [Hydrogen-facing shell-cycle ladder. The released shell-pressure magnitude is calculated before measured wavelengths and external energy-coordinate comparisons are attached.],
) <fig:manual-hydrogen-shell-setup>



== Shell-radius comparison <manual:hydrogen:radii>

#aod-paragraph[Specialization.]
The shell-radius geometry comparison records the standard quadratic shell scaling

#math.equation(block: true, numbering: none, $ frac(r_n, r_1) = n^2 . $)


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_radii_live.csv",
  columns: (auto, auto, auto, auto),
  align: (center, center, center, center),
  size: 8.5pt,
  headers: (
    [Shell], [A$Omega$ shell], [Ratio target], [Status],
  ),
  cells: (
    "n",
    "shell",
    "r_n_over_r1",
    "status",
  ),
)
  ],
  caption: [Hydrogen-facing shell-radius ratios (live from #raw("hydrogen_shell_radii_live.csv")).],
) <tab:manual-hydrogen-shell-radii>


== Shell-pressure table <manual:hydrogen:pressure-table>

#aod-paragraph[Specialization (#raw("RC-031")).]
Balmer comparison records fix destination shell $S_2$ ($m = 2$). The exact D0 released-pressure
magnitudes and baseline ratios against $3 arrow.r 2$ (verified in zero-float rational
arithmetic by #raw("RC-031"), #raw("hydrogen_shell_exact_series.csv")) are

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (n arrow.r 2) = frac(1, 2^2) - frac(1, n^2), wide cal(R)_(n arrow.r 2) = frac(Delta hat(P)^D (n arrow.r 2), Delta hat(P)^D (3 arrow.r 2)). $)



#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv",
  filter-col: "series",
  filter-values: ("Balmer",),
  columns: (auto, auto, auto, auto, auto, auto),
  align: (center, center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$Delta hat(P)^D$], [A$Omega$ ratio], [Target ratio], [Error [%]],
  ),
  cells: (
    "line",
    "transition",
    (kind: "rat", col: "delta_P_hat"),
    (kind: "rat", col: "R_AO_exact"),
    "R_target_8dp",
    (kind: "minus", col: "signed_pct_error_6dp"),
  ),
)
  ],
  caption: [Hydrogen-facing Balmer released-pressure ratios. Targets are ratio comparisons against cited Balmer wavelengths (live from #raw("hydrogen_shell_series_with_limits_live.csv")).],
) <tab:manual-hydrogen-pressure-ratios>



== Shell-energy transitions <manual:hydrogen:energy-transitions>

#aod-paragraph[Quarantined external map.]
Measured frequency and energy coordinates enter strictly downstream under the quarantine
of #appref("manual:external-comparison"). Given a cited vacuum wavelength $lambda$,

#math.equation(block: true, numbering: none, $ f = frac(c, lambda), wide E = h_(upright("ext")) f. $)


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_balmer_qext_targets_live.csv",
  columns: (auto, auto, auto, auto, auto),
  align: (center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$lambda_(upright("vac"))$ [nm]], [$f$ [Hz]], [$E$ [eV]],
  ),
  cells: (
    "line",
    "transition",
    "lambda_vac_nm",
    "freq_Hz_sci",
    "energy_eV_8dp",
  ),
)
  ],
  caption: [Hydrogen Balmer comparison targets. Wavelength records follow the NIST Atomic Spectra Database target convention (live from #raw("hydrogen_balmer_qext_targets_live.csv")).],
) <tab:manual-hydrogen-balmer-targets>


== Hydrogen spectral-series extension <manual:hydrogen:spectral-extension>

#aod-noteblock("Choice")[The Lyman and Paschen records use the same normalized shell-pressure ladder as the Balmer records. The destination shell $S_m$ is declared before each transition table; exact D0 ratio evaluation precedes any quarantined wavelength, frequency, or energy export.]

#aod-paragraph[Derivation.]
For a fixed destination shell $S_m$ and downward transition $n arrow.r m$ ($n > m$),
define the exact D0 A$Omega$-internal series ratio $R_(upright("series")) (n arrow.r m) = cal(R)_(n arrow.r m, AO) gt.eq 1$
and its reciprocal baseline-wavelength ratio $lambda_n slash lambda_(m + 1) = 1 slash R_(upright("series")) lt.eq 1$:

#math.equation(block: true, numbering: none, $ R_(upright("series")) (n arrow.r m) = cal(R)_(n arrow.r m, AO) = frac(Delta hat(P)^D (n arrow.r m), Delta hat(P)^D ((m + 1) arrow.r m)) gt.eq 1, wide frac(lambda_n, lambda_(m + 1)) = frac(1, R_(upright("series")) (n arrow.r m)) lt.eq 1. $)

Against quarantined wavelength targets at $B_(upright("ext")) = sans("Q")_(upright("ext"))$,
the inverse-wavelength target ratio is

#math.equation(block: true, numbering: none, $ cal(R)^(lambda ,upright("tar"))_(n arrow.r m) = frac(lambda_((m + 1) arrow.r m), lambda_(n arrow.r m)). $)

Thus the A$Omega$-internal pressure ratio $R_(upright("series")) = cal(R)_(n arrow.r m, AO) gt.eq 1$
compares directly against the measured inverse-wavelength ratio
$cal(R)^(lambda ,upright("tar"))_(n arrow.r m)$, while its reciprocal
$lambda_n slash lambda_(m + 1) = 1 slash R_(upright("series")) lt.eq 1$ records the
dimensionless wavelength contraction across the wavelet d|c ledger below.
External frequency-coordinate and energy export remain downstream. The exact calculation
(#raw("manual/data/boundary_sadar/hydrogen_shell_exact_series.csv"), vector
#raw("RC-031")) evaluates all Lyman ($m = 1$), Balmer ($m = 2$), and Paschen ($m = 3$)
transitions in reduced exact rational arithmetic prior to quarantined NIST-ASD
wavelength comparison.


=== Lyman series <manual:hydrogen:lyman>

For Lyman records, the destination shell is $S_1$. The baseline is $2 arrow.r 1$, with

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (2 arrow.r 1) = 1 - frac(1, 4) = frac(3, 4). $)



#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv",
  filter-col: "series",
  filter-values: ("Lyman",),
  columns: (auto, auto, auto, auto, auto, auto, auto),
  align: (center, center, center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$Delta hat(P)^D$], [A$Omega$ ratio], [$lambda_(upright("vac"))$ [nm]], [Target ratio], [Error [%]],
  ),
  cells: (
    "line",
    "transition",
    (kind: "rat", col: "delta_P_hat"),
    (kind: "rat", col: "R_AO_exact"),
    "lambda_nm",
    "R_target_8dp",
    (kind: "minus", col: "signed_pct_error_6dp"),
  ),
)
  ],
  caption: [Hydrogen Lyman released-pressure ratio audit. Vacuum wavelength targets are downstream comparison records carried by the NIST-ASD target convention (live from #raw("hydrogen_shell_series_with_limits_live.csv")).],
) <tab:manual-hydrogen-lyman-ratios>



=== Paschen series <manual:hydrogen:paschen>

For Paschen records, the destination shell is $S_3$. Pa$alpha$, Pa$beta$, and Pa$epsilon$ carry the NIST Hydrogen Handbook air wavelengths. Pa$gamma$ and Pa$delta$ remain carried targets with source-row and medium bindings unverified. The baseline is $4 arrow.r 3$, with

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (4 arrow.r 3) = frac(1, 9) - frac(1, 16) = frac(7, 144). $)



#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv",
  filter-col: "series",
  filter-values: ("Paschen",),
  columns: (auto, auto, auto, auto, auto, auto, auto),
  align: (center, center, center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$Delta hat(P)^D$], [A$Omega$ ratio], [$lambda_(upright("tar"))$ [nm]], [Target ratio], [Error [%]],
  ),
  cells: (
    "line",
    "transition",
    (kind: "rat", col: "delta_P_hat"),
    (kind: "rat", col: "R_AO_exact"),
    "lambda_nm",
    "R_target_8dp",
    (kind: "minus", col: "signed_pct_error_6dp"),
  ),
)
  ],
  caption: [Hydrogen Paschen released-pressure ratio audit. Wavelengths are carried comparison targets with the source-medium bindings declared in this subsection (live from #raw("hydrogen_shell_series_with_limits_live.csv")).],
) <tab:manual-hydrogen-paschen-ratios>



=== Series-ratio audit <manual:hydrogen:series-audit>

#aod-paragraph[Falsification.]
Retain one source identity for the shared denominator when propagating within-series
ratios. Air wavelengths require source-bound vacuum conversion or a declared
model-to-air observation map with refractive-index applicability and uncertainty;
$c slash lambda_(upright("air"))$ is not a vacuum frequency. Until those bindings are
supplied, the inverse-wavelength comparisons remain quarantined O0 carried-coordinate
diagnostics with physical uncertainty unresolved, strictly separated from the D0 exact
rational ratios of #raw("RC-031") and #raw("RC-039").

#aod-noteblock("Audit")[A spectral-series record carries the destination shell $S_m$, the exact D0 quantity $Delta hat(P)^D (n arrow.r m)$, and—inside $B_(upright("ext"))$—the inverse-wavelength ratio $lambda_((m + 1) arrow.r m) slash lambda_(n arrow.r m)$.]

#aod-provenance[#secref("subsec:shared-shell-path-declaration")\;
#appref("manual:external-comparison").]

#aod-literature-note[Hydrogen spectral-line targets: NIST Atomic Spectra Database #aod-cite("nist-asd")\; Paschen #aod-nowrap[Pa$alpha$], #aod-nowrap[Pa$beta$], #aod-nowrap[Pa$epsilon$] air rows: NIST Hydrogen Handbook #aod-cite("nist-hydrogen-handbook").]




== Error audit <manual:hydrogen:error-audit>

For a transition record $x$, record

#math.equation(block: true, numbering: none, $ Delta cal(R)_x = cal(R)_(x, AO) - cal(R)_x^(upright("tar")) , wide epsilon_x^(upright("sgn")) = 100 frac(Delta cal(R)_x, cal(R)_x^(upright("tar"))). $)

The ratio audits in #tabref("tab:manual-hydrogen-pressure-ratios"), #tabref("tab:manual-hydrogen-lyman-ratios") and #tabref("tab:manual-hydrogen-paschen-ratios") use this formula. Energy errors may be recorded only after the wavelength target and external conversion are declared.


== Audit hooks <manual:hydrogen:audit-hooks>


#aod-noteblock("Audit")[A hydrogen-facing shell record carries the released-pressure magnitude before external comparison, its ratio record, and the wavelength target with its declared source-medium binding.]


#aod-provenance[#secref("subsec:shared-shell-path-declaration")\;
#appref("manual:external-comparison")\;
#secref("manual:hydrogen:scope").]


#aod-literature-note[Hydrogen Balmer targets: NIST Atomic Spectra Database #aod-cite("nist-asd").]



== Five-boundary concentric shell transition and wavelet d|c ledger <manual:hydrogen:dec-wavelet-transitions>

#aod-paragraph[Setup and fixture check (#raw("RC-039")).]
Declare the concentric shell-hierarchy boundary stack separating D0 exact rational shell
ratios from quarantined NIST-ASD wavelength targets:

#math.equation(block: true, numbering: none, $ B_(upright("core")) arrow.r B_(S_n) arrow.r B_(S_m) arrow.r B_(upright("sensor")) arrow.r B_(upright("ext")) = sans("Q")_(upright("ext")). $)

Vector #raw("RC-039") (#raw("dec_hydrogen_shell_wavelet_step")) is verified alongside
#raw("RC-031") against
#raw("manual/data/boundary_sadar/hydrogen_shell_dec_transitions.csv"). It evaluates exact
dimensionless shell-step pressure differences $Delta hat(P)_(n arrow.r m) = 1 slash m^2 - 1 slash n^2$,
baseline-normalized series ratios
$R_(upright("series")) (n arrow.r m) = cal(R)_(n arrow.r m, AO) = Delta hat(P)_(n arrow.r m) slash Delta hat(P)_(m + 1 arrow.r m) gt.eq 1$
(with $6$-decimal display coordinates kept separate from exact rationals), and exact
reciprocal wavelength ratios
$lambda_n slash lambda_(m + 1) = 1 slash R_(upright("series")) lt.eq 1$ across Balmer
($m = 2$), Lyman ($m = 1$), and Paschen ($m = 3$) transitions strictly inside
$B_(upright("core")) arrow.r B_(upright("sensor"))$ without importing an external
Rydberg constant.


#figure(
  kind: image, [
#include "../../lib/figures/manual/hydrogen_shell_wavelet_atlas.typ"
  ],
  caption: [Concentric hydrogen shell boundaries $S_1 dots.h S_6$, outgoing Lyman/Balmer/Paschen wavelet packets across $B_(upright("sensor"))$, and exact within-series rational ratios (#raw("RC-039"), #raw("hydrogen_shell_dec_transitions.csv")).],
) <fig:manual-hydrogen-shell-wavelet-atlas>


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_dec_transitions.csv",
  columns: (1.40fr, 1.15fr, 1.45fr, 1.45fr, 1.45fr, 1.55fr, 1.55fr),
  align: (left, center, right, right, right, right, right),
  size: 8.5pt,
  inset: (x: 3.0pt, y: 3.2pt),
  headers: (
    [Series], [$n arrow.r m$], [$r_n slash r_1 = n^2$], [$Delta hat(P)_(n arrow.r m)$], [$R_(upright("series"))$ (exact)], [$R_(upright("series"))$ (6dp)], [$lambda_n slash lambda_(m + 1)$],
  ),
  cells: (
    "series",
    (kind: "arrow", left: "n", right: "m"),
    "r_n_over_r1",
    "delta_P_hat",
    "R_series_exact",
    "R_series_dec6",
    "lambda_over_base_exact",
  ),
)
  ],
  caption: [Retained exact rational hydrogen shell-transition and wavelet series d|c ledger (#raw("RC-039"), live from #raw("hydrogen_shell_dec_transitions.csv")).],
) <tab:manual-hydrogen-dec-transitions>


== Scale-invariant shell ladder and localized duon-wavelet atlas <manual:hydrogen:fractal-shell-wavelet-atlas>

#aod-paragraph[Scale-invariant D.E.C. evaluation (#raw("RC-046")).]
Across concentric fractal ranks $r in brace.l 0, 1, 2, 3 brace.r$, outward propagation is
represented in zero-float #raw("TritWord") / #raw("TritRatio") arithmetic without importing
external units into $B_(upright("core")) arrow.r B_(upright("sensor"))$. A non-backtracking
walk over the $64$ incident hypercube states $(v, upright("anc")) in V(Q_4) times brace.l 0, 1, 2, 3 brace.r$
transitions cleanly across all five Hamming shells $d_H in brace.l 0, 1, 2, 3, 4 brace.r$
with exact step-$4$ occupancy $(1 slash 9, 0, 2 slash 3, 0, 2 slash 9)$ reaching the antipode
with probability $2 slash 9$. Localized duon wavelet packets deduplicate overlapping closed
integer tick windows ($11 arrow.r 9$ active ticks across $[2, 5] union [4, 7] union [8, 10]$,
declared over inclusive discrete ticks as distinct from half-open $(u, v]$ cut windows in
Main) and preserve structural $0_H$ hinges in both #raw("open_duon") $(0_D , 0_H)$ and
#raw("seated_duad") $(+ 1, 0_H)$, while opposing-chiral wavelets cancel propagating net
current ($0$) and retain positive standing pressure ($P^D_p + P^D_p = 36$).

#aod-noteblock("Coord-0 chiral-flip gate")[At rank $r = 0$ under the Main count basis $a":"b":"c"::"L = upright("Tritrio")^a :: upright("Tetratrio")^b :: upright("Dimon")^c :: op("out")(L)$, canonical #raw("1:0:0::6") ($3":"3":"6$, $R D_p = 61$) couples to the outer #raw("1:2:6") shell ($R D_(12) = 9$) with counter-chiral beat ratio $61 slash (61 - 9) = 61 slash 52$, while inside fused #raw("1:1:0::6") (#raw("Fuse(3:3:6, 3:4:6)"), $R D_n = 137$, $R D_(upright("fuse")) = 99$) the internal $3":"4":"6$ versus $3":"3":"6$ contrast yields $137 slash (137 - 61) = 137 slash 76$, paired with the computed $50$-microslot $Q_4 times mu$ impedance rotor ($9 arrow.r 61$ yields $13$ endo / $37$ exo; $61 arrow.r 137$ yields $19$ visible / $31$ missing; $13 + 19 = 32 = |E(Q_4)|$). Malformed support strings lacking an even outer enclosure $L gt.eq 6$ (such as #raw("1:1:1")) or carrying an empty basis (#raw("0:0:0::6")) fail closed, while lawful Dimon-bearing forms such as #raw("1:0:1::6") remain admitted; external spin-multiplet calibration stays behind #raw("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP").]

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/fractal_shell_wavelet_atlas_live.csv",
  columns: (7fr, 22fr, 8fr, 34fr, 29fr),
  align: (center, left, center, left, left),
  size: 7.5pt,
  inset: (x: 2.6pt, y: 2.8pt),
  headers: (
    [Rank $r$], [Concentric domain], [Class], [Exact #raw("TritRatio") / integer observable], [Producer gate / boundary status],
  ),
  cells: (
    "rank",
    "domain",
    "support_class",
    "exact_observable",
    (kind: "raw-wrap", col: "producer_gate"),
  ),
)
  ],
  caption: [Scale-invariant concentric shell and localized duon-wavelet atlas across fractal ranks $r = 0..3$ (#raw("RC-046"), live from #raw("fractal_shell_wavelet_atlas_live.csv")).],
) <tab:manual-fractal-shell-wavelet-atlas>


== Coord-0 Protium, Deuterium, and Tritium shell energy levels, cluster SADAR, and quarantined maser comparison <manual:hydrogen:hdt-maser-cluster-sadar>

#aod-paragraph[Setup, species-count versus Coord-0 seat syntax, and core-dressed shell ladder (#raw("RC-049")).]
Generalizing the single-proton fixture above via #mainsection("main:subsec:cluster-sadar-scale-invariant"),
#mainequation("main:eq:cluster-sadar-balance"), #mainequation("main:eq:cluster-chiral-parity-split"),
#mainequation("main:eq:cluster-core-shell-chiral-beat"), and #mainequation("main:eq:scale-invariant-cadence-shell-law"),
declare the neutral hydrogen-isotope family on shared outer enclosure $L = 6$ ($sans("C")_6$,
outer $1":"2":"6$ shell carrier with $R D_(12) = 9$). Each record keeps Volume 2's Coord-0
outer-seat syntax #raw("0|-::1:A:0:6<1:0:1::6>") ($A in brace.l 1, 2, 3 brace.r$, where
#raw("<1:0:1::6>") always denotes $1$ active outer shell seat $s = 1$ on $L = 6$) strictly
separate from the species-count tuple $(n_(33), n_(34), n_(12))$ and explicit duration model:
- *Protium (#raw("0|-::1:1:0:6<1:0:1::6>"), species $(1, 0, 1)$, #raw("single_carrier")):*
  one $3":"3$ Tritrio ($Pi_(upright("core")) = 30$, $R D_(upright("core")) = 61$) coupled to
  one outer $1":"2$ Dimon (unpaired parity $(1, 0, 1)$, counter-beat $61 slash 52$, co-beat
  $cal(B)^(+)_(upright("chiral")) = 61 slash 70$, beat contrast $549 slash 1820$, rotor $(13, 37)$).
- *Deuterium (#raw("0|-::1:2:0:6<1:0:1::6>"), species $(1, 1, 1)$, #raw("binary_fuse")):*
  binary fusion $op("Fuse")_B (3":"3, 3":"4)$ ($Pi_(upright("core")) = 30 + 68 = 98$,
  $H_(mu) = 1$, $R D_(upright("core")) = 99$) coupled to one outer $1":"2$ Dimon (unpaired
  parity $(1, 1, 1)$, counter-beat $11 slash 10$, co-beat $cal(B)^(+)_(upright("chiral")) = 11 slash 12$,
  contrast $11 slash 60$, rotor $(22, 28)$), cleanly distinguished from bare nuclear $(1, 1, 0)$ in #raw("RC-046").
- *Tritium (#raw("0|-::1:3:0:6<1:0:1::6>"), species $(1, 2, 1)$, #raw("conditional_chain")):*
  one $3":"3$ Tritrio with one paired $3":"4 + 3":"4$ doublet ($Pi_(upright("core")) = 166$)
  and one outer $1":"2$ Dimon, returning unpaired chiral parity to $(1, 0, 1)$. Because Main
  fixes binary $H_(mu) = 1$ without closing ternary $3$-body hinge count, #raw("RC-049")
  evaluates both conditional chain witnesses: $H_(mu) = 1$ ($R D_(upright("core")) = 167$,
  co-beat $167 slash 176$, contrast $1503 slash 13904$, rotor $(39, 11)$) and $H_(mu) = 2$
  ($R D_(upright("core")) = 168$, co-beat $56 slash 59$, contrast $336 slash 3127$, rotor $(39, 11)$).

Coupling the outer $1":"2$ shell ladder $S_n$ ($n gt.eq 1$) to core $cal(K)$ dresses each
shell standing pressure as $P^D_(S_n) (cal(K)) = - cal(B)^(+)_(upright("chiral")) (cal(K)) slash n^2$,
so #raw("seated_duad") ($E_2^(plus.minus)$, photon-channel) shell kicks evaluate to exact
core-dressed fractions: Lyman-$alpha$ ($3 slash 4 dot.op cal(B)^(+)$: $183 slash 280$,
$11 slash 16$, $501 slash 704$, $42 slash 59$), Balmer-$alpha$ ($5 slash 36 dot.op cal(B)^(+)$:
$61 slash 504$, $55 slash 432$, $835 slash 6336$, $70 slash 531$), and Paschen-$alpha$
($7 slash 144 dot.op cal(B)^(+)$). Intra-isotope ratios cancel $cal(B)^(+)$ identically
($H_(beta) slash H_(alpha) = 27 slash 20$ across all isotopes), while cross-isotope photon
shifts equal $D slash H = 385 slash 366$, $T_1 slash H = 5845 slash 5368$, and
$T_2 slash H = 3920 slash 3599$.

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv",
  columns: (1.42fr, 0.70fr, 1.08fr, 0.45fr, 0.68fr, 0.68fr, 0.84fr, 0.74fr, 0.76fr, 0.68fr),
  align: (left, center, left, right, center, right, right, right, right, center),
  size: 7.0pt,
  inset: (x: 1.8pt, y: 2.5pt),
  headers: (
    [Record], [Species], [Duration model], [$R D$], [Parity], [$cal(B)^(+)$], [Contrast], [Ly-$alpha$], [Ba-$alpha$], [Rotor],
  ),
  cells: (
    (kind: "raw-wrap", col: "record_id"),
    "species_tuple",
    (kind: "raw-wrap", col: "duration_model"),
    "RD_core",
    "unpaired_parity",
    (kind: "rat", col: "co_beat"),
    (kind: "rat", col: "beat_contrast"),
    (kind: "rat", col: "lyman_alpha_duad"),
    (kind: "rat", col: "balmer_alpha_duad"),
    "rotor_endo_exo",
  ),
)
  ],
  caption: [Exact D0 Protium $(1, 0, 1)$, Deuterium $(1, 1, 1)$, Tritium $(1, 2, 1)$ ($H_(mu) in brace.l 1, 2 brace.r$), and inter-species leg SADAR ledger with core-dressed #raw("seated_duad") Lyman-$alpha$ and Balmer-$alpha$ transitions (#raw("RC-049"), live from #raw("coord0_hdt_maser_cluster_sadar.csv")).],
) <tab:manual-coord0-hdt-cluster-sadar>

#aod-paragraph[Quarantined $B_(upright("ext")) = sans("Q")_(upright("ext"))$ maser comparison, three-tier wavelength readout provenance, and byte passivity.]
External hyperfine maser frequencies enter strictly downstream inside $sans("Q")_(upright("ext"))$
after all native D0 cluster and shell invariants freeze, and remain separated from physical
frequency prediction by #raw("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP"): Protium binds to
Hellwig et al. (1970) ($14204057517679 slash 10000 thin upright("Hz")$, #secref("manual:m3-temporal"))\;
Deuterium carries Wineland & Ramsey (1972) ($1636921762611 slash 5000 thin upright("Hz")$,
ratio $0.230487$) tagged #raw("H_REFERENCED_NOT_INDEPENDENT")\; and Tritium stays held behind
#raw("HOLD_PRIMARY_SOURCE_TRANSCRIPTION") (zero fabricated Hz literals). Across optical
wavelength comparisons, #raw("RC-049") (#raw("wavelength_readout_ledger")) records three
distinct readout tiers without conflation: (i) #raw("shell_table_ratio") at $B_(upright("shell"))$
(intra-isotope $H_(beta) slash H_(alpha) = 27 slash 20$ across H, D, and T\; bare Coord-0
chiral-beat $D slash H = 385 slash 366$), (ii) #raw("declared_coupled_rotor_demo") at
$B_(upright("sensor"))$ (coupled modular counters parameterized dynamically by the prepared
shell and core--shell beat rationals, reducing $27$ versus $20$ certified bips across
$|omega| = 288$ integer ticks and $385$ versus $366$ certified bips across $|omega| = 1260$
integer ticks, each bip spanning $gt.eq 3$ ticks with SHA-256 trace digest\; reducing
isotope-resolved recurrences directly from unparameterized incoming edge histories remains a
downstream simulation target), and (iii) #raw("qext_wavelength_nm") at
$B_(upright("ext")) = sans("Q")_(upright("ext"))$ (Protium NIST-ASD vacuum
$656.46 slash 486.27 = 21882 slash 16209$, dynamically evaluated against $|epsilon| lt.eq 0.0007 \%$
at $+ 0.000685 \%$, while cross-isotope D/T optical #raw("nm") shifts remain explicitly held behind
#raw("HOLD_UNFOLDED_CORE_SHELL_MASS_OCTAVE")). Replaying the sensor walk with inline boundary
tracing enabled versus disabled (#raw("passivity_audit")) produces byte-for-byte and SHA-256
identical committed-edge streams (#raw("byte_for_byte_identical = 1"), and $0$ bips on any unvisited sensor).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/coord0_hdt_qext_maser_comparison.csv",
  columns: (0.98fr, 1.38fr, 0.62fr, 1.18fr, 0.72fr, 1.28fr, 2.34fr),
  align: (left, left, center, right, right, left, left),
  size: 7.0pt,
  inset: (x: 1.9pt, y: 2.5pt),
  headers: (
    [Isotope], [Coord-0 seat], [Species], [$sans("Q")_(upright("ext"))$ [Hz]], [Ratio / H], [Source], [Provenance gate],
  ),
  cells: (
    "isotope",
    (kind: "raw-wrap", col: "coord0_seat_decl"),
    "species_tuple",
    "qext_freq_display_Hz",
    "ratio_to_H_6dp",
    (kind: "raw-wrap", col: "source_binding"),
    (kind: "raw-wrap", col: "provenance_gate"),
  ),
)
  ],
  caption: [Quarantined $B_(upright("ext")) = sans("Q")_(upright("ext"))$ H/D/T maser reference table separating Coord-0 seat syntax from species counts (#raw("RC-049"), live from #raw("coord0_hdt_qext_maser_comparison.csv")).],
) <tab:manual-coord0-hdt-qext-maser>


#aod-paragraph[Setup. Two orders at one inventory.]
Take one prepared, aligned frame from #mainappendix("main:app:cc-framed-spellings"). Fix outward orientation, left origin, delivery after the final site, full presence and common lineage through opening, bodies and ending. The earlier bank is present dwell throughout. The current bank begins with #raw("211311614") and ends with #raw("165"). Between these put the first spellings of the Tritrio $P$, Tetratrio $N$ and Dimon $D$. Each body carries its own ordered contact positions. A d|c reader counts the first two kinds as $(Z,N)$ and the last as the neutral complement. These names describe the preparation after the trace.

#aod-paragraph[Derivation. From sites to rails.]
Expand each digit into its ordered triple. Recover the octal word from the triples. For a second, independently declared encoding, read successive site pairs as $4 a+b$ with $0_D,+,-,0_H$ assigned $0,1,2,3$. Fill a final vacant low pair with zero. The earlier bank takes one zero per triple or per pair respectively. Retain that length and the frame even when the digits coincide.

#let triples = ("000","0−+","+0−","−+0","+−0","−0+","0+−")
#let bodies = (P:"123241323412324", N:"12324132341232413234", D:"124134")
#let rail = ("0","+","−","H")
#let hexpair(t) = {
  let z = t + if calc.odd(t.len()) {(0,)} else {()}
  range(0,z.len(),step:2).map(i=>upper(str(4*z.at(i)+z.at(i+1),base:16))).join()
}
#let encode(s) = {
  let sites = s.clusters().map(c=>triples.at(int(c))).join().clusters()
  let t = sites.map(c=>rail.position(x=>x==c))
  let oct = range(0,t.len(),step:3).map(i=>str(triples.position(x=>x==sites.slice(i,i+3).join()))).join()
  let hex = hexpair(t)
  let back = hex.clusters().map(c=>{
    let h = int(c,base:16)
    (calc.quo(h,4),calc.rem(h,4))
  }).flatten()
  assert(oct==s and back.slice(0,t.len())==t)
  assert(calc.even(t.len()) or back.last()==0)
  let mirror = t.map(a=>(0,2,1,3).at(a))
  let opposite = s.clusters().map(d=>triples.at(if d=="0" {0} else {7 - int(d)})).join().clusters()
  assert(mirror.map(a=>rail.at(a))==opposite)
  (oct:oct, hex:hex, n:t.len())
}
#assert(hexpair((1,0,2,3))=="4B")
#let trace(order, sense) = {
  let letters = order.clusters()
  let parts = letters.map(x=>bodies.at(x))
  let x = encode("211311614"+parts.join()+"165")
  let e = encode("0"*x.oct.len())
  let count(c) = letters.filter(v=>v==c).len()
  let z = count("P")
  let n = count("N")
  assert(count("D")==z and e.n==x.n)
  let m = letters.len()
  let inner = range(1,m).filter(i=>(parts.at(i - 1).len(),parts.at(i).len())==(15,20))
  let gates = (0,)+inner+(m,)
  let edges = 2*m+gates.len()
  let rank = edges - 2*(m+1)+1
  let path = (0,)
  for i in range(1,m+1) {
    path.push(i)
    if i in inner { path += (m+1+i,i) }
  }
  path += range(m+1,2*m+2).rev()+(0,)
  if sense < 0 {path = path.rev()}
  let steps = path.slice(0,-1).zip(path.slice(1))
  let wind = steps.map(e=>if e==(0,1) {1} else if e==(1,0) {-1} else {0}).sum()
  let rho = steps.len()
  let l = 6
  let q = calc.max(0,rho - l)
  let admitted = calc.min(rho,l)
  assert(admitted+q==rho and rank==1+inner.len() and path.first()==path.last() and wind==sense)
  (order:order, z:z, n:n, current:x, earlier:e, rungs:gates, path:path, rank:rank, q:q, w:wind, admitted:admitted)
}
#let runs = ("PD","PND","PNND","PPNDD","PPNNDD","NPD").map(s=>trace(s,if s.starts-with("N") {-1} else {1}))
#let iso = runs.at(1)
#let alt = runs.last()
#assert((iso.z,iso.n)==(alt.z,alt.n) and iso.current.oct!=alt.current.oct)
#assert(iso.rank!=alt.rank and iso.q!=alt.q and iso.w!=alt.w)
#assert(trace(alt.order,1).w==iso.w)
#let species(r) = [#super(str(r.z+r.n))#(if r.z==1 {"H"} else {"He"})]

#aod-paragraph[Specialization. A returned ladder.]
For $m$ bodies place two tracks of $m+1$ vertices along the seam. Join corresponding ends. In this finite preparation add an internal rung at each ordered contact of a 15-digit body followed by a 20-digit body. This incidence is declared with the frame. At fixed order, erasing a rung changes the preparation. Take the forward track out and the other back, crossing each inner rung and returning immediately once on the way out. For the last preparation reverse the whole traversal. Mark the first forward edge as positive. Its net count gives $W$. The connected graph has $beta_1=|E|-|V|+1$.

Take unit participation per step, $C_3=1$ and $L=6$. Counting the two end crossings and both traversals of each of the $h$ inner rungs gives $rho^D=2 m+2+2 h$ and $Q^D=max(0,rho^D-6)$. The table gives the exact extent per bank and both spelling lengths.

#align(center)[
  #set text(size: 9pt)
  #table(columns: 8, align: center, stroke: none, inset: (x:5pt,y:3pt),
    table.hline(), table.header([Reading],[Order],[Sites],[Octal],[Hex],[$beta_1$],[$Q^D$],[$W$]), table.hline(stroke:0.4pt),
    ..runs.map(r=>(species(r),raw(r.order),str(r.current.n),str(r.current.oct.len()),str(r.current.hex.len()),str(r.rank),str(r.q),str(r.w))).flatten(),table.hline())
]
These are the full current-bank words for the two #raw("1;1") readings. Decode with the extent above and retain the two sets of rungs separately.
#align(center)[
  #set text(size: 8.6pt)
  #table(columns: 3, align: (left,left,left), stroke: none, inset: (x:4pt,y:3pt),
    ..(iso,alt).map(r=>(raw(r.order), [octal], raw(r.current.oct),[],[hex],raw(r.current.hex))).flatten())
]

#block(breakable: false)[
  #include "../../lib/figures/manual/ao_contact_words.typ"
  #align(center)[#text(size: 9pt)[*Figure C.* One frame, two contact orders. A return certifies capture and a positive surplus opens four routes.]]
]

#aod-paragraph[Formation and release.]
Read $P D$ with an admitted incoming $N$ between the two bodies. One flip gives the contact. Retain the parental returns, the routed external contribution, its admitted lift and the later independent perimeter certificate to read capture as $P N D$. Repeat between $N$ and $D$ to reach $P N N D$. Adding a second $P$ with its neutral complement gives the helium preparations. The shared opening and ending occur once. These are conditional histories at a specified boundary.

For the first returned #raw("1;1") circuit assign one unit to each of two independent gate sums and one unit to a single witnessed cross-return with unit multiplier. The independent and coupled totals are
#let gates = (1,1)
#let total(c) = gates.sum()+c.sum()
#let coupled = total((1,))
#let independent = total((0,))
#independent and #coupled. Removing that pair gives #total((0,)) at unchanged winding. On nested heavy-metal shells repeat the seam and excess tests at each aperture. The $S_3$-octal sign mirror exchanges the $C_6$ chiral triads at fixed spatial order. It changes intrinsic handedness. Reversing the spatial walk exchanges orbital signs at fixed contact word.

Choose closure capacity five against the admitted burden of this circuit. Read the following four continuations independently. Assign a released unit to its first witnessed destination in each disjoint case. A retained internal change at fixed outer root can connect isomers. A lifted escaping packet proposes a daughter in emission or decay. A routed peer exchange rearranges the receiving shell. The missing partner in a $beta$ channel carries the open balance pending return.

#let chord(p,c,route) = {
  let x = calc.max(0,p - c)
  if x==0 { return none }
  let voices = range(4).map(i=>if i==route {x} else {0})
  assert(voices.sum()==x)
  (amount:x, voices:voices)
}
#let releases = range(4).map(i=>chord(iso.admitted,5,i))
#assert(chord(iso.admitted,iso.admitted,0)==none)
#metadata((task13:"contacts", runs:runs, independent:independent, coupled:coupled, releases:releases))
#align(center)[
  #set text(size: 9pt)
  #table(columns:6, align:center, stroke:none, inset:(x:5pt,y:3pt),
    table.hline(),table.header([Return or route],[$X_"shed"$],[$X_"endo"$],[$X_"exo"$],[$X_"redir"$],[$X_"open"$]),table.hline(stroke:0.4pt),
    ..releases.enumerate().map(((i,r))=>(("internal","daughter","peer","pending").at(i),str(r.amount),..r.voices.map(str))).flatten(),table.hline())
]
The four normalized voices give $bold(chi)_"shed"$ for positive surplus. At matching capacity the chord stays unbound. The actual split of a mixed release requires each routed amount. The measured comparison and the RC-050 rotor keep their own scopes.

#aod-paragraph[Falsification.]
Give both orders the same positive orientation. The rung and overhang differences persist while the winding difference disappears. Suppress the cross-return and the orbital test fails. Thus the frame, ordered incidence, traversal and return each supply information beyond the inventory. Isomer here means a distinct retained arrangement at fixed counts. A claim about a physical level, lifetime or capture rate would require an observation map and an independent comparison.

== Tetratrion-to-Tritrion $3":"4 arrow.r 3":"3$ decay, photon/neutrino channel partition, and n / H / D / T stability <manual:hydrogen:tetratrion-decay-hdt-stability>

#aod-paragraph[Setup, two-channel $E_2^(plus.minus)$ versus $E_2^0$ partition, and single-$sans("C")_6$ isotope stability (#raw("RC-050")).]
Whereas shell-seat transitions in #raw("RC-049") emit and absorb #raw("seated_duad") ($E_2^(plus.minus)$,
photon-channel) packets at fixed core species, core conversion $3":"4":"6 arrow.r 3":"3":"6$
instantiates the #raw("open_duon") ($E_2^0$, neutrino-channel) leg of Main's two-channel
shed-packet law (#mainequation("main:eq:duon-wavelet-packet"),
#mainequation("main:eq:packet-shedding-conservation"),
#mainequation("main:eq:packet-recipient-three-outcomes")). Evaluating live in #raw("RC-050")
(#raw("dec_tetratrion_decay_and_hdt_stability"), scoped to single-$sans("C")_6$ unscreened
systems with $1 lt.eq H_(mu) lt.eq max(1, N_(upright("baryon")) - 1)$):
- *Core transition accounting:* $3":"4":"6$ (#raw("E2_0_hexon"), $chi = 0$, $Pi = 68$,
  $R D = 137$, $P^D_(upright("sup")) = 42$) relaxes to ground $3":"3":"6$ (#raw("E2_pm_hexon"),
  $chi = + 1$, $Pi = 30$, $R D = 61$, $P^D_(upright("sup")) = 36$) plus co-created outer
  $1":"2":"6$ (#raw("E2_pm_hexon"), $chi = - 1$, $Pi = 4$, $R D = 9$, $P^D_(upright("sup")) = 18$),
  releasing support budget $Delta Pi = 68 - 30 - 4 = 34$, duration budget
  $Delta R D = 137 - 61 - 9 = 67$, and core $sans("C")_6$ pressure drop $42 - 36 = 6$ into an
  unseated #raw("open_duon") packet ($E_2^0$, $overline(nu)_e$ channel).
- *Exact $50$-microslot $Q_4 times mu$ rotor parity with Tau Stage 2:* Running the live
  $50$-microslot $Q_4 times mu$ impedance rotor on $(R D_(33), R D_(34)) = (61, 137)$
  ($Delta R D = 76$) yields exact $(19 slash 50, 31 slash 50)$ with zero remainder: $19 slash 50$
  visible seated ($E_2^(plus.minus)$) share versus $31 slash 50$ unseated #raw("open_duon")
  ($E_2^0$) missing burden—matching Tau Stage 2 (#raw("RC-027"), #secref("manual:rest:boundary-sadar-debris"))
  because both transitions cross the same $3":"3 arrow.l.r 3":"4$ passive boundary step.
- *Four-system stability and channel ledger:* (i) *Free neutron* $(0, 1, 0) arrow.r (1, 0, 1)$
  ($R D = 137$, $Delta Pi = 38$) sheds #raw("open_duon") $E_2^0$ to form Protium, with no closed
  neutral photon shell before decay\; (ii) *Protium* $(1, 0, 1)$ ($R D = 61$) is the ground
  baryon core (#raw("open_duon") decay absent, #raw("seated_duad") photon shells active at
  Lyman-$alpha = 183 slash 280$)\; (iii) *Deuterium* $(1, 1, 1)$ has fused core duration
  $R D_(upright("core")) = 99 < 137$, stabilizing its $3":"4$ constituent inside $sans("C")_6$
  (#raw("open_duon") beta-decay suppressed, photon shells active at Lyman-$alpha = 11 slash 16$)\;
  and (iv) *Tritium* $(1, 2, 1) arrow.r (2, 1, 2)$ carries $R D_(upright("core")) = 167 > 137$
  ($Pi : 166 arrow.r 128$, $Delta Pi = 38$), leaving *both* channels active (#raw("seated_duad")
  photon shells at Lyman-$alpha = 501 slash 704$ while neutral, plus core $3":"4 arrow.r 3":"3$
  $beta^(-)$ decay shedding #raw("open_duon") $E_2^0$ to Helium-3). At $B_(upright("ext")) = sans("Q")_(upright("ext"))$,
  the quarantined NIST CODATA rest-energy deficit is $Q_(beta) = E_n - E_p - E_e = 78233355931 slash 10^(11) thin upright("MeV")$
  ($0.782334 thin upright("MeV")$).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/tetratrion_decay_and_hdt_shells.csv",
  columns: (0.95fr, 1.55fr, 0.92fr, 0.92fr, 0.62fr, 0.68fr, 0.64fr, 1.52fr),
  align: (left, left, left, left, center, center, right, left),
  size: 7.0pt,
  inset: (x: 1.9pt, y: 2.5pt),
  headers: (
    [Record], [Species / transition], [$Pi$ / $Delta Pi$], [$R D$ / budget], [$E_2^(plus.minus)$], [$E_2^0$], [Ly-$alpha$], [Regime / $sans("Q")_(upright("ext"))$ gate],
  ),
  cells: (
    (kind: "raw-wrap", col: "record_id"),
    (kind: "raw-wrap", col: "species_or_transition"),
    (kind: "raw-wrap", col: "Pi_or_delta"),
    (kind: "raw-wrap", col: "RD_or_budget"),
    (kind: "raw-wrap", col: "seated_duad_channel"),
    (kind: "raw-wrap", col: "open_duon_channel"),
    "lyman_alpha_duad",
    (kind: "raw-wrap", col: "regime_or_gate"),
  ),
)
  ],
  caption: [Tetratrion-to-Tritrion $3":"4 arrow.r 3":"3$ decay, $19 slash 50$ seated versus $31 slash 50$ #raw("open_duon") ($E_2^0$) rotor partition, and $n$ / Protium / Deuterium / Tritium channel stability ledger (#raw("RC-050"), live from #raw("tetratrion_decay_and_hdt_shells.csv")).],
) <tab:manual-tetratrion-decay-hdt-shells>

#figure(
  kind: image, [
#include "../../lib/figures/manual/hdt_decay_and_shell_atlas.typ"
  ],
  caption: [Live CSV-driven H/D/T #raw("seated_duad") ($E_2^(plus.minus)$, photon) shell-transition ladder (#raw("RC-049")) and $3":"4 arrow.r 3":"3$ #raw("open_duon") ($E_2^0$, neutrino) decay & stability atlas (#raw("RC-050")).],
) <fig:manual-hdt-decay-and-shell-atlas>


== Multi-$1":"2$ heavy-metal Fractal Field Ring Gate, Awareness shells, and quarantined external observations (Xe, Yb, Pb, Po) <manual:hydrogen:heavy-metals-frg-awareness>

#aod-noteblock("Support-class and Volume II boundary")[Vector #raw("RC-052") (#raw("dec_heavy_metals_frg_and_awareness_shells")) evaluates a declared D0 multi-shell Fractal Field Ring Gate and Awareness fixture (#raw("DECLARED_MULTI_SHELL_FRG_AWARENESS_MODEL")) alongside permanently quarantined $B_(upright("ext")) = sans("Q")_(upright("ext"))$ isotope-shift and decay measurements (#raw("QUARANTINED_QEXT_OBSERVATIONS_RECORDED_RESIDUAL_UNCOMPUTED")). Until individual nuclear-chain return histories and the output projection $lambda_(cal(Y))$ (#mainequation("main:eq:frg-value-map")) are bound in Volume II (*Matter I*, #raw("HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS")), external measurements are recorded with #raw("signed_residual = UNCOMPUTED").]

#aod-paragraph[Setup, rational $T^(times)_(upright("val")) in bb(Q)_(> 0)$, occupancy-assigned single-edge sensitivity, occupancy-model REOS, and $""^(210) upright("Po")$ stoichiometric balance (#raw("RC-052")).]
Across eight neutral multi-$1":"2$ preparations on the Coord-0 stack
$Gamma_m = sum_(k = 3)^m 2 k = m(m + 1) - 6$ (#mainsection("main:subsec:coord-zero-support-enclosure-grouping"),
$Gamma_3 dots.h Gamma_9 = 6, 14, 24, 36, 50, 66, 84$), #raw("RC-052") verifies unique isotope IDs and exact $(Z, A)$ inventory agreement before any catalog or $sans("Q")_(upright("ext"))$ join, then assigns $Z$ direct
#raw("RG1") gate-to-bin weights ($+ 27$ each) and $Z - 1$ #raw("RG4") cross-return weights ($Gamma_(m - 1)$
inner shield weights of $- 27$ plus $s - 1$ outer peer weights of $- 27 dot.op 2 m slash (2 m + 9)$)
from declared shell occupancies, summing edge by edge to $T^(times)_(upright("val")) = T^0_(upright("val")) + C^(times)_(upright("val")) in bb(Q)_(> 0)$
with zero #raw("RG8") residual (#mainequation("main:eq:frg-independent-gate-sum"),
#mainequation("main:eq:frg-cross-return-contribution"),
#mainequation("main:eq:frg-recurrent-ring-value"),
#mainequation("main:eq:frg-identity")):
- *Rational $sans("C")_(16)$ control (#raw("Xe-132") $(54, 78, 54)$, $m = 8$, $s = 4 slash 16$):* $kappa_(upright("ring")) = 16 slash 25$ yields exact non-integer $T^(times)_(upright("val")) = 1404 slash 25$ ($sigma_(upright("FRG")) = 26 slash 675$), confirming rational $bb(Q)_(> 0)$ closure across all Coord-0 groups rather than $sans("C")_(18)$-only integer coincidence.
- *Ytterbium (#raw("Yb-174") $(70, 104, 70)$, #raw("Yb-171") $(70, 101, 70)$, #raw("Yb-176") $(70, 106, 70)$, $m = 9$, $s = 4 slash 18$):* Paired opposite-handed outer $1":"2$ Duads ($2$ pairs) cancel propagating chiral current ($0$) while retaining standing pressure $108$ (#mainequation("main:eq:wavelet-cancellation-retention"))\; $T^0_(upright("val")) = 1890$ screens to $T^(times)_(upright("val")) = 54$ ($sigma_(upright("FRG")) = 1 slash 35$). Unpaired #raw("Yb-171") $(0, 1, 0)$ carries bare-scaled $3":"4$ beat contrast $(137 slash 128 - 137 slash 146) slash 35 = 1233 slash 327040$, whereas both even--even #raw("Yb-174") and #raw("Yb-176") have zero unpaired-$3":"4$ contrast ($0 slash 1$) while differing in conditional single-hinge Coord-0 core duration ($R D_(upright("core")) = 9173$ versus $9309$, $9309 slash 9318 - 9173 slash 9182 = 102 slash 7129823$). In $sans("Q")_(upright("ext"))$, inverted $""^(171) upright("Yb")$ $6 s 6 p thin ""^1 P_1$ hyperfine components bind $F' = 3 slash 2$ to $+ 833.24(75) thin upright("MHz")$ and $F' = 1 slash 2$ to $+ 1152.86(60) thin upright("MHz")$, reproducing the $(2 F' + 1)$-weighted centroid $+ 939.78 thin upright("MHz")$ ($46989 slash 50$).
- *Lead (#raw("Pb-208") $(82, 126, 82)$, #raw("Pb-207") $(82, 125, 82)$, #raw("Pb-206") $(82, 124, 82)$, $m = 9$, $s = 16 slash 18$):* Eight paired outer $1":"2$ Duads screen $T^0_(upright("val")) = 2214$ to $T^(times)_(upright("val")) = 162$ ($sigma_(upright("FRG")) = 3 slash 41$), separating spin-paired #raw("Pb-208") and #raw("Pb-206") ($0 slash 1$) from unpaired #raw("Pb-207") ($3699 slash 383104$).
- *Occupancy-assigned single-edge sensitivity, occupancy-model REOS, open-ring overload control, and $""^(210) upright("Po")$ stoichiometric balance:* Removing one occupancy-assigned outer peer weight $e^(*)$ (#raw("e_outer_peer_0"), #raw("occupancy_assigned_algebraic_sensitivity"), #mainequation("main:eq:operative-self")) shifts $S_1 arrow.r S_2$ and recovers it identically on restoration (#raw("single_edge_Op = 1")), whereas path-resolved gate-pair/bin/cut continuation operativity remains gated behind #raw("HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS"). Under Main's single-control REOS criterion (#mainequation("main:eq:awareness-reos-response")), #raw("single_control_reos_audits") evaluates the declared occupancy model directly at fixed species $(n_(33), n_(34), n_(12))$ across $L_(upright("out")) : L_1 arrow.r L_1 + 2$ ($s slash L_1$ versus $s slash (L_1 + 2)$, rather than reducing REOS from two separate committed-history traces, which requires those traces in *Matter I*), giving $lambda_a = + 1 slash 72$ on #raw("Xe-132") ($16 arrow.r 18$), $+ 1 slash 90$ on #raw("Yb-174") ($18 arrow.r 20$), $+ 2 slash 45$ on #raw("Pb-208") ($18 arrow.r 20$), and $+ 1 slash 20$ (with shedding REOS $+ 171$) on #raw("Po-210") ($18 arrow.r 20$)\; cross-species comparisons (#raw("Xe-132") $arrow.r$ #raw("Yb-174") $+ 1 slash 72$, #raw("Yb-174") $arrow.r$ #raw("Pb-208") $arrow.r$ #raw("Po-210") $- 1 slash 18$ and shedding slope $- 171$) change nuclear/atomic inventory simultaneously and are recorded separately as #raw("cross_species_finite_differences") alongside intra-preparation radial slope $(1 - s slash L) slash 2$. Positive surplus $X_(upright("shedding")) > 0$ triggers #raw("CEILING_SATURATED_EXPOSE_TOP_SHEDDING") ($op("Expose")^(arrow.b)_(upright("top")) = 1$, rung $7$) *only* when #raw("open_valence_gates == 0") (#raw("Po-210"), $s = 18 slash 18$, $X_(upright("shedding")) = 342$), whereas open-ring overload $(82, 149, 82)$ ($2$ open seats) classifies as #raw("CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE") with #raw("expose_top = 0"). For $""^(210) upright("Po")$, $(84, 126, 84) = (82, 124, 82) + (2, 2, 0) + (0, 0, 2)$ establishes declared inventory stoichiometry (#raw("all_three_channel_inventories_balanced = 1"), #raw("dynamical_decay_trace_witnessed = 0")): external ENSDF data cover the $alpha$ daughter $""^(206) upright("Pb")$ and parent half-life, while $(0, 0, 2)$ belongs to native atom-boundary accounting, $(Z, A)$-mismatched labels fail closed, and runs omitting a required native preparation emit #raw("UNCOMPUTED_MISSING_PREPARATION") without fallback strings. Isotope-specific #raw("passivity_audit") replays each preparation's declared carriers ($1008$ committed edges across all eight rows).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/heavy_metals_frg_awareness_shells.csv",
  columns: (0.76fr, 0.92fr, 0.56fr, 0.58fr, 0.96fr, 0.58fr, 0.58fr, 0.96fr, 0.50fr, 0.48fr, 0.66fr, 0.54fr),
  align: (left, center, center, center, center, right, right, right, right, right, center, right),
  size: 7.0pt,
  inset: (x: 1.5pt, y: 2.3pt),
  headers: (
    [Isotope], [Species], [Outer], [Parity], [$T^0 arrow.r T^(times)$], [$sigma_(upright("FRG"))$], [$S_1 arrow.r S_2$], [$3":"4$ hyp.], [$Delta_(upright("cl"))$], [$X_(upright("sh"))$], [Expose], [Slope],
  ),
  cells: (
    (kind: "raw-wrap", col: "record_id"),
    "species_tuple",
    "outer_ring_seat",
    "unpaired_parity",
    (kind: "raw-wrap", col: "T_val_0_to_x"),
    (kind: "rat", col: "frg_screening"),
    (kind: "rat", col: "valence_S1_S2"),
    (kind: "rat", col: "hyperfine_34_contrast"),
    "delta_close_FRG",
    "X_shedding",
    (kind: "raw-wrap", col: "expose_top"),
    (kind: "rat", col: "radial_occ_slope"),
  ),
)
  ],
  caption: [Declared multi-$1":"2$ Fractal Field Ring Gate ($sans("C")_6 dots.h sans("C")_(18)$) screening, rational $T^(times)_(upright("val")) in bb(Q)_(> 0)$, occupancy-assigned single-edge $op("Op")_e = 1$, radial occupancy slope, and ceiling-gated top-down exposure ledger across #raw("Xe-132"), #raw("Yb-174/171/176"), #raw("Pb-208/207/206"), and #raw("Po-210") (#raw("RC-052"), live from #raw("heavy_metals_frg_awareness_shells.csv")).],
) <tab:manual-heavy-metals-frg-awareness>

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/heavy_metals_qext_observations.csv",
  columns: (1.08fr, 1.48fr, 1.04fr, 0.56fr, 1.38fr, 1.56fr, 0.78fr),
  align: (left, left, right, center, left, left, center),
  size: 7.0pt,
  inset: (x: 1.5pt, y: 2.3pt),
  headers: (
    [Comparison], [Apparatus observable], [Measured], [Unit], [Native D0 candidate], [Observation-map status], [Residual],
  ),
  cells: (
    "isotope_comparison",
    "apparatus_observable",
    "measured_value",
    "unit",
    (kind: "raw-wrap", col: "native_d0_candidate"),
    (kind: "raw-wrap", col: "observation_map_status"),
    (kind: "raw-wrap", col: "signed_residual"),
  ),
)
  ],
  caption: [Permanently quarantined $B_(upright("ext")) = sans("Q")_(upright("ext"))$ heavy-isotope optical-shift and $""^(210) upright("Po")$ alpha-decay observation ledger (#raw("RC-052"), live from #raw("heavy_metals_qext_observations.csv")); residuals remain explicitly #raw("UNCOMPUTED") until output projection $lambda_(cal(Y))$ (#mainequation("main:eq:frg-value-map")) is bound.],
) <tab:manual-heavy-metals-qext-observations>

#figure(
  kind: image, [
#include "../../lib/figures/manual/heavy_metals_frg_awareness_atlas.typ"
  ],
  caption: [Live CSV-driven multi-$1":"2$ heavy-metal FRG screening, outer $sans("C")_(16) slash sans("C")_(18)$ gate density, occupancy-model REOS $lambda_a$, and $""^(210) upright("Po")$ stoichiometric $(82, 124, 82) + (2, 2, 0) + (0, 0, 2)$ boundary balance atlas (#raw("RC-052")).],
) <fig:manual-heavy-metals-frg-awareness>

#aod-provenance[#mainsection("main:subsec:cluster-sadar-scale-invariant")\;
#mainequation("main:eq:wavelet-cancellation-retention")\;
#mainequation("main:eq:cluster-sadar-balance")\;
#mainequation("main:eq:cluster-chiral-parity-split")\;
#mainequation("main:eq:cluster-core-shell-chiral-beat")\;
#mainequation("main:eq:scale-invariant-cadence-shell-law")\;
#mainequation("main:eq:duon-wavelet-packet")\;
#mainequation("main:eq:packet-shedding-conservation")\;
#mainequation("main:eq:packet-recipient-three-outcomes")\;
#mainsection("main:subsec:coord-zero-support-enclosure-grouping")\;
#mainequation("main:eq:frg-independent-gate-sum")\;
#mainequation("main:eq:frg-identity")\;
#mainequation("main:eq:frg-value-map")\;
#mainequation("main:eq:operative-self")\;
#mainequation("main:eq:awareness-active")\;
#mainequation("main:eq:awareness-iterated-carriage")\;
#mainequation("main:eq:awareness-reos-response").]

#aod-literature-note[Ytterbium $398.8 thin upright("nm")$ ($6 s^2 thin ""^1 S_0 arrow.r 6 s 6 p thin ""^1 P_1$) isotope shifts and inverted $""^(171) upright("Yb")$ ($F' = 3 slash 2$ at $+ 833.24(75) thin upright("MHz")$, $F' = 1 slash 2$ at $+ 1152.86(60) thin upright("MHz")$) hyperfine components: Banerjee, Rapol, Das, Krishna, & Natarajan, *Europhys. Lett.* 63, 340--346 (2003)\; Lead $283.3 thin upright("nm")$ ($6 p^2 thin ""^3 P_0 arrow.r 6 p 7 s thin ""^3 P_1$) isotope shifts and shared hyperfine scale: Moscatelli, Redi, Schoenberger, Stroke, & Wiggins, *J. Opt. Soc. Am.* 72, 918--922 (1982)\; $""^(210) upright("Po")$ $alpha$-decay daughter $""^(206) upright("Pb")$ and evaluated half-life $138.3763(25) thin upright("d")$: Kondev, *Nucl. Data Sheets* 201, 346 (2025) (ENSDF $A = 206$ $""^(210) upright("Po")$ $alpha$-decay dataset\; $A = 210$ mass-chain evaluation: Basunia, *Nucl. Data Sheets* 121, 561--694, 2014).]





