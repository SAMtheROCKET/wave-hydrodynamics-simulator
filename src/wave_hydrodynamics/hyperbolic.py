"""Evaluate numerically stable finite-depth hyperbolic transfer ratios."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import NDArray


def calculate_cosh_over_sinh_transfer(
    depth_argument_ndarray: NDArray[np.float64],
    full_depth_argument_float: float,
) -> NDArray[np.float64]:
    """Calculate cosh(a)/sinh(b) without overflowing for large depth.

    Brief:
        Scales numerator and denominator by exp(-b) for 0 <= a <= b.
    Args:
        depth_argument_ndarray: Values of k*(d+z) between zero and k*d.
        full_depth_argument_float: Positive full-depth value k*d.
    Returns:
        Stable array containing cosh(a)/sinh(b).
    Warnings:
        The stable form assumes the supplied vertical coordinates lie in water.
    """
    denominator_float = -np.expm1(-2.0 * full_depth_argument_float)
    first_term_ndarray = np.exp(
        depth_argument_ndarray - full_depth_argument_float
    )
    second_term_ndarray = np.exp(
        -depth_argument_ndarray - full_depth_argument_float
    )
    return cast(
        NDArray[np.float64],
        (first_term_ndarray + second_term_ndarray) / denominator_float,
    )


def calculate_sinh_over_sinh_transfer(
    depth_argument_ndarray: NDArray[np.float64],
    full_depth_argument_float: float,
) -> NDArray[np.float64]:
    """Calculate sinh(a)/sinh(b) without overflowing for large depth.

    Brief:
        Uses an exponentially scaled ratio that remains finite in deep water.
    Args:
        depth_argument_ndarray: Values of k*(d+z) between zero and k*d.
        full_depth_argument_float: Positive full-depth value k*d.
    Returns:
        Stable array containing sinh(a)/sinh(b).
    Warnings:
        The stable form assumes the supplied vertical coordinates lie in water.
    """
    denominator_float = -np.expm1(-2.0 * full_depth_argument_float)
    first_term_ndarray = np.exp(
        depth_argument_ndarray - full_depth_argument_float
    )
    second_term_ndarray = np.exp(
        -depth_argument_ndarray - full_depth_argument_float
    )
    return cast(
        NDArray[np.float64],
        (first_term_ndarray - second_term_ndarray) / denominator_float,
    )


def calculate_cosh_over_cosh_transfer(
    depth_argument_ndarray: NDArray[np.float64],
    full_depth_argument_float: float,
) -> NDArray[np.float64]:
    """Calculate cosh(a)/cosh(b) without overflowing for large depth.

    Brief:
        Scales both hyperbolic cosines by exp(-b) before division.
    Args:
        depth_argument_ndarray: Values of k*(d+z) between zero and k*d.
        full_depth_argument_float: Positive full-depth value k*d.
    Returns:
        Stable array containing cosh(a)/cosh(b).
    Warnings:
        The stable form assumes the supplied vertical coordinates lie in water.
    """
    denominator_float = 1.0 + np.exp(-2.0 * full_depth_argument_float)
    first_term_ndarray: NDArray[np.float64] = np.exp(
        depth_argument_ndarray - full_depth_argument_float
    )
    second_term_ndarray: NDArray[np.float64] = np.exp(
        -depth_argument_ndarray - full_depth_argument_float
    )
    return cast(
        NDArray[np.float64],
        (first_term_ndarray + second_term_ndarray) / denominator_float,
    )


def calculate_stokes_depth_transfer(
    depth_argument_ndarray: NDArray[np.float64],
    full_depth_argument_float: float,
) -> NDArray[np.float64]:
    """Calculate cosh(2a)/(2*sinh(b)^2) with stable exponential scaling.

    Brief:
        Prevents overflow in the finite-depth second-order drift profile.
    Args:
        depth_argument_ndarray: Values of k*(d+z) between zero and k*d.
        full_depth_argument_float: Positive full-depth value k*d.
    Returns:
        Stable second-order vertical transfer array.
    Warnings:
        This transfer belongs to a second-order mean-drift diagnostic.
    """
    denominator_float = -np.expm1(-2.0 * full_depth_argument_float)
    first_term_ndarray: NDArray[np.float64] = np.exp(
        2.0 * (depth_argument_ndarray - full_depth_argument_float)
    )
    second_term_ndarray: NDArray[np.float64] = np.exp(
        -2.0 * (depth_argument_ndarray + full_depth_argument_float)
    )
    return cast(
        NDArray[np.float64],
        (first_term_ndarray + second_term_ndarray) / denominator_float**2,
    )
