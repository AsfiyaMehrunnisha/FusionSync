import re


class SQLValidator:
    DANGEROUS_KEYWORDS = [
        "DELETE", "UPDATE", "INSERT", "DROP", "ALTER",
        "TRUNCATE", "GRANT", "REVOKE",
    ]

    @staticmethod
    def validate(sql: str) -> dict:
        """
        Validate SQL for security issues.
        Returns {'is_valid': bool, 'errors': list, 'sql': str (possibly corrected)}.
        SELECT * is warned but NOT treated as invalid — the backend fetches all columns
        from REST anyway, so it works fine.
        """
        errors  = []
        warnings = []
        sql_upper = sql.upper().strip()

        # 1. Block destructive operations
        for kw in SQLValidator.DANGEROUS_KEYWORDS:
            if re.search(rf"\b{kw}\b", sql_upper):
                errors.append(f"Blocked: '{kw}' is not allowed. Only SELECT queries are permitted.")

        # 2. Must have SELECT
        if not re.search(r"\bSELECT\b", sql_upper):
            errors.append("Query must contain SELECT.")

        # 3. SELECT * — warn only, still valid (REST returns all fields regardless)
        if re.search(r"\bSELECT\s+\*", sql_upper):
            warnings.append(
                "SELECT * detected. The system will return all available columns from Oracle Fusion."
            )

        return {
            "is_valid":  len(errors) == 0,
            "errors":    errors,
            "warnings":  warnings,
        }
