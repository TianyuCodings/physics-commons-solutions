# Contrast bound for a complete bcc gap after band 136

For the three-dimensional body-centred cubic (bcc) lattice, does there exist a uniform lower bound on index contrast strictly greater than the empty-lattice bound for a complete gap after band 136 of fractional width at least 0.003? The quantifier over layouts includes every measurable scalar dielectric that is bounded above and essentially bounded away from zero. The dielectric is periodic and lossless with relative permeability one.

**Published record.** With the relative permittivity normalized to \(1 \le \varepsilon \le c\), Itin's empty-lattice bound at this width is
\[
n_{\max}/n_{\min} \ \ge\ B_0 = \frac{2003}{1997}
\frac{\max_k \nu_{136}(k)}{\min_k \nu_{137}(k)},
\]
where \(\nu_j(k)\) is the \(j\)-th empty-lattice frequency in increasing order, with each reciprocal lattice vector counted twice. Table S7b reports \(c_B=1.112\) for bcc band 136 on the **permittivity-contrast** scale. It is a rounded value from the search described in §S7. The Lean benchmark uses the exact expression \(B_0\) from Eq. (S6). [arXiv:2611.32789, Supplement §S7, Eq. (S6) and Table S7b](https://arxiv.org/abs/2611.32789)

## Geometry and Maxwell spectrum

In units of the conventional cubic side length \(a\), use the direct primitive vectors \((-1,1,1)/2\), \((1,-1,1)/2\) and \((1,1,-1)/2\). In fractional direct coordinates the integration cell is \([0,1]^3\) (`unitCell`). The reciprocal map \(Bq=(q_1+q_2,q_0+q_2,q_0+q_1)\) uses indices starting at zero. The closed reciprocal cell \([-1/2,1/2]^3\) (`reciprocalCell`) represents every Bloch momentum modulo reciprocal lattice translations. Its duplicate face representatives give the same bands by Fourier reindexing. Frequencies are in units of \(2\pi c_0/a\), where \(c_0\) is the vacuum speed of light.

At fractional Bloch momentum \(k\), `FourierField` consists of finitely supported coefficient families \(h=(h_m)_{m\in\mathbb Z^3}\), with \(h_m\in\mathbb C^3\). `transverse` imposes \(B(k+m)\cdot h_m=0\) for every \(m\). The normalized Bloch curl envelope `blochCurl` is
\[
C_kh(x)=\sum_m \bigl(B(k+m)\times h_m\bigr)e^{2\pi i m\cdot x}.
\]
For nonzero \(h\), `rayleigh` is \(\int_{[0,1]^3} \varepsilon(x)^{-1}\lVert C_kh(x)\rVert_2^2\,dx\big/\sum_m \lVert h_m\rVert_2^2\). The denominator follows from Parseval and the physical cell Jacobian cancels. This is the magnetic-field Maxwell form for scalar permittivity. The integrand takes the squared norm of the **sum** of the vector amplitudes, retaining the coupling between the modes. [arXiv:2611.32789, Supplement §S7](https://arxiv.org/abs/2611.32789)

`minMax` takes the infimum over all complex \(j\)-dimensional transverse subspaces of the supremum of this quotient on their nonzero elements. Fourier sums are a core for the form. On transverse modes the empty-lattice form is diagonal with weights \(\lvert B(k+m)\rvert^2\), and the dielectric bounds make the form norms equivalent. Fourier truncations converge in this norm uniformly on each finite-dimensional trial subspace's unit sphere, so the infimum over the core gives the continuum min–max value. The positive-index band frequencies in `bandFrequency` are the square roots. At \(k=0\), the form has three constant zero modes. Using min–max index \(j+1\) there accounts for two zero-frequency branches in the band numbering and retains every positive mode.

## Gap and target

`PermittivityWithin` requires measurability and \(1\le\varepsilon\le c\) almost everywhere in the cell. Any layout in the question can be put in this form by dividing by its essential infimum and taking \(c\) to be the ratio of its essential extrema. The rescaling changes both frequencies by the same factor and the index contrast is \(\sqrt c\). `HasCompleteGap` requires an interval \((\omega_-,\omega_+)\) at positive frequencies, with band 136 at or below \(\omega_-\) and band 137 at or above \(\omega_+\) at every Bloch momentum. Its fractional width is \(2(\omega_+-\omega_-)/(\omega_++\omega_-)\).

`bcc136_sharper_contrast` asks for a single real \(B>B_0\) such that every admissible layout with this gap has \(\sqrt c\ge B\). `emptyLatticeBound` uses the same min–max spectrum at constant permittivity one, where the frequencies are exactly \(\nu_j(k)\). The theorem covers this lattice, band index and width in the three-dimensional branch of the problem.
