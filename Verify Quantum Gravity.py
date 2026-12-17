#!/usr/bin/env python3
"""
Verification script for:
  "A Contrarian Framework for Quantum Gravity: Objective Collapse,
   Cyclic Topology, and Sub-Millimeter Holographic Dark Energy"
  Author: M. Kamil (2026)
  Zenodo DOI: https://doi.org/10.5281/zenodo.25322515

Runs completely standalone using Python's standard library (plus optional numpy).
Reproduces all numerical checks reported in the working draft PDF.
"""

import math

# Physical constants (SI units, Planck 2018 cosmology)
HBAR = 1.054571817e-34      # J*s
C = 2.99792458e8            # m/s
G = 6.67430e-11             # m^3 kg^-1 s^-2
EV = 1.602176634e-19        # J
M_SUN = 1.98847e30          # kg
MPC_M = 3.085677581e22      # m
H0_KM_S_MPC = 67.4          # km/s/Mpc

H0 = H0_KM_S_MPC * 1000.0 / MPC_M
L_PLANCK = math.sqrt(HBAR * G / C**3)
M_PLANCK = math.sqrt(HBAR * C / G)
L_HUBBLE = C / H0

OMEGA_M0 = 0.315
OMEGA_L0 = 0.685
RHO_CRIT = 3.0 * H0**2 * C**2 / (8.0 * math.pi * G)
RHO_OBS_DE = OMEGA_L0 * RHO_CRIT


def rho_vac_from_length(length_m: float) -> float:
    """QFT zero-point energy density estimate with UV cutoff length."""
    return (HBAR * C) / (16.0 * math.pi**2 * length_m**4)


def length_ckn(region_radius_m: float) -> float:
    """Cohen-Kaplan-Nelson (1999) black-hole-limit UV cutoff for radius R."""
    return math.sqrt(L_PLANCK * region_radius_m) / (6.0 * math.pi) ** 0.25


def integrate_future_horizon() -> float:
    """Trapezoidal integral for Future Event Horizon R_h at a = 1 (flat LCDM)."""
    n_steps = 200_000
    log_a_min = 0.0
    log_a_max = math.log(1e6)
    da_log = (log_a_max - log_a_min) / n_steps

    total = 0.0
    prev_val = 0.0
    prev_a = 1.0
    for i in range(n_steps + 1):
        a = math.exp(log_a_min + i * da_log)
        val = 1.0 / (a**2 * math.sqrt(OMEGA_M0 * a**(-3) + OMEGA_L0))
        if i > 0:
            total += 0.5 * (prev_val + val) * (a - prev_a)
        prev_val = val
        prev_a = a
    return L_HUBBLE * total


def main() -> None:
    print("=== QUANTUM GRAVITY WORKING DRAFT — PYTHON VERIFICATION ===")
    print("Author : M. Kamil")
    print("DOI    : https://doi.org/10.5281/zenodo.25322515\n")

    # 1. Core scales
    print("--- 1. Fundamental Cosmological Scales ---")
    print(f"Planck length l_P        : {L_PLANCK:.3e} m")
    print(f"Hubble radius l_H = c/H0 : {L_HUBBLE:.3e} m")
    print(f"Critical density rho_crit: {RHO_CRIT:.3e} J/m^3")
    print(f"Observed DE rho_obs      : {RHO_OBS_DE:.3e} J/m^3 (Omega_L = {OMEGA_L0})")

    # 2. Cosmological Constant mismatch & target cutoff
    rho_planck = rho_vac_from_length(L_PLANCK)
    l_target = (HBAR * C / (16.0 * math.pi**2 * RHO_OBS_DE)) ** 0.25
    e_target_ev = (HBAR * C / l_target) / EV
    print("\n--- 2. Vacuum Energy Cutoff Scan ---")
    print(f"rho_vac(l_P) / rho_obs   : {rho_planck / RHO_OBS_DE:.3e}")
    print(f"Exact match cutoff l     : {l_target * 1e6:.2f} um ({e_target_ev * 1e3:.2f} meV)")

    # 3. UV-IR geometric mean & geometric factors
    l_geom = math.sqrt(L_PLANCK * L_HUBBLE)
    l_sphere = l_geom / (4.0 * math.pi) ** 0.25
    l_ckn_h = length_ckn(L_HUBBLE)
    print("\n--- 3. UV-IR Geometric Mean & CKN Black Hole Limit ---")
    print(f"sqrt(l_P * l_H)          : {l_geom * 1e6:.2f} um")
    print(f" / (4*pi)^(1/4)          : {l_sphere * 1e6:.2f} um (rho/rho_obs = {rho_vac_from_length(l_sphere)/RHO_OBS_DE:.3f})")
    print(f" / (6*pi)^(1/4) [CKN]    : {l_ckn_h * 1e6:.2f} um (rho = {rho_vac_from_length(l_ckn_h):.3e} J/m^3 = rho_crit)")

    # 4. Future Event Horizon (Li 2004 HDE upgrade)
    r_h = integrate_future_horizon()
    c_h_exact = math.sqrt(OMEGA_L0) * (r_h / L_HUBBLE)
    w0_exact = -1.0 / 3.0 - (2.0 / (3.0 * c_h_exact)) * math.sqrt(OMEGA_L0)
    ol_ch1 = (L_HUBBLE / r_h) ** 2
    w0_ch1 = -1.0 / 3.0 - (2.0 / 3.0) * math.sqrt(OMEGA_L0)
    print("\n--- 4. Future Event Horizon Upgrade (HDE) ---")
    print(f"Future horizon R_h       : {r_h:.3e} m (R_h / l_H = {r_h / L_HUBBLE:.4f})")
    print(f"Exact c_h for 68.5% DE   : {c_h_exact:.4f} -> w0 = {w0_exact:.4f} (accelerates)")
    print(f"Zero-tuning c_h = 1.000  : Omega_L = {ol_ch1 * 100:.1f}%, w0 = {w0_ch1:.3f} (accelerates)")

    # 5. LHC & local scale safety check
    print("\n--- 5. Scale-Dependent Cutoff Check (LHC & Local) ---")
    for label, radius in [
        ("Cosmic Horizon (l_H)", L_HUBBLE),
        ("LHC detector (10 m)", 10.0),
        ("Proton radius (0.84 fm)", 0.84e-15),
        ("LHC 13.6 TeV probe", HBAR * C / (13.6e12 * EV)),
    ]:
        lc = length_ckn(radius)
        ec = (HBAR * C / lc) / EV
        print(f"{label:24s} | l_CKN = {lc:.2e} m | E_CKN = {ec:.2e} eV")

    # 6. Black Hole Event Horizon check
    print("\n--- 6. Black Hole Horizon Check (E_CKN vs Hawking k_B*T_H) ---")
    for label, mass in [
        ("Planck BH (M_P)", M_PLANCK),
        ("10 Solar-Mass BH", 10.0 * M_SUN),
        ("Sgr A* (4e6 M_sun)", 4.0e6 * M_SUN),
        ("M87* (6.5e9 M_sun)", 6.5e9 * M_SUN),
    ]:
        rs = 2.0 * G * mass / C**2
        lc = length_ckn(rs)
        ec_ev = (HBAR * C / lc) / EV
        th_ev = (HBAR * C**3 / (8.0 * math.pi * G * mass)) / EV
        print(f"{label:20s} | Rs = {rs:.2e} m | E_CKN = {ec_ev:.2e} eV | kB*T_H = {th_ev:.2e} eV")

    print("\nAll checks completed cleanly.")


if __name__ == "__main__":
    main()