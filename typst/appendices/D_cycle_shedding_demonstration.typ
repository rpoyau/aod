// Native Typst port of appendices/D_cycle_shedding_demonstration.tex (verbatim scientific content).
#import "../preamble.typ": *

= Cycle-shedding burden and reclosure model <app:cycle-shedding-demonstration>



== Scope and setup <app:cycle-shedding-demo-scope>
#aod-anchor(<app:cycle-shedding-demo-setup>)

Declared discrete-tick specialization of #secref("subsec:temporal-sadar-burden")–#secref("subsec:sheddic-path")
and #secref("subsec:packet-shell-kick-reflection") on one retained field, with model parameters
$(eta_(upright("ret")), gamma_(upright("span")), lambda_(upright("reclose")))$. At native index $t$,
$L_t$ and $G_t$ denote lead and lag components, $S_t$ disturbance span, $P_t$ retained burden, $C_t$
local closure compatibility, $X_t$ sheddic packet surplus, $O_t$ outward remainder, and $R_t$ local
reclosure.


== Burden and reclosure recurrence <app:cycle-shedding-demo-statements>


#math.equation(block: true, numbering: none, $ S_t = bar.v L_t - G_t bar.v , wide tilde(P)_t = eta_(upright("ret")) P_(t - 1) + gamma_(upright("span")) S_t , $)


#math.equation(block: true, numbering: none, $ X_t = max (0,tilde(P)_t - C_t ), wide P_t = tilde(P)_t - X_t , $)


#math.equation(block: true, numbering: none, $ O_t = (1 - lambda_(upright("reclose")) )X_t , wide R_t = lambda_(upright("reclose")) X_t . $)

Non-reclosed outward remainder $O_t$ splits across exoshedding, redirected support routing, and open
loss strictly after route placement (#eqref("eq:shedding-route-partition")).


== Falsification <app:cycle-shedding-demo-falsification>

Any burden/reclosure sequence violating the stated recurrences or conserving $tilde(P)_t = P_t + X_t$
improperly fails admission under this declared model.


#aod-provenance[#secref("subsec:temporal-sadar-burden"),
#secref("subsec:shedding"),
#secref("subsec:sheddic-path"),
#secref("subsec:packet-shell-kick-reflection").]
