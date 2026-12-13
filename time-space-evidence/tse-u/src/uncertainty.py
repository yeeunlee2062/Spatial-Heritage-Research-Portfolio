"""Uncertainty of an element estimate, detection limits and their empirical calibration.

Where each component comes from:
  u_reg    register.icp(..., draws>0): block bootstrap of the stable-control correspondences
           (0.4 m blocks, 200 draws, one Gauss-Newton step each) gives a 6x6 pose covariance;
           register.u_reg_normal propagates it to the element centroid along the element normal,
           u_reg^2 = J S J^T with J = [(x - c) x n, n].
  u_noise  estimate_change: standard error of the median of the core values,
           1.2533 * 1.4826 * MAD / sqrt(m) over the m valid cores of the element.
  u_d      both in quadrature (functions below). The two are treated as independent and the
           cores of one element as independent; neither assumption is exact, which is why the
           decision threshold is calibrated on pilot null elements instead of taken from 1.96.
"""
import numpy as np


def combine(u_noise, u_reg):
    """Combined standard uncertainty; a missing registration component counts as zero."""
    u_reg = np.nan_to_num(np.asarray(u_reg, float), nan=0.0)
    return np.sqrt(np.asarray(u_noise, float) ** 2 + u_reg ** 2)


def lod95(u, z=1.96):
    """Two-sided 95 % limit of detection under a normal approximation."""
    return z * np.asarray(u, float)


def mdb(u, z=1.96, z_power=0.842):
    """Minimum detectable change at 80 % power for a two-sided 95 % test (normal approximation)."""
    return (z + z_power) * np.asarray(u, float)


def calibrate_null(estimates, u, q=0.95):
    """From estimates on elements that did not change: the fixed threshold tau with a (1 - q)
    false-positive rate, and the factor k such that |d| / u exceeds k on a (1 - q) share."""
    a = np.abs(np.asarray(estimates, float))
    z = a / np.asarray(u, float)
    return float(np.quantile(a, q)), float(np.quantile(z, q))
