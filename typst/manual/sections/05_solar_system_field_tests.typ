// Native Typst port of manual/sections/05_solar_system_field_tests.tex (verbatim scientific content).
#import "../preamble.typ": *

= Solar Observable-Map Fixtures <manual:solar-system-field-tests>



#aod-paragraph[Calculation card.]
The Sun/body/window declarations and carried O0 values below supply exact
rational residual arithmetic—verified by vector #raw("RC-040")
(#raw("dec_solar_o0_boundary_audit"), #raw("solar_o0_boundary_dec_audit.csv"))
under the explicit gate #raw("HOLD_MISSING_NATIVE_SOLAR_PRODUCER")—and do not
constitute a replayed native solar evaluator. The $42.98$ perihelion and $1.75$
bending references are theory benchmarks. The redshift record separately
identifies a reference prediction and a measured estimate with uncertainty.
This application must supply its native construction, observable map, source
certificates, and uncertainty before physical prediction; see
#secref("manual:calculation-spine").



#aod-noteblock("Scope")[This section carries solar-system observable-map comparison fixtures. Each record declares its solar-system scope, names the observable map, carries a comparison value, attaches an external reference target, and records residual, percent error, source citation, and audit.]


#aod-noteblock("Data-support class")[Solar records are O0 observable-map fixtures. Each row records map value, target, residual/error, and citation inside the declared observable-map support class.]



== Shared solar-system declaration <manual:solar:shared>

Declare a solar field scope

#math.equation(block: true, numbering: none, $ bold(upright(a))_(dot.circle) tack.r (F_(dot.circle) ,R_(dot.circle) , partial R_(dot.circle) , omega_(dot.circle) ), wide B_(dot.circle) = ( partial F_(dot.circle) , omega_(dot.circle) ). $)

For a body, signal, or transfer record $x$, declare a comparison boundary/window

#math.equation(block: true, numbering: none, $ B_x = ( partial F_x , omega_x ). $)

Each record carries a frozen O0 map-value comparison and its external reference target.


#figure(
  kind: image, [
#include "../../lib/diagrams/solar_system_spine.typ"
  ],
  caption: [Solar-system observable-map comparison spine. The records carry map values, targets, residuals, percent errors, and source citations.],
) <fig:manual-solar-system-spine>



#aod-boxed($ "Solar-system records carry O0 observable-map comparisons." $)



== SADAR observable bridge <manual:solar:observable-export-bridge>

Native solar-system evaluation requires a Sun-field cycle family evaluated by $SADARop_B$ and a declared observable comparison map with signature

#math.equation(block: true, numbering: none, $ cal(O)_(x, AO) = cal(G)_x [ R C D, rho^D , rho^D_(omega) ,p^D , phi.alt ,bold(upright(A))_F ,J^D_(partial R) ;B_x ] . $)

The three observable-map comparison fixtures record the following map signatures:

#math.equation(block: true, numbering: none, $ Delta pi.alt_(upright("Hg"), AO) = cal(G)_(upright("peri")) [ bold(upright(A))_(F_(dot.circle)) (B_(upright("Hg")) ), J^D_(partial R) ( omega_(upright("cy")) ;B_(upright("Hg")) ) ] , $)


#math.equation(block: true, numbering: none, $ delta_(dot.circle , AO) = cal(G)_(upright("bend")) [ bold(upright(A))_(F_(dot.circle)) (B_(upright("bend")) ), J^D_(partial R) ( omega_(upright("bend")) ;B_(upright("bend")) ) ] , $)


#math.equation(block: true, numbering: none, $ z_(dot.circle , AO) = cal(G)_(upright("red")) [ bold(upright(A))_(F_(dot.circle)) (B_(upright("red")) ), J^D_(partial R) ( omega_(upright("red")) ;B_(upright("red")) ) ] . $)

The rows below carry O0 comparison values and residual arithmetic. Map definitions and evaluated native $SADARop_B$ input certificates are not supplied for these records.
The Mercury physical-prediction gate therefore remains unevaluated. Its
future native derivation must not take the general-relativistic benchmark
as a premise; a measured comparison also needs its estimator, source locator,
reduction assumptions and uncertainty.



== Observable-map comparison table <manual:solar:observable-map-table>



#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/solar_o0_display_live.csv",
  columns: (21fr, 14fr, 14fr, 14fr, 14fr, 23fr),
  align: (left, left, right, right, right, right),
  size: 8.0pt,
  inset: (x: 3.0pt, y: 3.0pt),
  headers: (
    [Record], [Unit], [A$Omega$ value], [Target], [Residual], [Abs. % error (exact / 7dp)],
  ),
  cells: (
    (kind: "plain", col: "record_label"),
    (kind: "plain", col: "unit"),
    (kind: "raw", col: "ao_display"),
    (kind: "raw", col: "target_display"),
    (kind: "raw", col: "residual_display"),
    (kind: "stack", top: "abs_pct_error_exact", bottom: "abs_pct_error_7dp"),
  ),
)
  ],
  caption: [Solar-system observable-map comparison records (carried O0 values; live from #raw("solar_o0_display_live.csv")).],
) <tab:manual-solar-observable-map-results>



#figure(
  kind: image, [
#include "../../lib/figures/manual/solar_calculated_vs_target.typ"
  ],
  caption: [Solar-system carried observable-map values versus declared targets. The vertical axis is logarithmic; each record is compared only within its own unit/scale.],
) <fig:manual-solar-calculated-target>



#figure(
  kind: image, [
#include "../../lib/figures/manual/solar_percent_error.typ"
  ],
  caption: [Solar-system field tests: absolute percent error.],
) <fig:manual-solar-percent-error>



== Mercury perihelion window <manual:solar:mercury>

Declare

#math.equation(block: true, numbering: none, $ bold(upright(a))_(upright("Hg")) tack.r (F_(upright("Hg")) ,R_(upright("orbit")) , partial R_(upright("peri")) , omega_(upright("cy")) ), wide B_(upright("Hg")) = ( partial F_(upright("Hg")) , omega_(upright("cy")) ). $)

The observable-map value is

#math.equation(block: true, numbering: none, $ Delta pi.alt_(upright("Hg"), AO) = 42.9799 upright("arcsec/century"). $)

The theoretical reference target is

#math.equation(block: true, numbering: none, $ Delta pi.alt_(upright("Hg"))^(upright("tar")) = 42.98 upright("arcsec/century"). $)


#math.equation(block: true, numbering: none, $ Delta_(pi.alt) = - 0.0001 upright("arcsec/century"), wide bar.v epsilon_(pi.alt) bar.v = 0.0002327 "%" . $)



#aod-literature-note[Mercury perihelion target: Will #aod-cite("will-mercury-2018").]



== Solar light-bending boundary <manual:solar:light-bending>

Declare

#math.equation(block: true, numbering: none, $ bold(upright(a))_(upright("bend")) tack.r (F_(upright("signal")) ,R_(upright("path")) , partial R_(dot.circle upright("limb")) , omega_(upright("bend")) ), wide B_(upright("bend")) = ( partial F_(upright("signal")) , omega_(upright("bend")) ). $)

The observable-map value is

#math.equation(block: true, numbering: none, $ delta_(dot.circle , AO) = 1.75001 upright("arcsec"). $)

The theoretical reference target is

#math.equation(block: true, numbering: none, $ delta_(dot.circle)^(upright("tar")) = 1.75 upright("arcsec"). $)


#math.equation(block: true, numbering: none, $ Delta_(delta) = 0.00001 upright("arcsec"), wide bar.v epsilon_(delta) bar.v = 0.0005714 "%" . $)



#aod-literature-note[Solar-limb light-bending target: NASA #aod-cite("nasa-1919-light-bending").]



== Solar redshift transfer boundary <manual:solar:redshift>

Declare

#math.equation(block: true, numbering: none, $ bold(upright(a))_(upright("red")) tack.r (F_(upright("line")) ,R_(upright("surface")) , partial R_(upright("transfer")) , omega_(upright("red")) ), wide B_(upright("red")) = ( partial F_(upright("line")) , omega_(upright("red")) ). $)

The observable-map value is

#math.equation(block: true, numbering: none, $ z_(dot.circle , AO) = 2.11996 times 10^(- 6) . $)

The target is

#math.equation(block: true, numbering: none, $ z_(dot.circle)^(upright("tar")) = 2.12 times 10^(- 6) . $)


#math.equation(block: true, numbering: none, $ Delta_z = - 4.0 times 10^(- 11) , wide bar.v epsilon_z bar.v = 0.001887 "%" . $)

A separate external reference prediction is

#math.equation(block: true, numbering: none, $ v_z^(upright("tar")) = 633.1 upright("m/s"), $)

with the measured comparison

#math.equation(block: true, numbering: none, $ v_z^(upright("meas")) = 638 plus.minus 6 upright("m/s"). $)



#aod-literature-note[Solar gravitational-redshift reference prediction $633.1 upright("m/s")$ and measured comparison $638 plus.minus 6 upright("m/s")$: Heidelberg/ZAH #aod-cite("zah-solar-redshift").]



== Audit hooks <manual:solar:audit-hooks>


- Scope audit: each record declares $bold(upright(a)) tack.r (F,R, partial R, omega )$ and $B = ( partial F, omega )$.
- Comparison-fixture audit: each record includes observable-map value, target, residual, percent error, and status.
- Input audit: target values are cited in the record where they are used; residuals are computed from the declared observable-map value and declared target.




#aod-provenance[#secref("subsec:disoma-declaration")\;
#mainequation("main:eq:b-scoped-flux")\;
#mainequation("main:eq:sadar-attention-vector")\;
#mainequation("main:eq:window-clipped-rho")\;
#appref("manual:external-comparison").]



== Five-boundary solar O0 scope separation and producer-gate ledger <manual:solar:dec-o0-boundary-audit>

#aod-paragraph[Setup and producer-gate verification (#raw("RC-040")).]
Declare the five-boundary solar observable-map stack separating the three distinct trajectory scopes from the unsupplied native producer gate and the quarantined external target comparison:

#math.equation(block: true, numbering: none, $ B_(upright("Sun")) arrow.r (B_(upright("Hg")) , B_(upright("bend")) , B_(upright("red")) ) arrow.r B_(upright("gate")) arrow.r B_(upright("O0")) arrow.r B_(upright("ext")). $)

Vector #raw("RC-040") (#raw("dec_solar_o0_boundary_audit"))—archived in #raw("manual/data/boundary_sadar/solar_o0_boundary_dec_audit.csv")—audits the exact rational observable-map residuals across $B_(upright("Hg"))$ (closed orbital return shell), $B_(upright("bend"))$ (open grazing ray chord), and $B_(upright("red"))$ (radial potential climb window) while certifying #raw("native_sadar_evaluated = 0") and locking every row behind #raw("HOLD_MISSING_NATIVE_SOLAR_PRODUCER") so O0 observable-map arithmetic is never misrepresented as a native solar derivation.


#figure(
  kind: image, [
#include "../../lib/figures/manual/solar_boundary_scopes_feynman.typ"
  ],
  caption: [Typed solar boundary scopes ($B_(upright("Hg")) , B_(upright("bend")) , B_(upright("red"))$), explicit #raw("HOLD_MISSING_NATIVE_SOLAR_PRODUCER") gate, and exact rational O0 comparison ledger (#raw("RC-040"), #raw("solar_o0_boundary_dec_audit.csv")).],
) <fig:manual-solar-boundary-scopes-feynman>


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/solar_o0_boundary_dec_audit.csv",
  columns: (15fr, 15fr, 16fr, 12fr, 14fr, 8fr, 20fr),
  align: (left, left, right, right, right, right, left),
  size: 7.5pt,
  inset: (x: 2.8pt, y: 3.0pt),
  headers: (
    [Record], [Typed scope], [Mapped exact], [Target exact], [Exact residual], [Abs. % (exact / 7dp)], [Producer gate],
  ),
  cells: (
    (kind: "raw-wrap", col: "record_id"),
    (kind: "raw-wrap", col: "boundary_scope"),
    (kind: "rat", col: "ao_exact"),
    (kind: "rat", col: "target_exact"),
    (kind: "rat", col: "residual_exact"),
    (kind: "stack", top: "abs_pct_error_exact", bottom: "abs_pct_error_7dp"),
    (kind: "raw-wrap", col: "native_producer_gate"),
  ),
)
  ],
  caption: [Retained exact rational solar O0 observable-map residual and missing-producer gate ledger (#raw("RC-040"), live from #raw("solar_o0_boundary_dec_audit.csv")).],
) <tab:manual-solar-dec-boundary-audit>


== Scale-invariant planetary rings and star-system concentric orbital shells <manual:solar:rings-and-star-orbits>

#aod-paragraph[Orbital test.]
Mark a meridian on each nested ring of aperture $L$. Keep the orientation and count crossings with their traversal signs. On the complete return compare the resulting $W$ with $B_1 J(k)=0$, $beta_1 gt.eq 1$ and $T_k^times-T_k^0 eq.not 0$ on the same ring. A partial arc leaves two endpoints. A cadence or radius fitted to the same arc leaves the orbital test open. Reversing the traverse exchanges the orbital sign at fixed intrinsic handedness.

#aod-noteblock("Support-class boundary (conditional D0 cadence-shell fixture vs. O0 solar records)")[The carried perihelion, light-bending, and redshift records above remain locked in support class O0 under #raw("HOLD_MISSING_NATIVE_SOLAR_PRODUCER") (#raw("RC-040")). The subsection below evaluates a distinct, conditional D0 algebraic fixture (#raw("RC-051")) on declared Ditrion $3":"2$ ($R D = 21$) enclosures $L = 6 dots.h 12$ and declared rational cadence pairs under #mainsection("main:subsec:packet-shell-kick-reflection") without altering or promoting any O0 gate or claiming independent ephemeris derivation.]

#aod-paragraph[Setup and conditional cadence-shell evaluation (#raw("RC-051")).]
Instantiating the conditional cadence-shell model of #mainequation("main:eq:scale-invariant-cadence-shell-law") and the enclosure-shedding ladder of #maintable("main:tab:main-enclosure-shedding-ladder"), evaluate an unclipped carrier ($R D gt.eq L$, instantiated by Ditrion $3":"2$ with $R D = 21$ across $L = 6 dots.h 12$) on uniform $L$-node closed enclosures $C_L$ with clipped cycle load $P_D (C_L) = 3 min(R D, L) = 3 L$ and even-duon closure capacity $C_(upright("close")) (C_L) = 6 floor.l L / 2 floor.r$:

#math.equation(block: true, numbering: none, $ X_(upright("shed")) (C_L) = max(0, P_D (C_L) - C_(upright("close")) (C_L)) = cases(0 & "if " L " is even (seated even shell),", 3 & "if " L " is odd (unpaired Yro gap-clearing kick).") $)

Conditionally on two nested concentric shells $(r_(upright("in")), r_(upright("out")))$ satisfying a declared rational cadence ratio $op("biz")^(T F)_(upright("in") bar.v upright("out")) = p / q$ under the inverse-square shell hypothesis of #mainequation("main:eq:scale-invariant-cadence-shell-law"), the radical-free cadence-shell relation evaluates

#math.equation(block: true, numbering: none, $ (r_(upright("out")) / r_(upright("in")))^3 = (op("biz")^(T F)_(upright("in") bar.v upright("out")))^2 = p^2 / q^2, $)

so zero floats and zero irrational radicals enter the native d|c audit. Vector #raw("RC-051") (#raw("dec_scale_invariant_rings_and_star_orbits"))—materialized live in #raw("manual/data/boundary_sadar/scale_invariant_rings_and_star_orbits.csv")—evaluates the Ditrion ($R D = 21$) enclosure sweep $C_6 dots.h C_(12)$ alongside declared Rank $r = 1$ Saturnian ring / Galilean moon cadence ratios and Rank $r = 2$ Kirkwood gap ($3 : 1$, $5 : 2$, $7 : 3$, $2 : 1$) and planetary cadence ratios (Jupiter--Saturn $5 : 2$, Neptune--Pluto $3 : 2$, Earth--Venus $13 : 8$).


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/scale_invariant_rings_and_star_orbits.csv",
  filter-col: "section",
  filter-values: ("enclosure_sweep",),
  columns: (10fr, 14fr, 28fr, 14fr, 8fr, 26fr),
  align: (left, left, left, right, right, left),
  size: 7.5pt,
  inset: (x: 2.8pt, y: 3.0pt),
  headers: (
    [Enclosure], [Length], [Closure load & capacity], [Shed excess], [Residual], [Scale-invariant regime],
  ),
  cells: (
    (kind: "raw", col: "record_id"),
    (kind: "raw", col: "cadence_or_L"),
    (kind: "raw-wrap", col: "metric_exact"),
    (kind: "raw", col: "value_or_X"),
    (kind: "raw", col: "residual"),
    (kind: "raw-wrap", col: "regime"),
  ),
)
  ],
  caption: [Scale-invariant uniform enclosure parity sweep $C_6 dots.h C_(12)$ showing exact even-shell seating ($X_(upright("shed")) = 0$) versus odd-cycle Yro gap-clearing kick ($X_(upright("shed")) = 3$), live from #raw("scale_invariant_rings_and_star_orbits.csv") (#raw("RC-051")).],
) <tab:manual-enclosure-seating-vs-yro>


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/scale_invariant_rings_and_star_orbits.csv",
  filter-col: "section",
  filter-values: ("cadence_shell",),
  columns: (6fr, 24fr, 15fr, 8fr, 11fr, 11fr, 5fr, 20fr),
  align: (right, left, left, right, right, right, right, left),
  size: 7.0pt,
  inset: (x: 2.4pt, y: 2.8pt),
  headers: (
    [Rank], [Record], [Domain], [Cadence], [$(r_(upright("out"))/r_(upright("in")))^3$], [6dp value], [Res.], [Shell / gap regime],
  ),
  cells: (
    (kind: "raw", col: "rank"),
    (kind: "raw-wrap", col: "record_id"),
    (kind: "raw-wrap", col: "domain"),
    (kind: "raw", col: "cadence_or_L"),
    (kind: "rat", col: "metric_exact"),
    (kind: "raw", col: "value_or_X"),
    (kind: "raw", col: "residual"),
    (kind: "raw-wrap", col: "regime"),
  ),
)
  ],
  caption: [Rank $r = 1$ planetary-ring / Galilean-moon shells and Rank $r = 2$ star-system Kirkwood gaps and concentric orbital shells evaluated with the exact radical-free cadence relation $(r_(upright("out"))/r_(upright("in")))^3 = (upright("biz")^(T F))^2$ (#raw("RC-051"), live from #raw("scale_invariant_rings_and_star_orbits.csv")).],
) <tab:manual-rings-and-star-orbits-shells>

#figure(
  kind: image, [
#include "../../lib/figures/manual/rings_and_star_orbits_shell_seating.typ"
  ],
  caption: [Live CSV-driven Rank $r = 1$ planetary-ring and Rank $r = 2$ star-system orbital shell atlas contrasting even enclosure seating ($X_(upright("shed")) = 0$) against odd `Yro` gap-clearing ($X_(upright("shed")) = 3$) and plotting exact radical-free $(r_(upright("out"))/r_(upright("in")))^3 = (upright("biz")^(T F))^2$ locks (#raw("RC-051")).],
) <fig:manual-rings-and-star-orbits-shells>

#aod-paragraph[Falsification and provenance.]
Any uniform odd enclosure $C_(2 k + 1)$ yielding $X_(upright("shed")) = 0$ without an external balancing boundary, or any Rank $r in {1, 2}$ cadence pair violating $(r_(upright("out"))/r_(upright("in")))^3 = (upright("biz")^(T F))^2$ with non-zero exact rational residual, fails #raw("RC-051") at this cut. External planetary semi-major axis catalogs (e.g., JPL ephemerides) enter only downstream through quarantined comparison $sans("Q")_(upright("ext"))$ and never overwrite the exact native cadence integers.

#aod-provenance[#mainsection("main:subsec:packet-shell-kick-reflection")\;
#mainequation("main:eq:scale-invariant-cadence-shell-law")\;
#maintable("main:tab:main-enclosure-shedding-ladder")\;
#secref("manual:solar:dec-o0-boundary-audit").]


