import pandas as pd
import ast
import operator
import logging as log

def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    if not validate_operation(role) or not validate_columns(df.columns, new_column) or not validate_role(role, df.columns):
         return pd.DataFrame([])
    
    result_df = df.copy()
    result_df[new_column] = df.eval(role.strip())
        
    return result_df

def validate_operation(role: str) -> bool:
    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,

    }
    try:
        tree = ast.parse(role.strip(), mode='eval')
        for node in ast.walk(tree):
            if isinstance(node, ast.operator):
                if type(node) not in allowed_operators:
                    log.warning("Invalid operator found: %s", type(node))
                    return False
        return True
    except:
        log.error("Error parsing role: %s", role)
        return False

def validate_columns(columns: list[str], new_column: str) -> bool:
    try:
        if new_column and not validate_column(new_column):
            log.warning("Invalid new column found: %s", new_column)
            return False
        for column in columns:
            if not validate_column(column):
                log.warning("Invalid column found: %s", column)
                return False
        return True
    except:
        log.error("Error parsing columns: %s", columns)
        return False

def validate_column(column: str) -> bool:
    if not column.replace('_', '').isalpha():
        return False
    return True

def validate_role(role: str, columns: list[str]) -> bool:
    try:
        import re
        parts = re.split(r'[\+\-\*]', role)
        column_names = [part.strip() for part in parts if part.strip()]
        for column_name in column_names:
            if column_name not in columns:
                log.warning("Invalid column found: %s", column_name)
                return False
                
        return True
    except:
        log.error("Error validating role: %s", role)
        return False