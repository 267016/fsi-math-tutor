import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

transformations = standard_transformations + (implicit_multiplication_application, convert_xor)
# "e" chápeme jako Eulerovo číslo, ne jako obecný symbol
LOCALS = {"e": sp.E}


def verify_math_expression(
    operation: str,
    expression: str,
    variable: str = "x",
    student_answer: str = "",
    limit_point: str = "0"
) -> str:
    """
    Exaktní ověření a výpočet matematických výrazů pomocí SymPy.
    Podporuje: simplify, solve, diff, integrate, limit, matrix_det, matrix_rank, matrix_rref, check_equivalence.
    """
    try:
        var = sp.Symbol(variable)

        # Maticové operace (očekává zápis jako seznam seznamů, např. "[[1, 2], [3, 4]]")
        if operation in ["matrix_det", "matrix_rank", "matrix_rref"]:
            mat_data = sp.sympify(expression)
            mat = sp.Matrix(mat_data)
            if operation == "matrix_det":
                if not mat.is_square:
                    return "Chyba: Determinant lze spočítat pouze pro čtvercovou matici."
                return f"Determinant matice: {sp.latex(mat.det())} (přesná hodnota: {mat.det()})"
            elif operation == "matrix_rank":
                return f"Hodnost matice: {mat.rank()}"
            elif operation == "matrix_rref":
                rref_mat, pivots = mat.rref()
                return f"Odšťupňovaný tvar (RREF): {sp.latex(rref_mat)}, pivotní sloupce: {pivots}"

        # Ostatní analytické operace
        if "=" in expression and operation == "solve":
            lhs, rhs = expression.split("=", 1)
            expr = parse_expr(lhs, transformations=transformations, local_dict=dict(LOCALS)) - parse_expr(rhs, transformations=transformations, local_dict=dict(LOCALS))
        else:
            expr = parse_expr(expression, transformations=transformations, local_dict=dict(LOCALS))

        if operation == "simplify":
            res = sp.simplify(expr)
            return f"Zjednodušený tvar: {sp.latex(res)} (textově: {res})"

        elif operation == "solve":
            sol = sp.solve(expr, var)
            return f"Řešení rovnice pro {variable}: {sol}"

        elif operation == "diff":
            res = sp.diff(expr, var)
            return f"Derivace podle {variable}: {sp.latex(res)} (textově: {res})"

        elif operation == "integrate":
            res = sp.integrate(expr, var)
            return f"Neurčitý integrál podle {variable}: {sp.latex(res)} + C (textově: {res})"

        elif operation == "limit":
            pt = sp.sympify(limit_point)
            # U konečného bodu vyžadujeme shodu limity zleva i zprava
            res = sp.limit(expr, var, pt) if pt.is_infinite else sp.limit(expr, var, pt, dir="+-")
            if res == sp.zoo:
                return f"Oboustranná limita pro {variable} -> {limit_point} neexistuje (porovnej jednostranné limity)."
            return f"Limita pro {variable} -> {limit_point}: {sp.latex(res)} (textově: {res})"

        elif operation == "check_equivalence":
            if not student_answer:
                return "Chyba: Chybí odpověď studenta k porovnání."
            stud_expr = parse_expr(student_answer, transformations=transformations, local_dict=dict(LOCALS))
            diff_val = sp.simplify(expr - stud_expr)
            is_equal = (diff_val == 0)
            return f"Jsou výrazy ekvivalentní: {'ANO' if is_equal else 'NE'} (rozdíl po zjednodušení: {diff_val})"

        else:
            return f"Neznámá operace: {operation}"

    except Exception as e:
        return f"Chyba při symbolickém výpočtu ({operation}): {str(e)}"