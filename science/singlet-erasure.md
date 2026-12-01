# Exact yield of an eight-qubit singlet

Encode a logical qutrit by one isometry into the eight-qubit SU(2) singlet. Erase three labelled sites, reveal the lost set, and require the accepted logical map to be $`p_E\mathrm{id}_3`$ as a completely positive map. Thus a successful run preserves the joint state with any external reference and the probability of success is independent of the logical input. The receiver has no alignment token. For independent erasures, the 56 flags are equally likely conditional on exactly three losses.

## Schur blocks and exact accepted yield

Let $`a_j`$ and $`b_j`$ be the multiplicities of spin $`j`$ on the erased and surviving sites. For a singlet, the two sides must have matching spins. Each matching representation pair contains one singlet whose reduced representation state is maximally mixed. The logical information in that sector is carried by the multiplicity indices. The effective synthesis matrix $`T_j`$ has $`b_j`$ rows and $`3a_j`$ columns.

| Spin | Lost multiplicity | Surviving multiplicity | Singlet dimension from the pair | Synthesis matrix |
| --- | ---: | ---: | ---: | ---: |
| 1/2 | 2 | 5 | 10 | 5 × 6 |
| 3/2 | 1 | 4 | 4 | 4 × 3 |

The five-survivor spin-5/2 sector has no matching erased representation. The full singlet dimension is 14.

After tracing out the erased sites, the two matched sectors are orthogonal and the representation factor in either sector may be discarded. Each sector produces a completely positive contribution to the accepted logical channel. A sum of such contributions can be a scaled identity channel only if each contribution has Choi support on the logical identity vector. The optimum therefore adds over the sectors. The [fixed-encoder Gram criterion](exact_recovery.md) gives the following optimum with $`I_3`$ on the logical factor.

```math
p_E^{\max}=\sum_j\max_{X_j\succeq0}\left\{\mathrm{Tr}X_j:
I_3\otimes X_j\preceq T_j^\dagger T_j\right\}.
```

For a Haar singlet encoder, the spin-1/2 block generically has rank five. View a nonzero vector in its kernel as three vectors in $`\mathbb C^2`$. They span $`\mathbb C^2`$ with probability one. To see the generic claim, first sample a Gaussian encoder. The kernel line is Haar in $`\mathbb C^6`$, and the simultaneous vanishing of every two-by-two minor of its slice matrix defines a proper polynomial zero set. Orthonormalizing the logical columns mixes the slices by an invertible matrix, so the dimension of their span is preserved. Feasibility requires $`I_3\otimes X_{1/2}`$ to annihilate the kernel, hence $`X_{1/2}=0`$.

In spin 3/2 the erased multiplicity is one. The variable is a scalar, and its optimum is $`s=\lambda_{\min}(T_{3/2}^\dagger T_{3/2})\gt0`$ almost surely. The contraction $`\sqrt{s}\,T_{3/2}^{+}`$ is an accepted Kraus operator on the surviving multiplicity space. Its product with $`T_{3/2}`$ is $`\sqrt{s}\,I_3`$ and the positive complementary effect completes the measurement. The operations use the Schur sector and its multiplicity and are independent of the collective rotation.

## Haar comparisons

Write $`W`$ for a Haar isometry from the logical qutrit into the 14-dimensional singlet, and $`P_4`$ for the projection onto the four-dimensional paired spin-3/2 sector at a fixed flag. The exact accepted probability has the law of the least eigenvalue of $`W^\dagger P_4W`$. The three eigenvalues have complex Jacobi density proportional to $`\prod_{i\lt j}(\lambda_i-\lambda_j)^2\prod_i\lambda_i(1-\lambda_i)^7`$. Expanding the Vandermonde determinants and integrating gives the elementary survival function

```math
\Pr(s\gt x)=
\frac{\det\left[\int_x^1 t^{i+j+1}(1-t)^7\,dt\right]_{i,j=0}^2}
     {\det\left[\int_0^1 t^{i+j+1}(1-t)^7\,dt\right]_{i,j=0}^2}
=(1-x)^{30}(1+30x+135x^2+120x^3).
```

Its integral is $`301/4216\simeq0.07139469`$. This is also the ensemble expectation of the mean over the 56 flags, by linearity. The matrix model is given in [Edelman and Sutton, Proposition 1.2](https://math.mit.edu/~edelman/homepage/papers/betajacobi.pdf).

For ordinary aligned erasure, an unrestricted Haar isometry into all 256 physical dimensions gives a $`32\times24`$ synthesis matrix of full column rank almost surely. Its exact fixed-encoder optimum is the Gram semidefinite program with an $`8\times8`$ erased-space variable. The choice $`X=\lambda_{\min}(T^\dagger T)I_8`$ gives a strictly positive feasible yield, and optimizing $`X`$ can give a larger value.

| One encoder per ensemble (seed 699) | First flag | Minimum | Mean over flags | Maximum |
| --- | ---: | ---: | ---: | ---: |
| Haar singlet | 0.05763974 | 0.00979371 | 0.06777348 | 0.25591484 |
| Ordinary aligned Haar | [0.15374476, 0.15374485] | [0.11075039, 0.11075043] | [0.13958932, 0.13958936] | [0.19779874, 0.19779878] |

The first flag erases sites 0, 1, and 2. The singlet basis consists of the 14 recursively ordered noncrossing valence-bond states, orthonormalized by Cholesky factorization. The aligned Haar intervals use the numerical primal and dual objectives with solver residual checks. The gap on any one flag is below $`1.7\times10^{-7}`$. The aligned encoder exceeds the singlet encoder on 53 of the 56 flags in this draw. These numbers are conditional on three losses. Their contributions to the overall accepted probability at erasure probability $`p`$ are the means multiplied by $`56 p^3(1-p)^5`$. [Reproduction commands](../verification/README.md#eight-qubit-singlet-comparison)

An unrestricted Haar encoder used with an unknown collective rotation has zero exact yield almost surely at this cut. If an instrument is exact for every rotation, it is exact on the Haar-twirled survivor channel as well. After twirling, the three surviving spin sectors have multiplicities $`b_j=5,4,1`$ and effective erased dimensions $`a_j^{\rm eff}=16,32,48`$, with the original eight erased dimensions multiplied by the surviving representation dimensions $`2,4,6`$. Each synthesis matrix is a $`b_j\times (3a_j^{\rm eff})`$ Gaussian reshape before global logical orthonormalization. Omitting any one of the three logical groups of columns leaves a surjective matrix with probability one. Thus any vector in the omitted erased slice can be extended to a vector in the kernel by choosing the other two slices. Feasibility then forces $`X_j=0`$. The invertible logical orthonormalization preserves the kernel obstruction. Continuity and nonnegativity of the acceptance probability as a function of the rotation imply zero yield for every rotation whenever the instrument is exact for every rotation.

## Independent erasures and growing blocks

The sector rank obstruction can cause substantial rejected mass at a finite cut. In a growing singlet block, the averaged deficit is controlled by the weights of the Schur sectors and their lost-to-surviving multiplicity ratios. This gives an $`O(n^{-1/2})`$ contribution below the threshold count, which a fixed shift of the binomial quantile absorbs. For fixed local dimension, erasure probability in $`(0,1/2)`$, and rejection tolerance in $`(0,1)`$, the construction attains ordinary flagged-erasure capacity and Gaussian dispersion with a bounded achievable backoff. [Reference-Free-Erasure-Coding](https://github.com/GoGoKo699/Reference-Free-Erasure-Coding/blob/main/science/exact-heralded-erasure.md)
