"""
Запуск цепочек сведений и проверка, что все задачи дают один и тот же ответ.
"""

from core.analysis.generators import generate_random_circuit
from core.p_complete.circuit_value import evaluate_circuit
from core.p_complete.horn_sat import solve_horn_sat
from core.p_complete.lfmis import lexicographically_first_mis
from core.reductions.cvp_to_monotone import convert_to_monotone
from core.reductions.monotone_to_horn import reduce_monotone_to_horn
from core.reductions.cvp_to_nor import convert_to_nor
from core.reductions.nor_to_lfmis import reduce_nor_to_lfmis


def run_horn_chain(circuit):
    """CVP → монотонная CVP → HORN-SAT."""
    original_value = evaluate_circuit(circuit, False).answer

    monotone_data = convert_to_monotone(circuit)
    monotone_circuit = monotone_data["circuit"]
    monotone_value = evaluate_circuit(monotone_circuit, False).answer

    horn_data = reduce_monotone_to_horn(monotone_circuit)
    horn_result = solve_horn_sat(horn_data["formula"], False)
    # Формула невыполнима ⇔ выход схемы равен 1
    if horn_result.answer:
        horn_value = 0
    else:
        horn_value = 1

    return {
        "original_value": original_value,
        "monotone": monotone_data,
        "monotone_value": monotone_value,
        "horn": horn_data,
        "horn_result": horn_result,
        "horn_value": horn_value,
        "all_equal": original_value == monotone_value and monotone_value == horn_value,
    }


def run_lfmis_chain(circuit):
    """CVP → NOR-CVP → LFMIS."""
    original_value = evaluate_circuit(circuit, False).answer

    nor_data = convert_to_nor(circuit)
    nor_circuit = nor_data["circuit"]
    nor_value = evaluate_circuit(nor_circuit, False).answer

    lfmis_data = reduce_nor_to_lfmis(nor_circuit)
    lfmis_result = lexicographically_first_mis(lfmis_data["graph"], False)
    if lfmis_data["output_vertex"] in lfmis_result.answer:
        lfmis_value = 1
    else:
        lfmis_value = 0

    return {
        "original_value": original_value,
        "nor": nor_data,
        "nor_value": nor_value,
        "lfmis": lfmis_data,
        "lfmis_result": lfmis_result,
        "lfmis_value": lfmis_value,
        "all_equal": original_value == nor_value and nor_value == lfmis_value,
    }


def check_reductions_on_random_circuits(count, input_count, gate_count, seed):
    """
    Проверяет обе цепочки на count случайных схемах.
    Возвращает пару (число совпадений, общее число проверок).
    """
    matches = 0
    for i in range(count):
        circuit = generate_random_circuit(input_count, gate_count, seed + i)
        horn = run_horn_chain(circuit)
        lfmis = run_lfmis_chain(circuit)
        if horn["all_equal"] and lfmis["all_equal"]:
            matches = matches + 1
    return matches, count
