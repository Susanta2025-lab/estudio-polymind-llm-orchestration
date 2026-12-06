"""Arithmetic contracts using bounded numeric and inert syntax fixtures only."""
import ast

import pytest

from tools import calculator


@pytest.mark.parametrize(('expression', 'expected'), [
    ('2 + 3', '5'), ('2 + 3 * 4', '14'), ('(2 + 3) * 4', '20'),
    (' 12 / 5 ', '2.4'), ('12 // 5', '2'), ('-12 // 5', '-3'),
    ('12 % 5', '2'), ('-12 % 5', '3'), ('2 ** 3 ** 2', '512'),
    ('-2 ** 2', '-4'), ('(-2) ** 2', '4'), ('2 ** -3', '0.125'),
    ('9 ** 0.5', '3.0'), ('(-2) ** 3.0', '-8.0'), ('0 ** 0', '1'),
    ('+3 - -2', '5'), ('1.5 * 4', '6.0'), ('1e3 + 2', '1002.0'),
    ('0xff + 1', '256'), ('1_000 + 2', '1002'), ('1e-300 * 0.5', '5e-301'),
    ('10 ** 100', str(10**100)), ('1 ** 100', '1'),
])
def test_arithmetic(expression, expected):
    assert calculator.calculate(expression) == expected


@pytest.mark.parametrize('expression', [
    '', ' ', '1 +', '(1 + 2', '1 + 2)', ')1(',
    'value + 1', 'abs(-1)', '(1).real', 'import math',
    '[n for n in (1, 2)]', '(n for n in (1, 2))', '(lambda: 1)()',
    '(n := 1)', '1 if True else 2', 'True + 1', 'None',
    "'a' * 2", 'b"a"', '[1, 2]', '(1, 2)', '{1: 2}', 'f"{1 + 2}"',
    '1j + 1', '1 << 2', '1 & 2', '1 ^ 2', '1 @ 2',
    '1e999', '-1e999', '0 ** -1', '(-1) ** 0.5',
    '1 / 0', '1 // 0', '1 % 0', '1 / 1e-320',
    '10 ** 101', '1 ** 101', '100 ** 100', '2 ** (2 ** 100)',
    '1e-200 ** -100', '1e99 * 1e99', '1e99 / 1e-200',
    str(10**100 + 1), str(10**100) + ' + 1',
])
def test_controlled_rejection(expression):
    assert calculator.calculate(expression) == 'Invalid Calculation'


@pytest.mark.parametrize('value', [None, 1, 1.0, True, b'1 + 2', ['1 + 2']])
def test_input_types(value):
    assert calculator.calculate(value) == 'Invalid Calculation'


def test_expression_length_is_checked_before_parsing(monkeypatch):
    assert calculator.calculate('1' + ' ' * (calculator.MAX_EXPRESSION_LENGTH - 1)) == '1'
    def unexpected(*args, **kwargs):
        pytest.fail('oversized input reached the parser')
    monkeypatch.setattr(calculator.ast, 'parse', unexpected)
    assert calculator.calculate('1' * (calculator.MAX_EXPRESSION_LENGTH + 1)) == calculator.INVALID


def test_parenthesis_depth_is_checked_before_parsing(monkeypatch):
    accepted = '(' * calculator.MAX_DEPTH + '1' + ')' * calculator.MAX_DEPTH
    assert calculator.calculate(accepted) == '1'
    def unexpected(*args, **kwargs):
        pytest.fail('excessive parentheses reached the parser')
    monkeypatch.setattr(calculator.ast, 'parse', unexpected)
    assert calculator.calculate('(' + accepted + ')') == calculator.INVALID


def test_tree_depth_and_node_count():
    assert calculator.calculate('+' * (calculator.MAX_DEPTH - 1) + '1') == '1'
    assert calculator.calculate('+' * calculator.MAX_DEPTH + '1') == calculator.INVALID
    # Balanced tree isolates the node-count limit from the depth limit.
    expression = '1'
    for _ in range(6):
        expression = f'({expression}+{expression})'
        if _ == 4:
            assert calculator.calculate(expression) == '32'
    assert len(expression) <= calculator.MAX_EXPRESSION_LENGTH
    assert calculator.calculate(expression) == calculator.INVALID


def test_power_limits_precede_floating_power(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail('out-of-range power was attempted')
    monkeypatch.setattr(calculator.operator, 'pow', unexpected)
    assert calculator.calculate('2.0 ** 101') == calculator.INVALID
    assert calculator.calculate('1e-200 ** -100') == calculator.INVALID


def test_integer_product_is_bounded_before_multiplication():
    with pytest.raises(ValueError):
        calculator._product(10**100, 2)


def test_validation_precedes_arithmetic(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail('unsupported syntax reached arithmetic')
    monkeypatch.setattr(calculator, '_arithmetic', unexpected)
    assert calculator.calculate('(1).real + 2') == calculator.INVALID


def test_no_executable_syntax_is_used():
    from pathlib import Path
    tree = ast.parse(Path(calculator.__file__).read_text())
    assert not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                   and n.func.id in {'eval', 'exec', 'compile'} for n in ast.walk(tree))
