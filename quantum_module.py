from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def generate_quantum_bits(n_bits=256, batch_size=8):

    simulator = AerSimulator()
    bits = ""

    full_batches = n_bits // batch_size
    remainder = n_bits % batch_size

    for _ in range(full_batches):

        qc = QuantumCircuit(batch_size, batch_size)

        qc.h(range(batch_size))
        qc.measure(range(batch_size), range(batch_size))

        compiled = transpile(qc, simulator)

        result = simulator.run(
            compiled,
            shots=1
        ).result()

        counts = result.get_counts()

        bitstring = list(counts.keys())[0][::-1]

        bits += bitstring

    if remainder > 0:

        qc = QuantumCircuit(remainder, remainder)

        qc.h(range(remainder))
        qc.measure(range(remainder), range(remainder))

        compiled = transpile(qc, simulator)

        result = simulator.run(
            compiled,
            shots=1
        ).result()

        counts = result.get_counts()

        bitstring = list(counts.keys())[0][::-1]

        bits += bitstring

    return bits


def generate_quantum_key():

    bits = generate_quantum_bits(256)

    return hex(int(bits, 2))[2:].zfill(64)