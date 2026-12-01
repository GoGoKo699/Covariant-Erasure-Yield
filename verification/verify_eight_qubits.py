"""Compare fixed-encoder exact yields for each of the 56 three-loss patterns.

Run with OPENBLAS_NUM_THREADS=1 python verify_eight_qubits.py and NumPy.
Haar comparisons use a known frame unless the survivors are explicitly twirled.
"""

from itertools import combinations

import numpy as np


def gaussian_isometry(rng, rows, cols):
    source = rng.normal(size=(rows, cols)) + 1j * rng.normal(size=(rows, cols))
    columns, triangular = np.linalg.qr(source)
    diagonal = triangular.diagonal()
    return columns * (diagonal / np.abs(diagonal))


def noncrossing_pairings(sites):
    if len(sites) == 0:
        yield ()
        return
    for paired in range(1, len(sites), 2):
        for left in noncrossing_pairings(sites[1:paired]):
            for right in noncrossing_pairings(sites[paired + 1:]):
                yield ((sites[0], sites[paired]),) + left + right


def singlet_basis():
    pairings = list(noncrossing_pairings(tuple(range(8))))
    bonds = np.zeros((256, len(pairings)))
    for state_index in range(256):
        bits = [(state_index >> (7 - site)) & 1 for site in range(8)]
        for column, pairing in enumerate(pairings):
            if all(bits[a] != bits[b] for a, b in pairing):
                bonds[state_index, column] = (-1)**sum(bits[a] for a, _ in pairing)
    assert len(pairings) == 14
    lower = np.linalg.cholesky(bonds.T @ bonds)
    basis = np.linalg.solve(lower, bonds.T).T
    assert np.allclose(basis.T @ basis, np.eye(14))
    return basis


def synthesis_tensor(encoder, erased):
    survivors = tuple(i for i in range(8) if i not in erased)
    return encoder.reshape((2,) * 8 + (3,)).transpose(survivors + (8,) + erased).reshape(32, 3, 8)


def symmetric_erased_projector():
    vectors = np.zeros((8, 4))
    for state in range(8):
        vectors[state, state.bit_count()] = 1
    vectors /= np.linalg.norm(vectors, axis=0)
    return vectors @ vectors.T


def verify_composition(synthesis, root_x, yield_value):
    target = np.kron(np.eye(3), root_x)
    decoder = target @ np.linalg.pinv(synthesis)
    assert np.linalg.norm(decoder, ord=2) <= 1 + 1e-8
    assert np.linalg.norm(decoder @ synthesis - target) < 1e-9
    assert np.isclose(np.linalg.norm(root_x)**2, yield_value, atol=1e-12, rtol=0)


def singlet_yield(encoder, erased):
    tensor = synthesis_tensor(encoder, erased)
    low_spin = np.zeros((8, 2))
    low_spin[[1, 2, 4], 0] = np.array([1, -1, 0]) / np.sqrt(2)
    low_spin[[1, 2, 4], 1] = np.array([1, 1, -2]) / np.sqrt(6)
    low = (tensor @ low_spin).reshape(32, 6)
    singular_values, kernel = np.linalg.svd(low, full_matrices=False)[1:]
    assert singular_values[-1] < 1e-12 < singular_values[-2]
    assert np.linalg.svd(kernel[-1].reshape(3, 2), compute_uv=False)[-1] > 1e-3
    high = tensor[:, :, 0]
    probability = np.linalg.eigvalsh(4 * (high.conj().T @ high))[0]
    verify_composition(tensor.reshape(32, 24), np.sqrt(probability / 4) * symmetric_erased_projector(), probability)
    return probability, np.linalg.norm(high)**2 * 4 / 3


def highest_weight_rows(weight):
    source = [i for i in range(32) if i.bit_count() == weight]
    target = [i for i in range(32) if i.bit_count() == weight - 1]
    raising = np.array([[float(a & b == a) for b in source] for a in target]).reshape(len(target), len(source))
    _, singular_values, right = np.linalg.svd(raising, full_matrices=True)
    rank = np.count_nonzero(singular_values > 1e-10)
    rows = np.zeros((len(source) - rank, 32))
    rows[:, source] = right[rank:, :]
    return rows


def verify_zero_twirled_yield(tensor):
    # A single logical word and one irrep coordinate already span each
    # survivor multiplicity space. Omitting any one logical word therefore
    # leaves the synthesis map surjective onto that sector's rows.
    for weight in range(3):
        rows = highest_weight_rows(weight)
        for logical_word in range(3):
            assert np.linalg.matrix_rank(rows @ tensor[:, logical_word, :]) == rows.shape[0]


def hermitian_basis(n):
    basis = []
    for i in range(n):
        matrix = np.zeros((n, n), dtype=complex)
        matrix[i, i] = 1
        basis.append(matrix)
    for i, j in combinations(range(n), 2):
        for element in [1, 1j]:
            matrix = np.zeros((n, n), dtype=complex)
            matrix[i, j] = element / np.sqrt(2)
            matrix[j, i] = element.conjugate() / np.sqrt(2)
            basis.append(matrix)
    return np.stack(basis)


erased_basis = hermitian_basis(8)
joint_basis = np.stack([np.kron(np.eye(3), x) for x in erased_basis])
traces = np.trace(erased_basis, axis1=1, axis2=2).real


def partial_trace(matrix):
    return np.einsum('aiaj->ij', matrix.reshape(3, 8, 3, 8))


def barrier_optimum(gram):
    """Return feasible primal and dual objective values, plus primal sqrt X."""
    gram = 8 * gram
    candidate = np.eye(8) * np.linalg.eigvalsh(gram)[0] / 2
    for mu in np.geomspace(0.1, 1e-8, num=12):
        for _ in range(80):
            slack = gram - np.kron(np.eye(3), candidate)
            inverse_x = np.linalg.inv(candidate)
            inverse_s = np.linalg.inv(slack)
            g = -traces - mu * np.einsum('aij,ji->a', erased_basis, inverse_x).real
            g += mu * np.einsum('aij,ji->a', erased_basis, partial_trace(inverse_s)).real
            h_x = np.einsum('aij,bji->ab', inverse_x @ erased_basis, inverse_x @ erased_basis).real
            h_s = np.einsum('aij,bji->ab', inverse_s @ joint_basis, inverse_s @ joint_basis).real
            step = np.linalg.solve(mu * (h_x + h_s), -g)
            if np.dot(g, -step) < 1e-15:
                break
            direction = np.einsum('a,aij->ij', step, erased_basis)
            cost = merit(candidate, slack, mu)
            factor = 1.0
            for _ in range(60):
                proposed = candidate + factor * direction
                proposed_slack = slack - factor * np.kron(np.eye(3), direction)
                if merit(proposed, proposed_slack, mu) < cost + 0.1 * factor * np.dot(g, step):
                    candidate = proposed
                    break
                factor /= 2
            else:
                break
    slack = gram - np.kron(np.eye(3), candidate)
    assert np.linalg.eigvalsh(candidate)[0] > 0
    assert np.linalg.eigvalsh(slack)[0] > 0
    lower = np.trace(candidate).real / 8
    inverse_s = np.linalg.inv(slack)
    # Y >= 0 with Tr_logical(Y) >= I gives a weak-duality upper bound.
    dual = inverse_s / np.linalg.eigvalsh(partial_trace(inverse_s))[0]
    upper = np.trace(gram @ dual).real / 8
    values, vectors = np.linalg.eigh(candidate / 8)
    root_x = (vectors * np.sqrt(values)) @ vectors.conj().T
    assert lower <= upper + 1e-9
    return lower, upper, root_x


def merit(candidate, slack, mu):
    try:
        ld = sum(np.log(np.linalg.cholesky(m).diagonal().real).sum() for m in [candidate, slack])
    except np.linalg.LinAlgError:
        return np.inf
    return -np.trace(candidate).real - 2 * mu * ld


def compare_haar(encoder, erased):
    tensor = synthesis_tensor(encoder, erased)
    verify_zero_twirled_yield(tensor)
    synthesis = tensor.reshape(32, 24)
    gram = synthesis.conj().T @ synthesis
    lower, upper, root_x = barrier_optimum(gram)
    verify_composition(synthesis, root_x, lower)
    return lower, upper, np.linalg.eigvalsh(gram)[0] * 8


def main():
    rng = np.random.default_rng(699)
    singlet = singlet_basis() @ gaussian_isometry(rng, 14, 3)
    haar = gaussian_isometry(rng, 256, 3)
    for encoder in (singlet, haar):
        assert np.allclose(encoder.conj().T @ encoder, np.eye(3), atol=1e-12, rtol=0)
    reports = []
    for pattern in combinations(range(8), 3):
        reports.append((*singlet_yield(singlet, pattern), *compare_haar(haar, pattern)))
    data = np.array(reports)
    assert np.isclose(data[:, 1].mean(), 2 / 7, atol=1e-12, rtol=0)
    largest_gap = np.max(data[:, 3] - data[:, 2])
    assert largest_gap < 1e-6
    print('columns singlet-optimal singlet-top-block-weight Haar-primal Haar-dual Haar-simple-lower')
    print('first ', data[0])
    print('min   ', data.min(axis=0))
    print('mean  ', data.mean(axis=0))
    print('max   ', data.max(axis=0))
    print('max dual gap', largest_gap)
    print('Haar beat singlet patterns', np.sum(data[:, 2] > data[:, 0]), '/', len(data))
    print('Twirled Haar zero exact yield certified for all 56 patterns')


if __name__ == '__main__':
    main()
