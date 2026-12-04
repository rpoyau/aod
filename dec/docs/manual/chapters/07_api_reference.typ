#import "/typst/lib/aod_schema.typ": *

= Scale-Invariant Cluster SADAR API, Self-Hosted Tools, and Fixture Index <sec:api-reference>

#aod-paragraph("Setup.")
This chapter documents the pure-math `num`-only module `dec/stdlib/cluster_sadar.dec` (extracted directly by
self-hosted `dec/tools/dec_docgen.dec`), the canonical `dec/engine/*.dec` reference engine, the eight standalone
static libc-free ELF64 toolchain executables under `dec/tools/`, and all twelve migrated pure-`num` Manual
fixtures under `dec/examples/manual/01..12.dec`. The ten core and parsing modules (`q4`, `wavelet`, `support`,
`chamber`, `markov`, `text`, `net`, `cyclotomic`, `json`, `csv`) appear verbatim in #secref("sec:selfhost-num-api").

== Module `dec/stdlib/cluster_sadar.dec` <sec:num-api-cluster-sadar>

Source SHA-256: `27549b361eac17cb5dd3f280075c0896a18952c8ff2e1eeaea9d20f4f4294448` (10 consts, 5 enums, 21 structs, 51 decs).

#block(width: 100%)[
  #set text(size: 8.0pt)
  #set par(justify: false)
  #table(
    columns: (8%, 36%, 56%),
    align: (left, left, left),
    toprule,
    [*Kind*], [*Symbol*], [*Declaration*],
    midrule,
    [`const`], [`PI_12`], [`const PI_12: num = 4`],
    [`const`], [`RD_12`], [`const RD_12: num = 9`],
    [`const`], [`PI_32`], [`const PI_32: num = 10`],
    [`const`], [`RD_32`], [`const RD_32: num = 21`],
    [`const`], [`PI_33`], [`const PI_33: num = 30`],
    [`const`], [`RD_33`], [`const RD_33: num = 61`],
    [`const`], [`PI_34`], [`const PI_34: num = 68`],
    [`const`], [`RD_34`], [`const RD_34: num = 137`],
    [`const`], [`TAU_ROTOR_MICROSLOTS`], [`const TAU_ROTOR_MICROSLOTS: num = 50`],
    [`const`], [`TAU_ROTOR_CAP_4D`], [`const TAU_ROTOR_CAP_4D: num = 200`],
    [`enum`], [`HoldGate`], [`enum HoldGate`],
    [`enum`], [`PacketSeatMode`], [`enum PacketSeatMode`],
    [`enum`], [`PacketOutcome`], [`enum PacketOutcome`],
    [`enum`], [`ShellRegime`], [`enum ShellRegime`],
    [`enum`], [`HeavyMetalRegime`], [`enum HeavyMetalRegime`],
    [`struct`], [`TickInterval`], [`struct TickInterval`],
    [`struct`], [`WalkStep`], [`struct WalkStep`],
    [`struct`], [`WalkWindowAudit`], [`struct WalkWindowAudit`],
    [`struct`], [`BipVisit`], [`struct BipVisit`],
    [`struct`], [`BoundaryCrossingWindow`], [`struct BoundaryCrossingWindow`],
    [`struct`], [`OrientedCrossingWindow`], [`struct OrientedCrossingWindow`],
    [`struct`], [`WaveletPacketAudit`], [`struct WaveletPacketAudit`],
    [`struct`], [`RecipientKickAudit`], [`struct RecipientKickAudit`],
    [`struct`], [`WitnessedWalkKickAudit`], [`struct WitnessedWalkKickAudit`],
    [`struct`], [`MatchedWalkOperativityAudit`], [`struct MatchedWalkOperativityAudit`],
    [`struct`], [`ClusterSadarRecord`], [`struct ClusterSadarRecord`],
    [`struct`], [`InternalLegAudit`], [`struct InternalLegAudit`],
    [`struct`], [`TetratrionDecayAudit`], [`struct TetratrionDecayAudit`],
    [`struct`], [`EnclosureParityRow`], [`struct EnclosureParityRow`],
    [`struct`], [`CadenceShellAudit`], [`struct CadenceShellAudit`],
    [`struct`], [`HeavyMetalFrgRecord`], [`struct HeavyMetalFrgRecord`],
    [`struct`], [`SingleControlReosAudit`], [`struct SingleControlReosAudit`],
    [`struct`], [`Po210BoundaryDecayAudit`], [`struct Po210BoundaryDecayAudit`],
    [`dec`], [`cs_min`], [`dec cs_min(a: num, b: num) -> num`],
    [`dec`], [`cs_max`], [`dec cs_max(a: num, b: num) -> num`],
    [`dec`], [`cs_is_int`], [`dec cs_is_int(x: num) -> num`],
    [`dec`], [`q4_edge_dist`], [`dec q4_edge_dist(u: num, v: num) -> num`],
    [`dec`], [`eval_crossing_window_oriented`], [`dec eval_crossing_window_oriented(inward_count: num, outward_count: num, normal_sign: num, chi_mu: num, hinge_flips: num, certified_bip_count: num, active_trits: num) -> OrientedCrossingWindow`],
    [`dec`], [`eval_crossing_window`], [`dec eval_crossing_window(inward_count: num, outward_count: num, certified_bip_count: num, active_trits: num) -> BoundaryCrossingWindow`],
    [`dec`], [`is_valid_packet_lane`], [`dec is_valid_packet_lane(x: num) -> num`],
    [`dec`], [`validate_packet_lanes_loop`], [`dec validate_packet_lanes_loop(lanes: [num], pos: num, n: num) -> num`],
    [`dec`], [`validate_intervals_loop`], [`dec validate_intervals_loop(ivs: [TickInterval], idx: num, n: num) -> num`],
    [`dec`], [`count_lane_loop`], [`dec count_lane_loop(lanes: [num], target: num, pos: num, n: num, acc: num) -> num`],
    [`dec`], [`count_lane`], [`dec count_lane(lanes: [num], target: num) -> num`],
    [`dec`], [`burn_dwell_len_loop`], [`dec burn_dwell_len_loop(lanes: [num], keep_single_dwell: num, pos: num, n: num, prev_zero: num, acc: num) -> num`],
    [`dec`], [`raw_tick_sum_loop`], [`dec raw_tick_sum_loop(ivs: [TickInterval], idx: num, n: num, acc: num) -> num`],
    [`dec`], [`tick_in_any_loop`], [`dec tick_in_any_loop(ivs: [TickInterval], t: num, idx: num, n: num) -> num`],
    [`dec`], [`range_all_in_intervals_loop`], [`dec range_all_in_intervals_loop(ivs: [TickInterval], t: num, hi_excl: num) -> num`],
    [`dec`], [`min_iv_start_loop`], [`dec min_iv_start_loop(ivs: [TickInterval], idx: num, n: num, cur: num) -> num`],
    [`dec`], [`max_iv_end_loop`], [`dec max_iv_end_loop(ivs: [TickInterval], idx: num, n: num, cur: num) -> num`],
    [`dec`], [`count_union_ticks_loop`], [`dec count_union_ticks_loop(ivs: [TickInterval], t: num, hi: num, acc: num) -> num`],
    [`struct`], [`WalkScanAcc`], [`struct WalkScanAcc`],
    [`dec`], [`walk_window_step_fold`], [`dec walk_window_step_fold(acc: WalkScanAcc, st: WalkStep) -> WalkScanAcc`],
    [`dec`], [`walk_window_in_win`], [`dec walk_window_in_win(acc: WalkScanAcc, st: WalkStep, is_hinge: num, is_polar: num, next_hf: num) -> WalkScanAcc`],
    [`dec`], [`eval_walk_window`], [`dec eval_walk_window(steps: [WalkStep], intervals: [TickInterval], normal_sign: num, prior_origin_established: num) -> WalkWindowAudit`],
    [`dec`], [`eval_all_scale_packet`], [`dec eval_all_scale_packet(rank: num, seat_mode: PacketSeatMode, lanes: [num], keep_single_dwell: num, intervals: [TickInterval], c3: num, c_close: num, p_pair_standing: num, chi_a: num, chi_b: num, scale_factor: num) -> WaveletPacketAudit`],
    [`dec`], [`eval_reflect_kick`], [`dec eval_reflect_kick(shell_m: num, target_n: num, packet_in: num, seat_open: num, q_sadar: num, chi_before: num) -> RecipientKickAudit`],
    [`dec`], [`eval_up_kick`], [`dec eval_up_kick(shell_m: num, target_n: num, packet_in: num, seat_open: num, q_sadar: num, chi_before: num) -> RecipientKickAudit`],
    [`dec`], [`eval_down_kick`], [`dec eval_down_kick(shell_m: num, target_n: num, packet_in: num, seat_open: num, q_sadar: num, chi_before: num) -> RecipientKickAudit`],
    [`dec`], [`eval_chiral_flip_kick`], [`dec eval_chiral_flip_kick(packet_in: num, q_sadar: num, chi_before: num, core_rd: num, carrier_rd: num) -> RecipientKickAudit`],
    [`dec`], [`eval_open_duon_pass`], [`dec eval_open_duon_pass(shell_m: num, packet_in: num, chi_before: num) -> RecipientKickAudit`],
    [`dec`], [`eval_witnessed_walk_kick`], [`dec eval_witnessed_walk_kick(pre_bips: num, seat_coupled: num, post_bips: num, shell_m: num, target_n: num, packet_in: num, q_sadar: num, chi_before: num) -> WitnessedWalkKickAudit`],
    [`struct`], [`BipVisitAcc`], [`struct BipVisitAcc`],
    [`dec`], [`bip_visit_step_fold`], [`dec bip_visit_step_fold(acc: BipVisitAcc, v: BipVisit) -> BipVisitAcc`],
    [`dec`], [`eval_walk_bip_visits`], [`dec eval_walk_bip_visits(visits: [BipVisit], contact_cut: num, horizon_cut: num, shell_m: num, target_n: num, l_legs: num, seat_coupled: num, packet_in: num, q_sadar: num, chi_before: num) -> WitnessedWalkKickAudit`],
    [`dec`], [`kick_audit_eq`], [`dec kick_audit_eq(a: RecipientKickAudit, b: RecipientKickAudit) -> num`],
    [`dec`], [`witnessed_walk_eq`], [`dec witnessed_walk_eq(a: WitnessedWalkKickAudit, b: WitnessedWalkKickAudit) -> num`],
    [`dec`], [`eval_matched_walk_pair`], [`dec eval_matched_walk_pair(intact: WitnessedWalkKickAudit, removed: WitnessedWalkKickAudit) -> MatchedWalkOperativityAudit`],
    [`dec`], [`eval_matched_walk_operativity`], [`dec eval_matched_walk_operativity(intact: WitnessedWalkKickAudit, removed: WitnessedWalkKickAudit) -> num`],
    [`struct`], [`SensorRotorState`], [`struct SensorRotorState`],
    [`dec`], [`sensor_rotor_step`], [`dec sensor_rotor_step(st: SensorRotorState) -> SensorRotorState`],
    [`dec`], [`eval_sensor_recurrence_ratio`], [`dec eval_sensor_recurrence_ratio(step_a: num, mod_a: num, step_b: num, mod_b: num, ticks: num) -> num`],
    [`dec`], [`cs_gcd`], [`dec cs_gcd(a: num, b: num) -> num`],
    [`dec`], [`cs_lcm`], [`dec cs_lcm(a: num, b: num) -> num`],
    [`dec`], [`eval_coupled_rotor_demo`], [`dec eval_coupled_rotor_demo(num_a: num, den_a: num, num_b: num, den_b: num) -> num`],
    [`dec`], [`eval_coord0_cluster`], [`dec eval_coord0_cluster(a: num, b: num, c: num, enclosure_l: num, hinges: num) -> ClusterSadarRecord`],
    [`dec`], [`eval_internal_leg`], [`dec eval_internal_leg(rd_lo: num, rd_hi: num) -> InternalLegAudit`],
    [`dec`], [`eval_tetratrion_decay_and_hdt`], [`dec eval_tetratrion_decay_and_hdt(enclosure_l: num, qext_n: num, qext_p: num, qext_e: num) -> TetratrionDecayAudit`],
    [`dec`], [`eval_enclosure_parity_row`], [`dec eval_enclosure_parity_row(l_val: num, c3: num, carrier_rd: num) -> EnclosureParityRow`],
    [`dec`], [`eval_cadence_shell_law`], [`dec eval_cadence_shell_law(rank: num, p_num: num, q_den: num) -> CadenceShellAudit`],
    [`dec`], [`coord0_gamma_m`], [`dec coord0_gamma_m(m: num) -> num`],
    [`dec`], [`locate_coord0_group_loop`], [`dec locate_coord0_group_loop(z_num: num, m: num) -> num`],
    [`dec`], [`sum_const_edges_loop`], [`dec sum_const_edges_loop(rem: num, w: num, acc: num) -> num`],
    [`dec`], [`eval_heavy_metal_frg_awareness`], [`dec eval_heavy_metal_frg_awareness(n_33: num, n_34: num, n_12: num) -> HeavyMetalFrgRecord`],
    [`dec`], [`eval_single_control_reos`], [`dec eval_single_control_reos(n_33: num, n_34: num, n_12: num, l_2: num) -> SingleControlReosAudit`],
    [`dec`], [`eval_matched_reos_response`], [`dec eval_matched_reos_response(rho_1: num, ctrl_1: num, rho_2: num, ctrl_2: num) -> num`],
    [`dec`], [`eval_po210_boundary_decay_balance`], [`dec eval_po210_boundary_decay_balance() -> Po210BoundaryDecayAudit`],
    bottomrule,
  )
]

== Self-Hosted Engine, Toolchain, & Executable Manual Fixture Index <sec:api-tools-and-fixtures>

#figure(
  kind: table,
  caption: [Self-hosted `dec/engine/*.dec`, `dec/tools/*.dec` binaries, and `dec/examples/manual/01..12.dec` pure-`num` fixtures verified by `dec`.],
  block(width: 100%)[
    #set text(size: 8.4pt)
    #set par(justify: false)
    #table(
      columns: (35%, 65%),
      align: (left, left),
      toprule,
      [*Artifact*], [*Self-Hosted Role*],
      midrule,
      [`dec/engine/cli.dec` (`dec-engine`)], [Sole canonical A$Omega$D reference engine CLI (`--list-sectors`, `--verify-all`, `--sector`, `--verify-vectors`, `--check-zero-float`, `--report`) covering `18` sectors (`163` data/trace files) and `60/60` golden vectors.],
      [`dec/tools/dec_fmt.dec`], [Idempotent canonical formatter (`check` / `write`) for pure-`num` `.dec` source.],
      [`dec/tools/dec_audit.dec`], [6-hook lexical `strict_num` and `pure_math` static auditor and FIPS 180-4 SHA-256 attestor.],
      [`dec/tools/dec_docgen.dec`], [Deterministic Typst API table generator (`check` / `write`) over `dec/stdlib/*.dec`.],
      [`dec/tools/dec_manual_data.dec`], [Live pure-`num` witness generator emitting `/dec/docs/manual/data/selfhost_num_witnesses.json` (chamber + $Q_4$ Markov + `RC-047..RC-052`).],
      [`dec/tools/dec_manual_verify.dec`], [End-to-end `dec` verifier (`6` S1--S4 witnesses + `12` Manual fixtures + `17 + 7 + 13` negative controls + `10` zero-raster Typst files).],
      [`dec/tools/dec_audit_pdf.dec`], [Deterministic double-build PDF SHA-256 matcher and zero-raster `/Subtype /Image` auditor.],
      [`dec/tools/dec_net_daemon.dec`], [Pure-`num` `aod-net` stream daemon over `/net/bus` stdio and live `AF_UNIX` sockets.],
      [`dec/tools/test_sys_primitives.dec`], [Live `aod::sys` syscall, SHA-256 NIST vector, and framed socket verification suite.],
      [`dec/examples/manual/01..12.dec`], [All `12` pure-`num` Manual fixtures (`01` ledger, `02` wavelets/DFT, `03` double-slit/saddle, `04` 4-cube/disk/moments, `05` conditional SI/`Q_ext`, `06` chamber, `07` SPARC/MAP-21, `08` awareness/Stokes/octants, `09` Higgs/SWELLS, `10` live 90-tick CSV trace, `11` 4-sensor chamber + edge passivity, `12` `RC-047..RC-052` cluster SADAR & heavy-metal FRG).],
      bottomrule,
    )
  ],
)<tab:api-module-index>

#aod-paragraph("Falsification.")
Any signature change in `dec/stdlib/cluster_sadar.dec` alters its FIPS 180-4 SHA-256 and requires regenerating
this table via `dec_docgen`; any broken fixture in `dec/examples/manual/01..12.dec` or any failure to trap in
`dec/examples/manual/negative_controls/nc01..nc07.dec` fails `dec_manual_verify`.
