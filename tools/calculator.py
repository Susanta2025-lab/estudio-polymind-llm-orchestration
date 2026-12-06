"""Bounded real-number arithmetic with Python precedence and string results.

Supports +, -, *, /, //, %, **, unary signs and parentheses. Inputs are limited
to 256 characters, 64 arithmetic nodes, depth 16, absolute values at most
10**100 and absolute exponents at most 100. Every intermediate value is bounded.
"""
import ast
import math
import operator

MAX_EXPRESSION_LENGTH = 256
MAX_NODES = 64
MAX_DEPTH = 16
MAX_MAGNITUDE = 10**100
MAX_EXPONENT = 100
INVALID = "Invalid Calculation"

_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _checked(value):
    if (type(value) not in (int, float)
            or type(value) is float and not math.isfinite(value)
            or abs(value) > MAX_MAGNITUDE):
        raise ValueError()
    return value


def _product(left, right):
    # Check integer growth before multiplication, including repeated squaring.
    if (type(left) is int and type(right) is int
            and right and abs(left) > MAX_MAGNITUDE // abs(right)):
        raise ValueError()
    return _checked(left * right)


def _power(base, exponent):
    if abs(exponent) > MAX_EXPONENT:
        raise ValueError()
    if type(base) is int and type(exponent) is int and exponent >= 0:
        # At most seven iterations. Never construct an oversized integer power.
        result = 1
        while exponent:
            if exponent & 1:
                result = _product(result, base)
            exponent //= 2
            if exponent:
                base = _product(base, base)
        return result
    if base < 0 and exponent != int(exponent):
        raise ValueError()
    if base and math.log(abs(base)) * exponent > math.log(MAX_MAGNITUDE):
        raise ValueError()
    # Remaining powers use fixed-size floating arithmetic; zero division and
    # overflow are normalized by calculate, and complex/non-finite values denied.
    return _checked(operator.pow(base, exponent))


def _validate(tree):
    pending = [(tree.body, 1)]
    count = 0
    while pending:
        node, depth = pending.pop()
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise ValueError()
        if type(node) is ast.Constant:
            _checked(node.value)
        elif type(node) is ast.UnaryOp and type(node.op) in _UNARY:
            pending.append((node.operand, depth + 1))
        elif type(node) is ast.BinOp and type(node.op) in (*_BINARY, ast.Pow):
            pending.extend(((node.left, depth + 1), (node.right, depth + 1)))
        else:
            raise ValueError()


def _arithmetic(node):
    if type(node) is ast.Constant:
        return node.value
    if type(node) is ast.UnaryOp:
        return _checked(_UNARY[type(node.op)](_arithmetic(node.operand)))
    left, right = _arithmetic(node.left), _arithmetic(node.right)
    if type(node.op) is ast.Pow:
        return _power(left, right)
    if type(node.op) is ast.Mult:
        return _product(left, right)
    return _checked(_BINARY[type(node.op)](left, right))


def calculate(expression: str) -> str:
    if type(expression) is not str or len(expression) > MAX_EXPRESSION_LENGTH:
        return INVALID
    try:
        # Redundant parentheses disappear from the AST, so bound them before
        # parsing as well as bounding the resulting arithmetic tree.
        depth = 0
        for char in expression:
            if char == "(":
                depth += 1
                if depth > MAX_DEPTH:
                    raise ValueError()
            elif char == ")":
                depth -= 1
                if depth < 0:
                    raise ValueError()
        tree = ast.parse(expression.strip(), mode="eval")
        _validate(tree)
        return str(_arithmetic(tree.body))
    except (ValueError, SyntaxError, ArithmeticError, RecursionError):
        return INVALID
